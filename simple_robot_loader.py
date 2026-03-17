"""
Simple Robot Loader for Isaac Sim
Copy and paste this into Isaac Sim Script Editor
"""

import os
from omni.isaac.urdf import _urdf

def load_robot_simple():
    """Load robot with minimal configuration"""
    
    # URDF path
    urdf_path = r"C:\Users\gamer\Documents\Projects\inpipeline_bot\sony urdf\sony urdf\urdf\sony_robot_fixed.urdf"
    
    # Check if file exists
    if not os.path.exists(urdf_path):
        print(f"❌ URDF file not found: {urdf_path}")
        return False
    
    print(f"✅ Found URDF file: {urdf_path}")
    
    try:
        print("🔄 Loading robot with simple configuration...")
        
        # Get URDF interface
        urdf_interface = _urdf.acquire_urdf_interface()
        
        # Simple import configuration
        import_config = _urdf.ImportConfig()
        import_config.merge_fixed_joints = False
        import_config.convex_decomp = False
        import_config.import_inertia_tensor = True
        import_config.fix_base = True
        import_config.make_default_prim = True
        import_config.create_physics_scene = True
        
        # Robot path in scene
        robot_prim_path = "/World/SonyRobot"
        
        # Parse URDF
        result = urdf_interface.parse_urdf(
            urdf_path=urdf_path,
            import_config=import_config,
            prim_path=robot_prim_path
        )
        
        if result:
            print("✅ Robot loaded successfully!")
            print(f"   Robot path: {robot_prim_path}")
            print("   Check the 3D viewport - you should see your robot!")
            
            # Try to get robot info
            try:
                import omni.usd
                stage = omni.usd.get_context().get_stage()
                robot_prim = stage.GetPrimAtPath(robot_prim_path)
                
                if robot_prim:
                    print(f"   Robot prim confirmed: {robot_prim.GetName()}")
                    
                    # Count children (links/joints)
                    children = list(robot_prim.GetAllChildren())
                    print(f"   Robot has {len(children)} components")
                    
            except Exception as e:
                print(f"   Info gathering failed: {e}")
            
            return True
        else:
            print("❌ Failed to parse URDF")
            return False
            
    except Exception as e:
        print(f"❌ Error loading robot: {e}")
        print("   Try using File → Import instead")
        return False

# Execute the function
print("🚀 Simple Robot Loader for Isaac Sim")
print("=" * 50)
success = load_robot_simple()

if success:
    print("\n🎉 SUCCESS! Robot loaded in Isaac Sim!")
    print("\nNext steps:")
    print("1. Look at the 3D viewport - you should see your robot")
    print("2. Run the ROS2 bridge script")
    print("3. Test with your GUI")
else:
    print("\n❌ FAILED! Try manual import:")
    print("1. File → Import")
    print("2. Browse to: sony urdf/sony urdf/urdf/sony_robot_fixed.urdf")
    print("3. Click Import")