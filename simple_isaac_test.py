"""
Simple Isaac Sim connection test
Since Isaac Sim is already running, let's test the connection directly
"""

import sys
import os

def test_isaac_connection():
    """Test connection to running Isaac Sim"""
    print("🚀 Testing Isaac Sim Connection")
    print("=" * 40)
    
    # Add Isaac Sim to Python path
    isaac_path = "C:/isaac-sim"
    if isaac_path not in sys.path:
        sys.path.insert(0, isaac_path)
        print(f"✅ Added Isaac Sim to Python path: {isaac_path}")
    
    # Test imports
    print("\n🔍 Testing Isaac Sim imports...")
    try:
        import omni.isaac.core
        print("✅ omni.isaac.core imported successfully")
        
        from omni.isaac.core import World
        print("✅ World class imported")
        
        from omni.isaac.core.articulations import Articulation
        print("✅ Articulation class imported")
        
        print("✅ All Isaac Sim imports successful!")
        
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        print("\n💡 Try this:")
        print("1. Make sure Isaac Sim is fully loaded (wait 2-3 minutes)")
        print("2. Use Isaac Sim's Python instead:")
        print("   cd C:\\isaac-sim")
        print("   python.bat simple_isaac_test.py")
        return False
    
    # Test Isaac bridge
    print("\n🔍 Testing Isaac bridge...")
    try:
        from simulation.isaac_bridge import IsaacSimBridge
        
        bridge = IsaacSimBridge()
        print("✅ Isaac bridge created")
        
        # Test connection
        success = bridge.connect()
        if success:
            print("✅ Isaac Sim connection successful!")
            
            # Test joint update
            test_joints = {"pitch1_1": 0.2}
            bridge.update_joint_states(test_joints)
            print("✅ Joint update test passed")
            
            # Get state
            state = bridge.get_simulation_state()
            if state:
                print("✅ Simulation state retrieved")
                print(f"   Position: {state.get('position', 'N/A')}")
                print(f"   Joints: {len(state.get('joint_positions', {}))}")
            
            bridge.disconnect()
            print("✅ Disconnection successful")
            
            return True
        else:
            print("❌ Connection failed")
            return False
            
    except Exception as e:
        print(f"❌ Bridge test failed: {e}")
        return False

def test_gui_integration():
    """Test GUI integration"""
    print("\n🔍 Testing GUI integration...")
    
    try:
        # Test if GUI can run
        print("Testing GUI imports...")
        from ui.simulation_tab import SimulationTab
        print("✅ SimulationTab imported")
        
        from ui.widgets.simulation_widget import SimulationWidget
        print("✅ SimulationWidget imported")
        
        print("✅ GUI integration ready!")
        return True
        
    except Exception as e:
        print(f"❌ GUI test failed: {e}")
        return False

def main():
    """Main test"""
    print("Since Isaac Sim is already running, let's test the connection!\n")
    
    # Test 1: Isaac Sim connection
    isaac_ok = test_isaac_connection()
    
    # Test 2: GUI integration
    gui_ok = test_gui_integration()
    
    print("\n" + "=" * 50)
    if isaac_ok and gui_ok:
        print("🎉 ALL TESTS PASSED!")
        print("\n📋 Ready to use:")
        print("1. Keep Isaac Sim running")
        print("2. Run: python main.py")
        print("3. Go to Isaac Sim tab")
        print("4. Click 'Connect to Isaac Sim'")
        print("5. Move joint sliders to control robot!")
    else:
        print("❌ Some tests failed")
        if not isaac_ok:
            print("- Isaac Sim connection issues")
        if not gui_ok:
            print("- GUI integration issues")
    
    return isaac_ok and gui_ok

if __name__ == "__main__":
    success = main()
    input(f"\nPress Enter to exit...")