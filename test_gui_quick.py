#!/usr/bin/env python3
"""
Quick GUI test - just check if it starts without errors
"""

import sys
import json
from pathlib import Path

def test_gui_startup():
    """Test if GUI can start without errors"""
    try:
        # Load config
        config_path = Path("config/settings.json")
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        print(f"✅ Config loaded: Pi5 at {config['pi_ip']}:{config['pi_port']}")
        
        # Test imports
        from ui.main_window import MainWindow
        from networking.production_api_client import ProductionAPIClient
        from networking.production_ws_client import ProductionWebSocketClient
        
        print("✅ All imports successful")
        
        # Test API client creation
        api_client = ProductionAPIClient(config)
        print(f"✅ API client created: {api_client.base_url}")
        
        # Test WebSocket client creation
        ws_client = ProductionWebSocketClient(config)
        print(f"✅ WebSocket client created: {ws_client.pi_ip}:{ws_client.ws_port}")
        
        print("🎉 GUI startup test passed!")
        print("Run 'python main.py' to start the full GUI")
        
        return True
        
    except Exception as e:
        print(f"❌ GUI startup test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_gui_startup()
    sys.exit(0 if success else 1)