"""
Test script for Isaac Sim 5.1.0 integration
Run this to verify Isaac Sim is working before using the GUI
"""

import sys
import os

def test_isaac_sim_installation():
    """Test if Isaac Sim is properly installed"""
    print("🔍 Testing Isaac Sim 5.1.0 Installation...")
    
    try:
        # Test Isaac Sim imports
        import omni.isaac.core
        from omni.isaac.core import World
        from omni.isaac.core.utils.stage import add_reference_to_stage
        from omni.isaac.core.articulations import Articulation
        print("✅ Isaac Sim Python packages found")
        
        # Test URDF import capability
        from omni.isaac.urdf import _urdf
        print("✅ URDF import capability available")
        
        return True
        
    except ImportError as e:
        print(f"❌ Isaac Sim import failed: {e}")
        print("\n💡 Solutions:")
        print("1. Make sure Isaac Sim 5.1.0 is installed")
        print("2. Run this script using Isaac Sim's Python:")
        print('   cd "C:\\Users\\%USERNAME%\\AppData\\Local\\ov\\pkg\\isaac-sim-5.1.0"')
        print("   python.bat test_isaac_sim.py")
        return False

def test_urdf_file():
    """Test if URDF file exists and is valid"""
    print("\n🔍 Testing URDF File...")
    
    urdf_path = "sony urdf/sony urdf/urdf/sony_robot_fixed.urdf"
    
    if not os.path.exists(urdf_path):
        print(f"❌ URDF file not found: {urdf_path}")
        print("\n💡 Solutions:")
        print("1. Check file path is correct")
        print("2. Make sure sony_robot_fixed.urdf was created")
        return False
    
    print(f"✅ URDF file found: {urdf_path}")
    
    # Check file size
    size = os.path.getsize(urdf_path)
    print(f"✅ URDF file size: {size} bytes")
    
    # Basic URDF validation
    try:
        with open(urdf_path, 'r') as f:
            content = f.read()
            
        if '<robot' in content and '</robot>' in content:
            print("✅ URDF file appears valid")
        else:
            print("❌ URDF file appears corrupted")
            return False
            
        # Check joint limits
        if 'lower="-1.57"' in content and 'upper="1.57"' in content:
            print("✅ Joint limits are fixed")
        else:
            print("⚠️  Joint limits may not be fixed")
            
        return True
        
    except Exception as e:
        print(f"❌ Error reading URDF: {e}")
        return False

def test_isaac_sim_connection():
    """Test connection to Isaac Sim"""
    print("\n🔍 Testing Isaac Sim Connection...")
    
    try:
        from simulation.isaac_bridge import IsaacSimBridge
        
        # Create bridge
        bridge = IsaacSimBridge()
        print("✅ Isaac bridge created")
        
        # Test connection
        success = bridge.connect()
        
        if success:
            print("✅ Isaac Sim connection successful!")
            
            # Test basic functionality
            state = bridge.get_simulation_state()
            if state:
                print("✅ Simulation state retrieved")
            
            # Test joint update
            test_joints = {"pitch1_1": 0.5}
            bridge.update_joint_states(test_joints)
            print("✅ Joint update test passed")
            
            # Cleanup
            bridge.disconnect()
            print("✅ Disconnection successful")
            
            return True
        else:
            print("❌ Isaac Sim connection failed")
            return False
            
    except Exception as e:
        print(f"❌ Connection test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Isaac Sim 5.1.0 Integration Test")
    print("=" * 50)
    
    # Test 1: Installation
    if not test_isaac_sim_installation():
        print("\n❌ Installation test failed - stopping here")
        return False
    
    # Test 2: URDF file
    if not test_urdf_file():
        print("\n❌ URDF test failed - stopping here")
        return False
    
    # Test 3: Connection (only if Isaac Sim is running)
    print("\n⚠️  For connection test, make sure Isaac Sim is running!")
    input("Press Enter when Isaac Sim is fully loaded...")
    
    if test_isaac_sim_connection():
        print("\n🎉 All tests passed! Isaac Sim integration is ready!")
        print("\nNext steps:")
        print("1. Keep Isaac Sim running")
        print("2. Run: python main.py")
        print("3. Go to Isaac Sim tab")
        print("4. Click 'Connect to Isaac Sim'")
        return True
    else:
        print("\n❌ Connection test failed")
        print("\nTroubleshooting:")
        print("1. Make sure Isaac Sim is fully loaded")
        print("2. Check for error messages in Isaac Sim console")
        print("3. Try restarting Isaac Sim")
        return False

if __name__ == "__main__":
    success = main()
    
    if success:
        print("\n✅ Ready for GUI integration!")
    else:
        print("\n❌ Please fix issues before proceeding")
    
    input("\nPress Enter to exit...")