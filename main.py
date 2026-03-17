#!/usr/bin/env python3
"""
Pipeline Inspection Robot - Laptop Control Software
Main entry point for the PySide6 application
"""

import sys
import json
from pathlib import Path
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from ui.main_window import MainWindow


def load_config():
    """Load application configuration"""
    config_path = Path("config/settings.json")
    if config_path.exists():
        with open(config_path, 'r') as f:
            return json.load(f)
    return {}


def main():
    # Enable high DPI scaling
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    app = QApplication(sys.argv)
    app.setApplicationName("Pipeline Inspector Control")
    app.setOrganizationName("RoboticsLab")
    
    # Check for mock/demo mode
    mock_mode = "--mock" in sys.argv or "--demo" in sys.argv
    
    # Load configuration
    config = load_config()
    config['mock_mode'] = mock_mode
    
    # Create and show main window
    window = MainWindow(config)
    window.show()
    
    if mock_mode:
        print("🎭 MOCK MODE ENABLED - Simulating robot data for demo")
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
