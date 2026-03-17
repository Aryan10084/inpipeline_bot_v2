"""
Simple Isaac Sim Controller - Compatible Version
Copy and paste this into Isaac Sim Script Editor
"""

import omni.usd
from pxr import Usd, UsdGeom, Gf
import time

class SimpleIsaacController:
    def __init__(self):
        self.stage = omni.usd.get_context().get_stage()
        self.robot_prim = None
        self.joints = {}
        
        self.find_robot()
        print("Simple Isaac Sim Controller initialized!")
    
    def find_robot(self):
        """Find robot in USD stage"""
        try:
            # Look for robot in stage
            for prim in self.stage.Traverse():
                prim_name = str(prim.GetPath())
                
                # Look for robot-related prims
                if any(name in prim_name.lower() for name in ['robot', 'sony', 'urdf']):
                    if prim.IsA(UsdGeom.Xform) and len(list(prim.GetChildren())) > 3:
                        self.robot_prim = prim
                        print(f"✅ Found robot: {prim_name}")
                        self.find_joints()
                        return True
            
            print("❌ Robot not found in stage")
            return False
            
        except Exception as e:
            print(f"Error finding robot: {e}")
            return False
    
    def find_joints(self):
        """Find joints in robot"""
        if not self.robot_prim:
            return
        
        joint_names = ["pitch1_1", "pitch2_1", "roll1", "pitch1_2", "pitch2_2", "roll2", "roll3"]
        
        try:
            # Traverse robot hierarchy to find joints
            for prim in Usd.PrimRange(self.robot_prim):
                prim_name = prim.GetName()
                prim_path = str(prim.GetPath())
                
                # Check if this prim matches our joint names
                for joint_name in joint_names:
                    if joint_name in prim_name or joint_name in prim_path:
                        self.joints[joint_name] = prim
                        print(f"   Found joint: {joint_name} -> {prim_path}")
            
            print(f"✅ Found {len(self.joints)} joints: {list(self.joints.keys())}")
            
        except Exception as e:
            print(f"Error finding joints: {e}")
    
    def set_joint_rotation(self, joint_name, angle_degrees):
        """Set joint rotation in degrees"""
        if joint_name not in self.joints:
            print(f"Joint {joint_name} not found")
            return False
        
        try:
            joint_prim = self.joints[joint_name]
            
            # Try to set rotation using transform
            xform = UsdGeom.Xformable(joint_prim)
            
            # Create rotation matrix
            rotation = Gf.Rotation(Gf.Vec3d(0, 0, 1), angle_degrees)
            transform = Gf.Matrix4d().SetRotate(rotation)
            
            # Set transform
            xform.ClearXformOpOrder()
            rotate_op = xform.AddRotateZOp()
            rotate_op.Set(angle_degrees)
            
            print(f"Set {joint_name} to {angle_degrees}°")
            return True
            
        except Exception as e:
            print(f"Error setting joint {joint_name}: {e}")
            return False
    
    def demo_movement(self):
        """Demo robot movement"""
        print("🚀 Starting demo movement...")
        
        # Demo sequence
        demo_steps = [
            {"pitch1_1": 30, "pitch2_1": -20},
            {"pitch1_1": -30, "pitch2_1": 20},
            {"roll1": 45, "roll2": -45},
            {"pitch1_1": 0, "pitch2_1": 0, "roll1": 0, "roll2": 0}
        ]
        
        for i, positions in enumerate(demo_steps):
            print(f"Demo step {i+1}: {positions}")
            for joint_name, angle in positions.items():
                self.set_joint_rotation(joint_name, angle)
            time.sleep(2)
        
        print("✅ Demo complete!")
    
    def list_all_prims(self):
        """List all prims in stage for debugging"""
        print("\n📋 All prims in stage:")
        for prim in self.stage.Traverse():
            prim_path = str(prim.GetPath())
            prim_type = prim.GetTypeName()
            print(f"   {prim_path} ({prim_type})")

# Create controller
controller = SimpleIsaacController()

# Show available commands
print("\n🎉 Controller ready!")
print("\nAvailable commands:")
print("controller.set_joint_rotation('pitch1_1', 30)")
print("controller.demo_movement()")
print("controller.list_all_prims()  # For debugging")

# Test if robot was found
if controller.robot_prim:
    print(f"\n✅ Robot found with {len(controller.joints)} joints")
    
    # Run demo
    print("\nRunning demo in 3 seconds...")
    time.sleep(3)
    controller.demo_movement()
else:
    print("\n❌ Robot not found. Listing all prims for debugging:")
    controller.list_all_prims()