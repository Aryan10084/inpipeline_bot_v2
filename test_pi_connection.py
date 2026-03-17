#!/usr/bin/env python3
"""
Quick Pi5 Connection Test
Simple test to verify Pi5 is reachable and responding
"""

import json
import requests
import subprocess
import sys

def load_config():
    """Load Pi5 configuration"""
    try:
        with open('config/settings.json', 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Failed to load config: {e}")
        return None

def test_ping(ip):
    """Test basic network connectivity"""
    print(f"🏓 Pinging {ip}...")
    try:
        result = subprocess.run(['ping', '-n', '1', ip], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print(f"✅ Pi5 is reachable at {ip}")
            return True
        else:
            print(f"❌ Pi5 not reachable at {ip}")
            print("💡 Check:")
            print("   - Pi5 is powered on")
            print("   - Pi5 is connected to network")
            print("   - IP address is correct in config/settings.json")
            return False
    except Exception as e:
        print(f"❌ Ping failed: {e}")
        return False

def test_api(base_url):
    """Test API server"""
    print(f"🌐 Testing API at {base_url}...")
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API Server is running")
            print(f"   Status: {data.get('status', 'unknown')}")
            print(f"   Connected: {data.get('connected', False)}")
            print(f"   ROS2 Ready: {data.get('ros2_ready', False)}")
            return True
        else:
            print(f"❌ API Server error: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"❌ Cannot connect to API server")
        print("💡 Check:")
        print("   - Pi5 system is running: ./start_complete_system.sh")
        print("   - API server is listening on port 8000")
        return False
    except Exception as e:
        print(f"❌ API test failed: {e}")
        return False

def main():
    """Main test function"""
    print("🔍 Quick Pi5 Connection Test")
    print("=" * 40)
    
    # Load config
    config = load_config()
    if not config:
        return 1
    
    pi_ip = config.get('pi_ip', '192.168.1.100')
    pi_port = config.get('pi_port', 8000)
    base_url = f"http://{pi_ip}:{pi_port}"
    
    print(f"Target: {pi_ip}:{pi_port}")
    print()
    
    # Test network connectivity
    if not test_ping(pi_ip):
        return 1
    
    print()
    
    # Test API server
    if not test_api(base_url):
        return 1
    
    print()
    print("🎉 Pi5 connection successful!")
    print("✨ Ready to run full system test: python test_complete_system.py")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())