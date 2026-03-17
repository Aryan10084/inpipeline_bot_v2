"""
Test Isaac Sim Connection
Run this to test if GUI can send commands to Isaac Sim
"""

import socket
import json
import time

def test_isaac_connection():
    """Test connection to Isaac Sim"""
    print("🔍 Testing Isaac Sim connection...")
    
    try:
        # Test connection
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5.0)
        sock.connect(('localhost', 8765))
        
        print("✅ Connected to Isaac Sim!")
        
        # Send test command
        command = {
            'type': 'joint_position',
            'joint': 'pitch1_1',
            'position': 0.785  # 45 degrees in radians
        }
        
        sock.send(json.dumps(command).encode())
        sock.close()
        
        print("✅ Test command sent: pitch1_1 = 45°")
        print("Check Isaac Sim - robot should move!")
        
        return True
        
    except ConnectionRefusedError:
        print("❌ Isaac Sim not listening on port 8765")
        print("Make sure Isaac Sim listener script is running")
        return False
        
    except Exception as e:
        print(f"❌ Connection test failed: {e}")
        return False

def test_multiple_joints():
    """Test multiple joint commands"""
    print("\n🔍 Testing multiple joint commands...")
    
    test_positions = [
        {'pitch1_1': 0.5, 'pitch2_1': -0.3},
        {'pitch1_1': -0.5, 'pitch2_1': 0.3},
        {'roll1': 1.0, 'roll2': -1.0},
        {'pitch1_1': 0.0, 'pitch2_1': 0.0, 'roll1': 0.0, 'roll2': 0.0}
    ]
    
    for i, positions in enumerate(test_positions):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2.0)
            sock.connect(('localhost', 8765))
            
            command = {
                'type': 'multiple_joints',
                'positions': positions
            }
            
            sock.send(json.dumps(command).encode())
            sock.close()
            
            print(f"✅ Step {i+1}: {positions}")
            time.sleep(2)
            
        except Exception as e:
            print(f"❌ Step {i+1} failed: {e}")
            break
    
    print("✅ Multi-joint test complete!")

if __name__ == "__main__":
    print("🚀 Isaac Sim Connection Test")
    print("=" * 40)
    
    # Test basic connection
    if test_isaac_connection():
        time.sleep(2)
        
        # Test multiple joints
        test_multiple_joints()
        
        print("\n🎉 All tests complete!")
        print("If robot moved in Isaac Sim, your connection is working!")
    else:
        print("\n❌ Connection failed")
        print("Make sure:")
        print("1. Isaac Sim is running")
        print("2. Robot is loaded")
        print("3. Controller script is running")
        print("4. Listener script is running")
    
    input("\nPress Enter to exit...")