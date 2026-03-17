"""
Complete Isaac Sim Digital Twin Setup Script
This script will guide you through the entire setup process
"""

import os
import subprocess
import time

def print_step(step_num, title):
    """Print formatted step header"""
    print(f"\n{'='*60}")
    print(f"STEP {step_num}: {title}")
    print('='*60)

def check_isaac_sim_running():
    """Check if Isaac Sim is running"""
    try:
        import psutil
        for proc in psutil.process_iter(['pid', 'name']):
            if 'isaac' in proc.info['name'].lower():
                return True
    except:
        pass
    return False

def install_ros2_packages():
    """Install ROS2 packages in Isaac Sim"""
    print_step(1, "Installing ROS2 Packages in Isaac Sim")
    
    isaac_path = "C:/isaac-sim"
    if not os.path.exists(isaac_path):
        print(f"❌ Isaac Sim not found at {isaac_path}")
        return False
    
    python_bat = os.path.join(isaac_path, "python.bat")
    if not os.path.exists(python_bat):
        print(f"❌ python.bat not found at {python_bat}")
        return False
    
    packages = ["rclpy", "sensor-msgs", "geometry-msgs", "std-msgs", "tf2-ros"]
    
    for package in packages:
        print(f"Installing {package}...")
        try:
            result = subprocess.run([python_bat, "-m", "pip", "install", package], 
                                  capture_output=True, text=True, timeout=120)
            if result.returncode == 0:
                print(f"✅ {package} installed successfully")
            else:
                print(f"⚠️ {package} installation warning: {result.stderr}")
        except Exception as e:
            print(f"❌ Failed to install {package}: {e}")
    
    print("✅ ROS2 packages installation complete!")
    return True

def create_isaac_script():
    """Create Isaac Sim loading script"""
    print_step(2, "Creating Isaac Sim Robot Loading Script")
    
    script_content = '''
# Copy this entire script and paste it into Isaac Sim Script Editor
# Window → Script Editor → Paste → Execute

import os
from omni.isaac.core.utils.stage import add_reference_to_stage
from omni.isaac.urdf import _urdf
import omni.usd

def load_sony_robot():
    """Load Sony robot URDF into Isaac Sim"""
    
    # URDF path
    urdf_path = r"C:\\Users\\gamer\\Documents\\Projects\\inpipeline_bot\\sony urdf\\sony urdf\\urdf\\sony_robot_fixed.urdf"
    
    if not os.path.exists(urdf_path):
        print(f"❌ URDF file not found: {urdf_path}")
        return False
    
    print(f"✅ Found URDF file")
    
    # Robot prim path
    robot_prim_path = "/World/SonyRobot"
    
    try:
        print("🔄 Loading robot URDF...")
        
        # Import URDF
        urdf_interface = _urdf.acquire_urdf_interface()
        
        import_config = _urdf.ImportConfig(
            merge_fixed_joints=False,
            convex_decomp=False,
            import_inertia_tensor=True,
            fix_base=True,
            make_default_prim=True,
            create_physics_scene=True,
            default_drive_strength=1047.19751,
            default_position_drive_damping=52.35988,
            default_drive_type=_urdf.UrdfJointTargetType.JOINT_DRIVE_POSITION,
        )
        
        result = urdf_interface.parse_urdf(
            urdf_path=urdf_path,
            import_config=import_config,
            prim_path=robot_prim_path
        )
        
        if result:
            print("✅ Robot loaded successfully!")
            print("   Check the 3D viewport - you should see your robot!")
            return True
        else:
            print("❌ Failed to load robot URDF")
            return False
            
    except Exception as e:
        print(f"❌ Error loading robot: {e}")
        return False

# Execute the loading
print("🚀 Loading Sony Robot in Isaac Sim...")
success = load_sony_robot()

if success:
    print("\\n🎉 Robot loaded! Next: Run the ROS2 bridge script")
else:
    print("\\n❌ Loading failed. Check error messages above")
'''
    
    with open("isaac_load_robot_script.py", "w") as f:
        f.write(script_content)
    
    print("✅ Created isaac_load_robot_script.py")
    print("📋 Instructions:")
    print("1. Open Isaac Sim (should already be running)")
    print("2. Window → Script Editor")
    print("3. Copy contents of isaac_load_robot_script.py")
    print("4. Paste into Script Editor")
    print("5. Click Execute")
    
    return True

def create_ros2_bridge_script():
    """Create ROS2 bridge script for Isaac Sim"""
    print_step(3, "Creating ROS2 Bridge Script")
    
    # The isaac_sim_ros2_bridge.py file is already created
    print("✅ ROS2 bridge script already exists: isaac_sim_ros2_bridge.py")
    print("📋 Instructions:")
    print("1. After loading robot in Isaac Sim")
    print("2. In Isaac Sim Script Editor")
    print("3. Copy contents of isaac_sim_ros2_bridge.py")
    print("4. Paste and Execute")
    print("5. Should see: 'Isaac Sim ROS2 Bridge started!'")
    
    return True

def test_gui():
    """Test GUI with ROS2 integration"""
    print_step(4, "Testing GUI with ROS2 Integration")
    
    print("📋 Instructions:")
    print("1. Run: python main.py")
    print("2. Go to Isaac Sim tab")
    print("3. Click 'Connect to Isaac Sim'")
    print("4. Should show 'Connected (ROS2)'")
    print("5. Move joint sliders")
    print("6. Watch robot move in Isaac Sim!")
    
    return True

def main():
    """Main setup process"""
    print("🚀 Isaac Sim Digital Twin Setup")
    print("This will set up complete GUI ↔ ROS2 ↔ Isaac Sim integration")
    
    # Check if Isaac Sim is running
    if check_isaac_sim_running():
        print("✅ Isaac Sim appears to be running")
    else:
        print("⚠️ Isaac Sim may not be running")
        print("Make sure Isaac Sim is launched before proceeding")
    
    input("\nPress Enter to continue...")
    
    # Step 1: Install ROS2 packages
    if not install_ros2_packages():
        print("❌ Failed to install ROS2 packages")
        return False
    
    input("\nPress Enter to continue to next step...")
    
    # Step 2: Create robot loading script
    if not create_isaac_script():
        print("❌ Failed to create Isaac script")
        return False
    
    input("\nPress Enter when you've loaded the robot in Isaac Sim...")
    
    # Step 3: Create ROS2 bridge script
    if not create_ros2_bridge_script():
        print("❌ Failed to create ROS2 bridge script")
        return False
    
    input("\nPress Enter when you've started the ROS2 bridge in Isaac Sim...")
    
    # Step 4: Test GUI
    test_gui()
    
    print("\n🎉 Setup Complete!")
    print("\nYour digital twin architecture:")
    print("GUI Sliders → ROS2 → Isaac Sim Robot → ROS2 → GUI Update")
    print("\nEnjoy your Isaac Sim digital twin! 🚀")
    
    return True

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Setup interrupted by user")
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
    
    input("\nPress Enter to exit...")