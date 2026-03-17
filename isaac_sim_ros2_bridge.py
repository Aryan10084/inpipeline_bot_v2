"""
Isaac Sim ROS2 Bridge
Connects Isaac Sim robot to ROS2 for digital twin functionality
Run this inside Isaac Sim Script Editor
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from geometry_msgs.msg import Twist
from std_msgs.msg import Float32MultiArray
import numpy as np
import time

# Isaac Sim imports
try:
    from omni.isaac.core import World
    from omni.isaac.core.articulations import Articulation
    from omni.isaac.core.utils.stage import get_stage_units
    ISAAC_AVAILABLE = True
except ImportError:
    print("Isaac Sim not available - this script must run inside Isaac Sim")
    ISAAC_AVAILABLE = False

class IsaacSimROS2Bridge(Node):
    def __init__(self):
        super().__init__('isaac_sim_bridge')
        
        if not ISAAC_AVAILABLE:
            self.get_logger().error("Isaac Sim modules not available!")
            return
        
        # Initialize Isaac Sim World
        self.world = World.instance()
        if self.world is None:
            self.world = World()
            self.get_logger().info("Created new Isaac Sim World")
        
        # Wait for robot to be loaded
        self.robot = None
        self.find_robot()
        
        # ROS2 Publishers
        self.joint_state_pub = self.create_publisher(
            JointState, '/joint_states', 10)
        
        self.robot_status_pub = self.create_publisher(
            Float32MultiArray, '/robot_status', 10)
        
        # ROS2 Subscribers
        self.joint_cmd_sub = self.create_subscription(
            JointState, '/joint_commands', self.joint_command_callback, 10)
        
        self.cmd_vel_sub = self.create_subscription(
            Twist, '/cmd_vel', self.cmd_vel_callback, 10)
        
        # Timer for publishing joint states
        self.timer = self.create_timer(0.05, self.publish_joint_states)  # 20Hz
        
        # Joint names from your URDF
        self.joint_names = [
            "pitch1_1", "pitch2_1", "roll1",
            "pitch1_2", "pitch2_2", "roll2", "roll3"
        ]
        
        self.get_logger().info("Isaac Sim ROS2 Bridge started!")
        self.get_logger().info(f"Looking for robot with joints: {self.joint_names}")
    
    def find_robot(self):
        """Find robot in Isaac Sim scene"""
        try:
            # Try different possible robot names
            robot_names = ["SonyRobot", "sony_robot", "Robot", "robot"]
            
            for name in robot_names:
                try:
                    self.robot = self.world.scene.get_object(name)
                    if self.robot is not None:
                        self.get_logger().info(f"Found robot: {name}")
                        return
                except:
                    continue
            
            # If not found, try to get first articulation
            try:
                articulations = self.world.scene.get_objects_by_type(Articulation)
                if articulations:
                    self.robot = list(articulations.values())[0]
                    self.get_logger().info(f"Using first articulation as robot")
                    return
            except:
                pass
            
            self.get_logger().warn("Robot not found in scene. Load URDF first!")
            
        except Exception as e:
            self.get_logger().error(f"Error finding robot: {e}")
    
    def joint_command_callback(self, msg):
        """Receive joint commands from ROS2 and apply to Isaac Sim robot"""
        try:
            if self.robot is None:
                self.find_robot()
                if self.robot is None:
                    return
            
            # Map joint names to positions
            joint_positions = {}
            for i, name in enumerate(msg.name):
                if i < len(msg.position):
                    joint_positions[name] = msg.position[i]
            
            # Apply to Isaac Sim robot
            applied_joints = 0
            for joint_name, position in joint_positions.items():
                try:
                    joint_index = self.robot.get_dof_index(joint_name)
                    self.robot.set_joint_position(position, joint_index)
                    applied_joints += 1
                except Exception as e:
                    self.get_logger().debug(f"Joint {joint_name} not found: {e}")
            
            if applied_joints > 0:
                self.get_logger().debug(f"Applied {applied_joints} joint commands")
            
        except Exception as e:
            self.get_logger().error(f"Joint command error: {e}")
    
    def cmd_vel_callback(self, msg):
        """Receive velocity commands for robot base movement"""
        try:
            if self.robot is None:
                return
            
            # Apply base velocity (if robot has mobile base)
            linear_vel = [msg.linear.x, msg.linear.y, msg.linear.z]
            angular_vel = [msg.angular.x, msg.angular.y, msg.angular.z]
            
            # Set robot base velocity
            self.robot.set_linear_velocity(linear_vel)
            self.robot.set_angular_velocity(angular_vel)
            
            self.get_logger().debug(f"Applied velocity: linear={linear_vel}, angular={angular_vel}")
            
        except Exception as e:
            self.get_logger().error(f"Velocity command error: {e}")
    
    def publish_joint_states(self):
        """Publish current joint states from Isaac Sim to ROS2"""
        try:
            if self.robot is None:
                return
            
            # Get current joint states from Isaac Sim
            joint_positions = self.robot.get_joint_positions()
            joint_velocities = self.robot.get_joint_velocities()
            
            if joint_positions is None or len(joint_positions) == 0:
                return
            
            # Create JointState message
            joint_state_msg = JointState()
            joint_state_msg.header.stamp = self.get_clock().now().to_msg()
            
            # Use available joints (may be fewer than expected)
            num_joints = min(len(self.joint_names), len(joint_positions))
            
            joint_state_msg.name = self.joint_names[:num_joints]
            joint_state_msg.position = joint_positions[:num_joints].tolist()
            
            if joint_velocities is not None and len(joint_velocities) >= num_joints:
                joint_state_msg.velocity = joint_velocities[:num_joints].tolist()
            else:
                joint_state_msg.velocity = [0.0] * num_joints
            
            # Publish
            self.joint_state_pub.publish(joint_state_msg)
            
            # Publish robot status
            status_msg = Float32MultiArray()
            status_msg.data = [
                float(num_joints),  # Number of active joints
                time.time(),        # Timestamp
                1.0 if self.robot is not None else 0.0  # Robot connected
            ]
            self.robot_status_pub.publish(status_msg)
            
        except Exception as e:
            self.get_logger().error(f"Joint state publish error: {e}")
    
    def get_robot_info(self):
        """Get information about the loaded robot"""
        if self.robot is None:
            return "No robot loaded"
        
        try:
            num_dofs = self.robot.num_dof
            joint_names = []
            
            for i in range(num_dofs):
                try:
                    name = self.robot.dof_names[i] if hasattr(self.robot, 'dof_names') else f"joint_{i}"
                    joint_names.append(name)
                except:
                    joint_names.append(f"joint_{i}")
            
            return f"Robot loaded: {num_dofs} DOFs, Joints: {joint_names}"
            
        except Exception as e:
            return f"Robot info error: {e}"

def main():
    """Main function - run this in Isaac Sim"""
    if not ISAAC_AVAILABLE:
        print("ERROR: This script must be run inside Isaac Sim!")
        print("1. Open Isaac Sim")
        print("2. Load your robot URDF")
        print("3. Window → Script Editor")
        print("4. Run this script")
        return
    
    # Initialize ROS2
    try:
        rclpy.init()
        print("ROS2 initialized successfully")
    except Exception as e:
        print(f"ROS2 initialization failed: {e}")
        return
    
    # Create bridge
    bridge = IsaacSimROS2Bridge()
    
    print("Isaac Sim ROS2 Bridge started!")
    print("Robot info:", bridge.get_robot_info())
    print("Publishing on: /joint_states, /robot_status")
    print("Subscribing to: /joint_commands, /cmd_vel")
    print("Press Ctrl+C to stop")
    
    try:
        rclpy.spin(bridge)
    except KeyboardInterrupt:
        print("Shutting down Isaac Sim ROS2 Bridge...")
    finally:
        bridge.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()