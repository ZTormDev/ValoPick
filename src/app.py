import os
import time
import random
import threading
import requests
from src.local_api import ValorantLocalAPI

# Fallback agents in case of internet connection issues on startup
FALLBACK_AGENTS = [
    {
        "uuid": "add6443a-41ba-ac31-87c2-27855b9a33e0",
        "name": "Jett",
        "description": "Representing South Korea, Jett's agile and evasive fighting style lets her take risks no one else can.",
        "icon": "https://media.valorant-api.com/agents/add6443a-41ba-ac31-87c2-27855b9a33e0/displayicon.png",
        "role": "Duelist",
        "colors": ["9df2f0", "3f51b5"]
    },
    {
        "uuid": "a3593731-4771-6754-f9b1-f557345e3556",
        "name": "Reyna",
        "description": "Forged in the heart of Mexico, Reyna dominates single combat, popping off with each kill she secures.",
        "icon": "https://media.valorant-api.com/agents/a3593731-4771-6754-f9b1-f557345e3556/displayicon.png",
        "role": "Duelist",
        "colors": ["c838f3", "3d1d5a"]
    },
    {
        "uuid": "f94ba1a9-4189-083e-a770-11a902555060",
        "name": "Raze",
        "description": "Raze explodes out of Brazil with her big personality and big guns, flushing out enemies with explosives.",
        "icon": "https://media.valorant-api.com/agents/f94ba1a9-4189-083e-a770-11a902555060/displayicon.png",
        "role": "Duelist",
        "colors": ["fe8b00", "5c1f06"]
    },
    {
        "uuid": "cc8b3908-4674-a371-33d7-e3a4710d24b7",
        "name": "Iso",
        "description": "Iso is a Chinese fixer for hire who enters a flow state to dismantle opposition.",
        "icon": "https://media.valorant-api.com/agents/cc8b3908-4674-a371-33d7-e3a4710d24b7/displayicon.png",
        "role": "Duelist",
        "colors": ["00b6ff", "1a2a4c"]
    },
    {
        "uuid": "1db39130-47a4-ef00-a34c-12851d20aa0c",
        "name": "Clove",
        "description": "Scottish troublemaker Clove makes mischief for enemies in both the heat of combat and the cold of death.",
        "icon": "https://media.valorant-api.com/agents/1db39130-47a4-ef00-a34c-12851d20aa0c/displayicon.png",
        "role": "Controller",
        "colors": ["f5a8ec", "43063f"]
    },
    {
        "uuid": "320b2a48-4d9b-a075-324d-7f97a72f2482",
        "name": "Omen",
        "description": "A ghost of a memory, Omen active-locks in the shadows, teleporting and blinding his targets.",
        "icon": "https://media.valorant-api.com/agents/320b2a48-4d9b-a075-324d-7f97a72f2482/displayicon.png",
        "role": "Controller",
        "colors": ["3f51b5", "0c112d"]
    },
    {
        "uuid": "569fdd95-4d4b-70c3-551c-c7b486222b44",
        "name": "Sage",
        "description": "Sage creates safety for herself and her team wherever she goes, reviving fallen allies.",
        "icon": "https://media.valorant-api.com/agents/569fdd95-4d4b-70c3-551c-c7b486222b44/displayicon.png",
        "role": "Sentinel",
        "colors": ["00ffc4", "112e27"]
    },
    {
        "uuid": "22697a3d-4d5b-0a75-2b4e-e17f4b2f1556",
        "name": "Chamber",
        "description": "Well dressed and well armed, French weapons designer Chamber expels aggressors with precision.",
        "icon": "https://media.valorant-api.com/agents/22697a3d-4d5b-0a75-2b4e-e17f4b2f1556/displayicon.png",
        "role": "Sentinel",
        "colors": ["dcb77c", "1e2b4c"]
    },
    {
        "uuid": "e370fa79-4404-e137-b523-28f9d2047a0c",
        "name": "Gekko",
        "description": "Gekko the Angeleno leads a tight-knit crew of wild creatures to initiate combat.",
        "icon": "https://media.valorant-api.com/agents/e370fa79-4404-e137-b523-28f9d2047a0c/displayicon.png",
        "role": "Initiator",
        "colors": ["a3ff00", "2e3c00"]
    },
    {
        "uuid": "ded35396-41c1-426b-f9b1-f557345e3556",
        "name": "Sova",
        "description": "Born in the Russian tundra, Sova tracks, finds, and eliminates enemies with ruthless efficiency.",
        "icon": "https://media.valorant-api.com/agents/ded35396-41c1-426b-f9b1-f557345e3556/displayicon.png",
        "role": "Initiator",
        "colors": ["3d74ff", "0a1d47"]
    }
]

class InstalockerApp:
    """Manages application state and executes background scanning loops."""
    def __init__(self):
        self.local_api = ValorantLocalAPI()
        self.selected_agent_uuid = None
        self.selected_agent_name = None
        self.instalock_active = False
        self.mock_mode = False
        self.region_override = None
        self.poll_speed_ms = 100
        self.logs = []
        self.agents = []
        self.status = "Scanning for Valorant..."
        self.running = True
        self.last_locked_match_id = None

        self.load_agents()

    def add_log(self, text, level="info"):
        timestamp = time.strftime("%H:%M:%S")
        self.logs.append({"timestamp": timestamp, "text": text, "level": level})
        if len(self.logs) > 100:
            self.logs.pop(0)

    def interruptible_sleep(self, seconds):
        """Sleeps for a given number of seconds, checking regularly for exit signals."""
        steps = int(seconds * 10)
        for _ in range(steps):
            if not self.running or not self.instalock_active:
                break
            time.sleep(0.1)

    def load_agents(self):
        self.add_log("Loading agent directory from valorant-api.com...", "info")
        try:
            r = requests.get("https://valorant-api.com/v1/agents?isPlayableCharacter=true", timeout=8)
            if r.status_code == 200:
                data = r.json().get('data', [])
                seen = set()
                for agent in data:
                    name = agent.get('displayName')
                    if name in seen:
                        continue
                    seen.add(name)

                    colors = agent.get('backgroundGradientColors', ["8b2c3c", "243444"])
                    clean_colors = []
                    for c in colors:
                        clean_colors.append(c[:6] if len(c) == 8 else c)

                    self.agents.append({
                        "uuid": agent.get('uuid'),
                        "name": name,
                        "description": agent.get('description'),
                        "icon": agent.get('displayIcon'),
                        "role": agent.get('role', {}).get('displayName', 'Unknown'),
                        "colors": clean_colors
                    })
                self.agents.sort(key=lambda x: x['name'])
                self.add_log(f"Successfully loaded {len(self.agents)} agents.", "success")
            else:
                self.add_log("Failed to load online agents. Loading local defaults.", "warning")
                self.agents = FALLBACK_AGENTS
        except Exception as e:
            self.add_log(f"Network error loading agents: {e}. Using local cache.", "warning")
            self.agents = FALLBACK_AGENTS

    def start_background_thread(self):
        t = threading.Thread(target=self.background_loop, daemon=True)
        t.start()

    def background_loop(self):
        self.add_log("Starting Valorant client process scanner...", "info")
        was_connected = False
        locked_successfully = False

        while self.running:
            if self.mock_mode:
                self.status = "Simulator Active"
                if self.instalock_active and self.selected_agent_uuid:
                    self.status = "Simulating: Searching for match..."
                    time.sleep(1.8)
                    if self.instalock_active:
                        self.add_log("[SIMULATOR] Match session detected!", "cyan")
                        self.add_log(f"[SIMULATOR] Locking {self.selected_agent_name}...", "info")
                        time.sleep(0.4)
                        if self.instalock_active:
                            self.add_log(f"[SIMULATOR] {self.selected_agent_name} locked successfully!", "success")
                            self.status = f"Simulated: {self.selected_agent_name} Locked!"
                            self.last_locked_match_id = "mock_match"
                            locked_successfully = True
                else:
                    self.status = "Simulator Ready (Auto-Lock Inactive)"
                time.sleep(0.8)
                continue

            # Real Local client API execution loop
            connected = self.local_api.detect()
            if connected:
                if not was_connected or connected == "reauth":
                    if connected == "reauth":
                        self.add_log("Riot Client port change detected! Re-connecting...", "cyan")
                    else:
                        self.add_log("Riot Client detected! Connecting...", "cyan")
                    success = self.local_api.authenticate()
                    if success:
                        self.add_log(f"Successfully connected on local port {self.local_api.port}.", "success")
                        self.add_log(f"User Profile: {self.local_api.username or 'Unknown'}", "success")
                        self.add_log(f"Region/Shard: {self.local_api.region.upper()} / {self.local_api.shard.upper()}", "cyan")
                        was_connected = True
                        locked_successfully = False
                    else:
                        self.add_log("Failed to authenticate with local client. Retrying...", "warning")
                        time.sleep(3)
                        continue

                # Parse manual region overrides if any
                if self.region_override:
                    r_override = self.region_override.lower()
                    self.local_api.region = r_override
                    self.local_api.shard = 'na' if r_override in ['latam', 'br', 'na'] else r_override

                if self.instalock_active:
                    if not self.selected_agent_uuid:
                        self.status = "Error: No agent selected"
                        self.instalock_active = False
                        time.sleep(1)
                        continue

                    self.status = f"Searching for lobby (Lock: {self.selected_agent_name})..."
                    match_id = self.local_api.get_pregame_match_id()
                    if match_id:
                        if match_id != self.last_locked_match_id:
                            self.add_log(f"Lobby detected! Match ID: {match_id[:8]}...", "cyan")
                            
                            # Anti-ban randomized delay (2.5s - 4.5s)
                            delay_time = random.uniform(2.5, 4.5)
                            self.add_log(f"Anti-ban active: waiting {delay_time:.2f}s...", "info")
                            time.sleep(delay_time)
                            
                            # Verify auto-lock is still toggled active after delay
                            if not self.instalock_active:
                                continue

                            self.add_log(f"Sending lock request for {self.selected_agent_name}...", "info")
                            success, res = self.local_api.lock_agent(match_id, self.selected_agent_uuid)
                            if success:
                                self.add_log(f"Successfully locked {self.selected_agent_name}!", "success")
                                self.status = f"{self.selected_agent_name} Locked!"
                                self.last_locked_match_id = match_id
                                locked_successfully = True
                            else:
                                self.add_log(f"Failed to lock agent: {res}", "warning")
                                time.sleep(self.poll_speed_ms / 1000.0)
                        else:
                            # Already locked inside this pregame lobby. Check every 5s if lobby is still active to detect dodge.
                            self.status = f"{self.selected_agent_name} Locked!"
                            self.interruptible_sleep(5)
                    else:
                        # Reset pregame match tracker
                        self.last_locked_match_id = None
                        
                        # Check if player is in an active core game to prevent LCU API spamming
                        core_match_id = self.local_api.get_coregame_match_id()
                        if core_match_id:
                             self.status = "In-game. Scanning paused..."
                             self.interruptible_sleep(10) # Sleep 10 seconds
                        else:
                            # In menu/queue. Scan every 1 second.
                            self.interruptible_sleep(1)
                else:
                    if locked_successfully:
                        self.status = f"{self.selected_agent_name} Locked!"
                    else:
                        self.status = "Connected. Waiting for Auto-Lock activation..."
                    time.sleep(1)
            else:
                if was_connected:
                    self.add_log("Lost connection to Riot Client.", "warning")
                    self.local_api.username = None
                    was_connected = False
                self.status = "Scanning for Valorant (launch game)..."
                time.sleep(2)
