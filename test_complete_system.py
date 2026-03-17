#!/usr/bin/env python3
"""
Complete System Testing Script
Tests laptop app connection to Pi5 production system
"""

import sys
import json
import time
import requests
import websocket
import threading
from datetime import datetime

class SystemTester:
    def __init__(self):
        # Load config
        with open('config/settings.json', 'r') as f:
            self.config = json.load(f)
        
        self.pi_ip = self.config['pi_ip']
        self.pi_port = self.config['pi_port']
        self.ws_port = self.config['websocket_port']
        
        self.base_url = f"http://{self.pi_ip}:{self.pi_port}"
        self.ws_base_url = f"ws://{self.pi_ip}:{self.pi_port}"  # WebSocket on same port as REST
        
        print(f"🧪 Testing system at {self.pi_ip}")
        print(f"   REST API: {self.base_url}")
        print(f"   WebSocket: {self.ws_base_url}")
        print()
    
    def test_network_connectivity(self):
        """Test basic network connectivity to Pi5"""
        print("1️⃣ Testing Network Connectivity...")
        
        try:
            import subprocess
            result = subprocess.run(['ping', '-n', '1', self.pi_ip], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print(f"   ✅ Pi5 is reachable at {self.pi_ip}")
                return True
            else:
                print(f"   ❌ Pi5 not reachable at {self.pi_ip}")
                return False
        except Exception as e:
            print(f"   ❌ Network test failed: {e}")
            return False
    
    def test_api_health(self):
        """Test API server health endpoint"""
        print("2️⃣ Testing API Server Health...")
        
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ API Server healthy")
                print(f"   📊 Status: {data.get('status')}")
                print(f"   🔗 Connected: {data.get('connected')}")
                print(f"   🤖 ROS2 Ready: {data.get('ros2_ready')}")
                return True
            else:
                print(f"   ❌ API Server unhealthy: {response.status_code}")
                return False
        except Exception as e:
            print(f"   ❌ API health check failed: {e}")
            return False
    
    def test_movement_commands(self):
        """Test movement command endpoints"""
        print("3️⃣ Testing Movement Commands...")
        
        # Test move command
        try:
            response = requests.post(f"{self.base_url}/move", 
                                   json={"linear": 0.5, "angular": 0.2}, 
                                   timeout=5)
            if response.status_code == 200:
                print("   ✅ Move command successful")
            else:
                print(f"   ❌ Move command failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"   ❌ Move command error: {e}")
            return False
        
        # Test stop command
        try:
            response = requests.post(f"{self.base_url}/stop", timeout=5)
            if response.status_code == 200:
                print("   ✅ Stop command successful")
            else:
                print(f"   ❌ Stop command failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"   ❌ Stop command error: {e}")
            return False
        
        return True
    
    def test_joint_control(self):
        """Test joint control endpoints"""
        print("4️⃣ Testing Joint Control...")
        
        try:
            response = requests.post(f"{self.base_url}/joint_control", 
                                   json={"joint": "J1A", "angle": 25}, 
                                   timeout=5)
            if response.status_code == 200:
                print("   ✅ Joint control successful")
                return True
            else:
                print(f"   ❌ Joint control failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"   ❌ Joint control error: {e}")
            return False
    
    def test_arm_positions(self):
        """Test arm position control"""
        print("5️⃣ Testing Arm Position Control...")
        
        try:
            positions = {"J1A": 25, "J2A": -30, "J1B": 15, "J2B": -20}
            response = requests.post(f"{self.base_url}/arm_positions", 
                                   json={"positions": positions}, 
                                   timeout=5)
            if response.status_code == 200:
                print("   ✅ Arm positions successful")
                return True
            else:
                print(f"   ❌ Arm positions failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"   ❌ Arm positions error: {e}")
            return False
    
    def test_camera_control(self):
        """Test camera control"""
        print("6️⃣ Testing Camera Control...")
        
        try:
            response = requests.post(f"{self.base_url}/camera_control", 
                                   json={"command": "OPEN"}, 
                                   timeout=5)
            if response.status_code == 200:
                print("   ✅ Camera control successful")
                return True
            else:
                print(f"   ❌ Camera control failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"   ❌ Camera control error: {e}")
            return False
    
    def test_websocket_video(self):
        """Test video WebSocket stream"""
        print("7️⃣ Testing Video WebSocket...")
        
        self.video_frames_received = 0
        
        def on_message(ws, message):
            try:
                data = json.loads(message)
                if data.get('type') == 'video_frame':
                    self.video_frames_received += 1
                    if self.video_frames_received == 1:
                        print(f"   ✅ First video frame received")
                        print(f"   📺 Format: {data.get('format')}")
                        print(f"   📐 Size: {data.get('width')}x{data.get('height')}")
            except Exception as e:
                print(f"   ⚠️ Video frame parse error: {e}")
        
        def on_error(ws, error):
            print(f"   ❌ Video WebSocket error: {error}")
        
        def on_close(ws, close_status_code, close_msg):
            print(f"   📡 Video WebSocket closed")
        
        try:
            ws = websocket.WebSocketApp(f"{self.ws_base_url}/ws/video",
                                      on_message=on_message,
                                      on_error=on_error,
                                      on_close=on_close)
            
            # Run for 3 seconds
            ws_thread = threading.Thread(target=ws.run_forever)
            ws_thread.daemon = True
            ws_thread.start()
            
            time.sleep(3)
            ws.close()
            
            if self.video_frames_received > 0:
                print(f"   ✅ Video stream working ({self.video_frames_received} frames)")
                return True
            else:
                print("   ❌ No video frames received")
                return False
                
        except Exception as e:
            print(f"   ❌ Video WebSocket test failed: {e}")
            return False
    
    def test_websocket_telemetry(self):
        """Test telemetry WebSocket stream"""
        print("8️⃣ Testing Telemetry WebSocket...")
        
        self.telemetry_received = 0
        
        def on_message(ws, message):
            try:
                data = json.loads(message)
                if data.get('type') == 'telemetry':
                    self.telemetry_received += 1
                    if self.telemetry_received == 1:
                        print(f"   ✅ First telemetry received")
                        sensors = data.get('sensors', {})
                        if 'imu' in sensors:
                            print(f"   🧭 IMU data available")
                        if 'joint_positions' in sensors:
                            print(f"   🦾 Joint data available")
            except Exception as e:
                print(f"   ⚠️ Telemetry parse error: {e}")
        
        def on_error(ws, error):
            print(f"   ❌ Telemetry WebSocket error: {error}")
        
        try:
            ws = websocket.WebSocketApp(f"{self.ws_base_url}/ws/telemetry",
                                      on_message=on_message,
                                      on_error=on_error)
            
            # Run for 2 seconds
            ws_thread = threading.Thread(target=ws.run_forever)
            ws_thread.daemon = True
            ws_thread.start()
            
            time.sleep(2)
            ws.close()
            
            if self.telemetry_received > 0:
                print(f"   ✅ Telemetry stream working ({self.telemetry_received} messages)")
                return True
            else:
                print("   ❌ No telemetry received")
                return False
                
        except Exception as e:
            print(f"   ❌ Telemetry WebSocket test failed: {e}")
            return False
    
    def test_laptop_app_startup(self):
        """Test laptop app can start"""
        print("9️⃣ Testing Laptop App Startup...")
        
        try:
            # Import main app
            sys.path.append('.')
            from main import main
            
            print("   ✅ Laptop app imports successful")
            print("   ℹ️ Run 'python main.py' to start the GUI")
            return True
            
        except Exception as e:
            print(f"   ❌ Laptop app startup test failed: {e}")
            return False
    
    def run_all_tests(self):
        """Run complete test suite"""
        print("🚀 Starting Complete System Test")
        print("=" * 50)
        
        tests = [
            self.test_network_connectivity,
            self.test_api_health,
            self.test_movement_commands,
            self.test_joint_control,
            self.test_arm_positions,
            self.test_camera_control,
            self.test_websocket_video,
            self.test_websocket_telemetry,
            self.test_laptop_app_startup
        ]
        
        passed = 0
        total = len(tests)
        
        for test in tests:
            try:
                if test():
                    passed += 1
                print()
            except Exception as e:
                print(f"   💥 Test crashed: {e}")
                print()
        
        print("=" * 50)
        print(f"🏁 Test Results: {passed}/{total} tests passed")
        
        if passed == total:
            print("🎉 ALL TESTS PASSED! System is ready!")
            print()
            print("Next steps:")
            print("1. Run: python main.py")
            print("2. Test all GUI features")
            print("3. Connect Teensy hardware for full testing")
        else:
            print("⚠️ Some tests failed. Check Pi5 system status.")
            print()
            print("Troubleshooting:")
            print("1. Ensure Pi5 system is running: ./start_complete_system.sh")
            print("2. Check Pi5 IP address matches config")
            print("3. Verify network connectivity")
        
        return passed == total

def main():
    """Main test function"""
    print("🧪 Pipeline Robot Complete System Tester")
    print(f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    tester = SystemTester()
    success = tester.run_all_tests()
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())