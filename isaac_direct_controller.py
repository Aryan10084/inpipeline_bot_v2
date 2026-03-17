"""
Direct Isaac Sim Controller (No ROS2 Required)
Copy and paste this into Isaac Sim Script Editor
"""

from omni.isaac.core import World
from omni.isaac.core.articulations import Articulation
import asyncio
import time

class DirectIsaacController:
    def __init__(self):
        self.world = World.instance()
        if self.world is None:
            self.world = World()
        
        self.robot = None
        self.find_robot()
        
        # Joint control
        self.target_positions = {}
        self.joint_names = [
            "pitch1_1", "pitch2_1", "roll1",
            "pitch1_2", "pitch2_2", "roll2", "roll3"
        ]
        
        print("Direct Isaac Sim Controller initialized!")
    
    def find_robot(self):
        """Find robot in scene"""
        try:
            # Try to find articulation in scene
            articulations = self.world.scene.get_objects_by_type(Articulation)
            if articulations:
                self.robot = list(articulations.values())[0]
                print(f"✅ Found robot: {self.robot.name}")
                
                # Get joint info
                if hasattr(self.robot, 'num_dof'):
                    print(f"   Robot has {self.robot.num_dof} degrees of freedom")
                
                return True
            else:
                print("❌ No robot found in scene")
                return False
                
        except Exception as e:
            print(f"Error finding robot: {e}")
            return False
    
    def set_joint_position(self, joint_name, position_radians):
        """Set single joint position"""
        if not self.robot:
            return False
        
        try:
            # Find joint index
            joint_index = None
            
            # Try different methods to find joint
            if hasattr(self.robot, 'get_dof_index'):
                try:
                    joint_index = self.robot.get_dof_index(joint_name)
                except:
                    pass
            
            if joint_index is not None:
                # Set joint position
                self.robot.set_joint_position(position_radians, joint_index)
                print(f"Set {joint_name} to {position_radians:.3f} rad")
                return True
            else:
                print(f"Joint {joint_name} not found")
                return False
                
        except Exception as e:
            print(f"Error setting joint {joint_name}: {e}")
            return False
    
    def set_multiple_joints(self, joint_positions):
        """Set multiple joint positions"""
        success_count = 0
        for joint_name, position in joint_positions.items():
            if self.set_joint_position(joint_name, position):
                success_count += 1
        
        print(f"Set {success_count}/{len(joint_positions)} joints")
        return success_count > 0
    
    def get_joint_positions(self):
        """Get current joint positions"""
        if not self.robot:
            return {}
        
        try:
            positions = self.robot.get_joint_positions()
            if positions is not None:
                joint_dict = {}
                for i, name in enumerate(self.joint_names):
                    if i < len(positions):
                        joint_dict[name] = float(positions[i])
                return joint_dict
        except Exception as e:
            print(f"Error getting joint positions: {e}")
        
        return {}
    
    def demo_movement(self):
        """Demo robot movement"""
        print("🚀 Starting demo movement...")
        
        # Demo positions
        demo_positions = [
            {"pitch1_1": 0.5, "pitch2_1": -0.3},
            {"pitch1_1": -0.5, "pitch2_1": 0.3},
            {"roll1": 1.0, "roll2": -1.0},
            {"pitch1_1": 0.0, "pitch2_1": 0.0, "roll1": 0.0, "roll2": 0.0}
        ]
        
        for i, positions in enumerate(demo_positions):
            print(f"Demo step {i+1}: {positions}")
            self.set_multiple_joints(positions)
            time.sleep(2)
        
        print("✅ Demo complete!")

# Create controller instance
controller = DirectIsaacController()

# Test basic functionality
if controller.robot:
    print("\n🎉 Robot controller ready!")
    print("\nAvailable commands:")
    print("controller.set_joint_position('pitch1_1', 0.5)")
    print("controller.set_multiple_joints({'pitch1_1': 0.5, 'pitch2_1': -0.3})")
    print("controller.get_joint_positions()")
    print("controller.demo_movement()")
    
    # Run demo
    print("\nRunning demo in 3 seconds...")
    time.sleep(3)
    controller.demo_movement()
else:
    print("❌ Robot not found. Make sure robot is loaded in scene.")