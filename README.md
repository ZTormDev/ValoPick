# ValoPick 2026 - Valorant Agent Auto-Instalocker

ValoPick is a premium, modern desktop companion app for Valorant that automates the agent selection and locking phase during match lobbies. Built with Python, `pywebview`, and Riot's local client APIs, it features a sleek dark sci-fi dashboard with dynamic, agent-specific glows, a scrolling event console, and responsive controls.

## Key Features

*   **Riot Local API Integration:** Detects local processes, parses client credentials automatically via the lockfile, and establishes a secure local connection.
*   **Automatic Region & Server Mapping:** Dynamically resolves your server deployment (supporting NA, LATAM, BR, EU, AP, and KR) to prevent connection issues.
*   **Persistent Auto-Lock:** Toggling the auto-lock keeps the status active permanently across queue matches, resetting only when a new lobby queue starts.
*   **Anti-Ban Randomized Delay:** Fuses a safety delay of `2.5 - 4.5` seconds simulating human reaction speeds, safeguarding accounts from automated clicker bans.
*   **Dynamic Responsive UI:** Implements fluid grid card wrapping and fixed header layouts to fit screens of all sizes beautifully.
*   **Event Logs Stream:** Real-time stream of local LCU actions with full support for mouse cursor highlights and text selections.

---

## Codebase Architecture

```text
ValoPick/
├── dist/                  # Compiled standalone executable
├── src/
│   ├── __init__.py
│   ├── local_api.py       # Handles credentials extraction & LCU REST endpoints
│   ├── app.py             # Manages thread loops, state logic & anti-ban rules
│   ├── bridge.py          # Bridges JS actions to Python method calls
│   └── ui/
│       └── index.html     # Responsive, Valorant-themed frontend interface
├── icon.ico               # Desktop application icon
├── main.py                # Root startup entry point
├── requirements.txt       # Dependencies manifest
└── README.md              # Project documentation
```

---

## Getting Started

### Prerequisites

Ensure you have Python 3.8+ installed.

### Installing Dependencies

Install python libraries listed in `requirements.txt`:
```bash
pip install -r requirements.txt
```

### Running from Source

Simply execute `main.py`:
```bash
python main.py
```

### Compiling to a Standalone `.exe`

To compile into a portable executable, install `pyinstaller` and build from the spec file:
```bash
pip install pyinstaller
pyinstaller --clean ValoPick.spec
```
The output executable will be generated at `./dist/ValoPick.exe`.

---

## Disclaimer

ValoPick interacts directly with local Riot Client endpoints. While it utilizes the same API calls as the official Valorant client itself, Riot Games does not support third-party automation tools. Use this utility responsibly and at your own discretion.
