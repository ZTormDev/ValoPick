import os
import sys
import webview
from src.app import InstalockerApp
from src.bridge import ApiBridge

def get_resource_path(relative_path):
    """Obtains absolute path to resource, works for dev and PyInstaller packaging."""
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

if __name__ == '__main__':
    # Initialize application state
    app = InstalockerApp()
    app.start_background_thread()
    
    # Expose bridge endpoints to JavaScript
    bridge = ApiBridge(app)
    
    # Locate frontend UI template
    ui_path = get_resource_path(os.path.join("src", "ui", "index.html"))
    
    # Spawn native GUI window
    webview.create_window(
        title='ValoPick 2026 - Agent Instalocker',
        url=ui_path,
        width=1050,
        height=720,
        resizable=True,
        js_api=bridge
    )
    
    webview.start()
    app.running = False
