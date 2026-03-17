#!/usr/bin/env python3
"""
Quick test for the API fixes
"""

import json
import requests
import websocket
import threading
import time

def load_config():
    with open('config/settings.json', 'r') as f:
        return json.load(f)

def test_arm_positions():
    """Test the new arm_positions endpoint"""
    config = load_config()
    base_url = f"http://{config['pi_ip']}:{config['pi_port']}"
    
    print("🦾 Testing arm_positions endpoint...")
    
    try:
        positions = {"J1A": 25, "J2A": -30, "J1B": 15, "J2B": -20}
        response = requests.post(f"{base_url}/arm_positions", 
                               json={"positions": positions}, 
                               timeout=5)
        if response.status_code == 200:
            print("   ✅ arm_positions endpoint working!")
            return True
        else:
            print(f"   ❌ arm_positions failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ arm_positions error: {e}")
        return False

def test_websocket_connection():
    """Test WebSocket connection on correct port"""
    config = load_config()
    ws_url = f"ws://{config['pi_ip']}:{config['pi_port']}/ws/video"
    
    print(f"📺 Testing WebSocket at {ws_url}...")
    
    connected = False
    
    def on_open(ws):
        nonlocal connected
        connected = True
        print("   ✅ WebSocket connected!")
        ws.close()
    
    def on_error(ws, error):
        print(f"   ❌ WebSocket error: {error}")
    
    try:
        ws = websocket.WebSocketApp(ws_url,
                                  on_open=on_open,
                                  on_error=on_error)
        
        ws_thread = threading.Thread(target=ws.run_forever)
        ws_thread.daemon = True
        ws_thread.start()
        
        time.sleep(2)
        
        if connected:
            return True
        else:
            print("   ❌ WebSocket connection failed")
            return False
            
    except Exception as e:
        print(f"   ❌ WebSocket test error: {e}")
        return False

def main():
    print("🔧 Testing API Fixes")
    print("=" * 30)
    
    # Test 1: arm_positions endpoint
    test1 = test_arm_positions()
    
    # Test 2: WebSocket connection
    test2 = test_websocket_connection()
    
    print()
    if test1 and test2:
        print("🎉 All fixes working! Run full test now:")
        print("   python test_complete_system.py")
    else:
        print("⚠️ Some fixes need attention on Pi5")
        print("   Make sure Pi5 is running the updated api_server.py")

if __name__ == "__main__":
    main()