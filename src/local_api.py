import os
import base64
import requests
import urllib3

# Suppress SSL warnings for local self-signed certificates
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class ValorantLocalAPI:
    """Handles communication with the local Riot Client and local Valorant APIs."""
    def __init__(self):
        self.lockfile_path = os.path.join(os.getenv('LOCALAPPDATA', ''), 'Riot Games', 'Riot Client', 'Config', 'lockfile')
        self.port = None
        self.password = None
        self.protocol = None
        self.puuid = None
        self.access_token = None
        self.entitlements_token = None
        self.region = "na"
        self.shard = "na"
        self.client_version = "release-12.11-shipping-9-4815575"
        self.username = None
        self.connected = False

    def detect(self):
        """Checks if the Riot Client lockfile exists and reads credentials."""
        if not os.path.exists(self.lockfile_path):
            self.connected = False
            return False
        try:
            with open(self.lockfile_path, 'r') as f:
                content = f.read().strip()
                parts = content.split(':')
                if len(parts) == 5:
                    port = parts[2]
                    password = parts[3]
                    protocol = parts[4]
                    if port != self.port or password != self.password:
                        self.port = port
                        self.password = password
                        self.protocol = protocol
                        self.connected = True
                        return "reauth"
                    self.port = port
                    self.password = password
                    self.protocol = protocol
                    self.connected = True
                    return True
        except Exception:
            pass
        self.connected = False
        return False

    def authenticate(self):
        """Authenticates locally and extracts session tokens, username, region and client version."""
        if not self.connected:
            return False
        try:
            auth_str = f"riot:{self.password}"
            encoded_auth = base64.b64encode(auth_str.encode()).decode()
            local_headers = {
                'Authorization': f'Basic {encoded_auth}',
                'Content-Type': 'application/json'
            }

            # 1. Retrieve accessToken & entitlements token (JWT)
            url = f"https://127.0.0.1:{self.port}/entitlements/v1/token"
            r = requests.get(url, headers=local_headers, verify=False, timeout=3)
            if r.status_code == 200:
                res = r.json()
                self.access_token = res.get('accessToken')
                self.entitlements_token = res.get('token')
                self.puuid = res.get('subject')
            else:
                return False

            # 2. Retrieve session info to parse region/deployment
            session_url = f"https://127.0.0.1:{self.port}/product-session/v1/external-sessions"
            r_sess = requests.get(session_url, headers=local_headers, verify=False, timeout=3)
            if r_sess.status_code == 200:
                sessions = r_sess.json()
                for name, info in sessions.items():
                    if 'launchConfiguration' in info:
                        args = info['launchConfiguration'].get('arguments', [])
                        for arg in args:
                            if arg.startswith('--ares-deployment=') or arg.startswith('-ares-deployment='):
                                self.region = arg.split('=')[1]
                            elif arg.startswith('--region=') or arg.startswith('-region='):
                                self.region = arg.split('=')[1]

            # Map region to shard
            region_lower = self.region.lower()
            if region_lower in ['latam', 'br', 'na']:
                self.shard = 'na'
            elif region_lower in ['eu', 'ap', 'kr']:
                self.shard = region_lower
            else:
                self.shard = 'na'

            # 3. Retrieve user profile information (Name#Tagline)
            try:
                chat_url = f"https://127.0.0.1:{self.port}/chat/v1/session"
                chat_r = requests.get(chat_url, headers=local_headers, verify=False, timeout=2)
                if chat_r.status_code == 200:
                    chat_data = chat_r.json()
                    game_name = chat_data.get('game_name')
                    game_tag = chat_data.get('game_tag')
                    if game_name and game_tag:
                        self.username = f"{game_name}#{game_tag}"
            except Exception:
                self.username = None

            # 4. Fetch the current Valorant client version from the public API
            try:
                version_r = requests.get("https://valorant-api.com/v1/version", timeout=4)
                if version_r.status_code == 200:
                    self.client_version = version_r.json().get('data', {}).get('riotClientVersion')
            except Exception:
                pass

            return True
        except Exception:
            return False

    def refresh_tokens(self):
        """Refreshes accessToken and entitlementsToken from the local LCU API."""
        if not self.connected or not self.port or not self.password:
            return False
        try:
            auth_str = f"riot:{self.password}"
            encoded_auth = base64.b64encode(auth_str.encode()).decode()
            local_headers = {
                'Authorization': f'Basic {encoded_auth}',
                'Content-Type': 'application/json'
            }
            url = f"https://127.0.0.1:{self.port}/entitlements/v1/token"
            r = requests.get(url, headers=local_headers, verify=False, timeout=2)
            if r.status_code == 200:
                res = r.json()
                self.access_token = res.get('accessToken')
                self.entitlements_token = res.get('token')
                self.puuid = res.get('subject')
                return True
        except Exception:
            pass
        return False

    def get_remote_headers(self):
        """Prepares headers for authenticated requests to remote Riot PVP endpoints."""
        self.refresh_tokens()
        return {
            'Authorization': f'Bearer {self.access_token}',
            'X-Riot-Entitlements-JWT': self.entitlements_token,
            'X-Riot-ClientVersion': self.client_version,
            'X-Riot-ClientPlatform': 'ew0KCSJwbGF0Zm9ybVR5cGUiOiAiUEMiLA0KCSJwbGF0Zm9ybU9TIjogIldpbmRvd3MiLA0KCSJwbGF0Zm9ybU9TVmVyc2lvbiI6ICIxMC4wLjE5MDQyLjEuMjU2LjY0Yml0IiwNCgkicGxhdGZvcm1DaGlwc2V0IjogIlVua25vd24iDQp9',
            'Content-Type': 'application/json'
        }

    def get_pregame_match_id(self):
        """Fetches the active pregame match ID from the game lobby."""
        if not self.connected or not self.puuid:
            return None
        headers = self.get_remote_headers()
        url = f"https://glz-{self.region}-1.{self.shard}.a.pvp.net/pregame/v1/players/{self.puuid}"
        try:
            r = requests.get(url, headers=headers, timeout=2)
            if r.status_code == 200:
                return r.json().get('MatchID')
        except Exception:
            pass
        return None

    def get_coregame_match_id(self):
        """Fetches the active coregame match ID if currently playing."""
        if not self.connected or not self.puuid:
            return None
        headers = self.get_remote_headers()
        url = f"https://glz-{self.region}-1.{self.shard}.a.pvp.net/core-game/v1/players/{self.puuid}"
        try:
            r = requests.get(url, headers=headers, timeout=2)
            if r.status_code == 200:
                return r.json().get('MatchID')
        except Exception:
            pass
        return None

    def lock_agent(self, match_id, agent_uuid):
        """Sends a POST request to lock the chosen agent in the pregame lobby."""
        headers = self.get_remote_headers()
        url = f"https://glz-{self.region}-1.{self.shard}.a.pvp.net/pregame/v1/matches/{match_id}/lock/{agent_uuid}"
        try:
            r = requests.post(url, headers=headers, timeout=2)
            if r.status_code == 200:
                return True, r.json()
            else:
                try:
                    err = r.json().get('fault', {}).get('message', r.text)
                except Exception:
                    err = r.text
                return False, err
        except Exception as e:
            return False, str(e)
