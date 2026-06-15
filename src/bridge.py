class ApiBridge:
    """Methods exposed to pywebview JavaScript engine."""
    def __init__(self, app):
        self.app = app

    def get_agents(self):
        """Returns the sorted list of loaded agents."""
        return self.app.agents

    def get_state(self):
        """Returns the current state of the application backend."""
        return {
            "status": self.app.status,
            "selected_agent_uuid": self.app.selected_agent_uuid,
            "selected_agent_name": self.app.selected_agent_name,
            "instalock_active": self.app.instalock_active,
            "mock_mode": self.app.mock_mode,
            "region_override": self.app.region_override,
            "poll_speed_ms": self.app.poll_speed_ms,
            "logs": self.app.logs,
            "valorant_connected": self.app.local_api.connected,
            "username": self.app.local_api.username if self.app.local_api.connected else None,
            "region_detected": self.app.local_api.region if self.app.local_api.connected else None
        }

    def select_agent(self, uuid, name):
        """Sets the selected agent target."""
        self.app.selected_agent_uuid = uuid
        self.app.selected_agent_name = name
        self.app.add_log(f"Target Agent selected: {name}", "info")
        return True

    def toggle_instalock(self, active):
        """Toggles the auto-instalock loop state."""
        self.app.instalock_active = active
        if not active:
            self.app.last_locked_match_id = None
        status_txt = "ACTIVATED" if active else "DEACTIVATED"
        level = "success" if active else "warning"
        self.app.add_log(f"Auto-Instalock has been {status_txt}", level)
        return True

    def toggle_mock_mode(self, active):
        """Toggles mock simulator mode."""
        self.app.mock_mode = active
        self.app.instalock_active = False
        mode_txt = "Simulator (Mock)" if active else "Real (Valorant Client)"
        self.app.add_log(f"Switched execution mode to: {mode_txt}", "cyan")
        if not active:
            self.app.local_api.connected = False
        return True

    def set_region_override(self, region):
        """Applies manual region overrides."""
        if region == "auto":
            self.app.region_override = None
            self.app.add_log("Region set to Auto-Detect.", "info")
        else:
            self.app.region_override = region
            self.app.add_log(f"Forced manual region: {region.upper()}", "cyan")
        return True

    def set_poll_speed(self, ms):
        """Sets the scan rate interval in milliseconds."""
        self.app.poll_speed_ms = int(ms)
        self.app.add_log(f"Scanning interval speed set to: {ms}ms", "info")
        return True

    def clear_logs(self):
        """Clears the console logs buffer."""
        self.app.logs = []
        self.app.add_log("Event console cleared.", "info")
        return True
