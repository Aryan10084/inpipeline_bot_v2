"""
Script to load Sony robot URDF in Isaac Sim
Copy and paste this into Isaac Sim Script Editor
"""

import os
from omni.isaac.core.utils.stage import add_reference_to_stage
from omni.isaac.urdf import _urdf
import omni.usd

def load_sony_robot():
    """Load Sony robot URDF into Isaac Sim"""
    
    # URDF path (update this to your actual path)
    urdf_path = r"C:\Users\gamer\Documents\Projects\inpipeline_bot\sony urdf\sony urdf\urdf\sony_robot_fixed.urdf"
    
    # Check if file exists
    if not os.path.exists(urdf_path):
        print(f"❌ URDF file not found: {urdf_path}")
        print("Please check the path and try again")
        return False
    
    print(f"✅ Found URDF file: {urdf_path}")
    
    # Robot prim path in Isaac Sim
    robot_prim_path = "/World/SonyRobot"
    
    try:
        print("🔄 Loading robot URDF...")
        
        # Import URDF using Isaac Sim 5.1.0 method
        urdf_interface = _urdf.acquire_urdf_interface()
        
        # Import configuration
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
        
        # Parse and import URDF
        result = urdf_interface.parse_urdf(
            urdf_path=urdf_path,
            import_config=import_config,
            prim_path=robot_prim_path
        )
        
        if result:
            print("✅ Robot loaded successfully!")
            print(f"   Robot path: {robot_prim_path}")
            print("   You should see the robot in the 3D viewport")
            
            # Get stage and print robot info
            stage = omni.usd.get_context().get_stage()
            robot_prim = stage.GetPrimAtPath(robot_prim_path)
            
            if robot_prim:
                print(f"   Robot prim found: {robot_prim.GetName()}")
                
                # List joints
                joints = []
                for child in robot_prim.GetAllChildren():
                    if "joint" in child.GetName().lower() or any(joint_name in child.GetName() for joint_name in ["pitch", "roll"]):
                        joints.append(child.GetName())
                
                print(f"   Found joints: {joints}")
            
            return True
        else:
            print("❌ Failed to load robot URDF")
            return False
            
    except Exception as e:
        print(f"❌ Error loading robot: {e}")
        print("Make sure Isaac Sim is fully loaded and try again")
        return False

# Run the function
if __name__ == "__main__":
    print("🚀 Loading Sony Robot in Isaac Sim...")
    success = load_sony_robot()
    
    if success:
        print("\n🎉 Robot loaded! Next steps:")
        print("1. Check the 3D viewport - you should see your robot")
        print("2. Run the ROS2 bridge script")
        print("3. Test with your GUI")
    else:
        print("\n❌ Loading failed. Check the error messages above.")