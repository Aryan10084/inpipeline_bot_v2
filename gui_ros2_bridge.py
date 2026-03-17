"""
GUI ROS2 Bridge
Connects your GUI to ROS2 for Isaac Sim integration
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from geometry_msgs.msg import Twist
from std_msgs.msg import Float32MultiArray
import threading
import time
import math

class GUIRos2Bridge(Node):
    def __init__(self):
        super().__init__('gui_ros2_bridge')
        
        # Publishers
        self.joint_cmd_pub = self.create_publisher(
            JointState, '/joint_commands', 10)
        
        self.cmd_vel_pub = self.create_publisher(
            Twist, '/cmd_vel', 10)
        
        # Subscribers
        self.joint_state_sub = self.create_subscription(
            JointState, '/joint_states', self.joint_state_callback, 10)
        
        self.robot_status_sub = self.create_subscription(
            Float32MultiArray, '/robot_status', self.robot_status_callback, 10)
        
        # GUI callbacks
        self.gui_callbacks = []
        
        # Robot status
        self.robot_connected = False
        self.last_update = 0
        
        self.get_logger().info("GUI ROS2 Bridge started!")
        self.get_logger().info("Publishing to: /joint_commands, /cmd_vel")
        self.get_logger().info("Subscribing to: /joint_states, /robot_status")
    
    def send_joint_commands(self, joint_positions):
        """Send joint commands from GUI to Isaac Sim via ROS2"""
        try:
            msg = JointState()
            msg.header.stamp = self.get_clock().now().to_msg()
            
            msg.name = list(joint_positions.keys())
            msg.position = list(joint_positions.values())
            
            self.joint_cmd_pub.publish(msg)
            self.get_logger().debug(f"Sent joint commands: {len(joint_positions)} joints")
            
        except Exception as e:
            self.get_logger().error(f"Error sending joint commands: {e}")
    
    def send_single_joint_command(self, joint_name, position_radians):
        """Send single joint command"""
        joint_positions = {joint_name: position_radians}
        self.send_joint_commands(joint_positions)
    
    def send_velocity_command(self, linear_x=0.0, linear_y=0.0, angular_z=0.0):
        """Send velocity commands from GUI to Isaac Sim"""
        try:
            msg = Twist()
            msg.linear.x = linear_x
            msg.linear.y = linear_y
            msg.angular.z = angular_z
            
            self.cmd_vel_pub.publish(msg)
            self.get_logger().debug(f"Sent velocity: linear=({linear_x}, {linear_y}), angular={angular_z}")
            
        except Exception as e:
            self.get_logger().error(f"Error sending velocity: {e}")
    
    def joint_state_callback(self, msg):
        """Receive joint states from Isaac Sim and update GUI"""
        try:
            joint_positions = {}
            for i, name in enumerate(msg.name):
                if i < len(msg.position):
                    joint_positions[name] = msg.position[i]
            
            self.last_update = time.time()
            
            # Update GUI (call registered callbacks)
            for callback in self.gui_callbacks:
                try:
                    callback(joint_positions)
                except Exception as e:
                    self.get_logger().error(f"GUI callback error: {e}")
                    
        except Exception as e:
            self.get_logger().error(f"Joint state callback error: {e}")
    
    def robot_status_callback(self, msg):
        """Receive robot status from Isaac Sim"""
        try:
            if len(msg.data) >= 3:
                num_joints = int(msg.data[0])
                timestamp = msg.data[1]
                connected = bool(msg.data[2])
                
                self.robot_connected = connected
                
                self.get_logger().debug(f"Robot status: {num_joints} joints, connected={connected}")
                
        except Exception as e:
            self.get_logger().error(f"Robot status callback error: {e}")
    
    def add_gui_callback(self, callback):
        """Register GUI update callback"""
        self.gui_callbacks.append(callback)
        self.get_logger().info("Added GUI callback")
    
    def is_connected(self):
        """Check if Isaac Sim robot is connected"""
        # Consider connected if we received data in last 5 seconds
        return self.robot_connected and (time.time() - self.last_update) < 5.0
    
    def get_connection_status(self):
        """Get detailed connection status"""
        if self.is_connected():
            return "Connected to Isaac Sim via ROS2"
        elif self.last_update > 0:
            return f"Lost connection (last update: {time.time() - self.last_update:.1f}s ago)"
        else:
            return "No Isaac Sim connection"

# Global ROS2 bridge instance
_ros2_bridge = None
_ros2_thread = None

def get_ros2_bridge():
    """Get singleton ROS2 bridge instance"""
    global _ros2_bridge, _ros2_thread
    
    if _ros2_bridge is None:
        try:
            # Initialize ROS2
            rclpy.init()
            
            # Create bridge
            _ros2_bridge = GUIRos2Bridge()
            
            # Start ROS2 spinning in separate thread
            def spin_ros2():
                try:
                    rclpy.spin(_ros2_bridge)
                except Exception as e:
                    print(f"ROS2 spin error: {e}")
            
            _ros2_thread = threading.Thread(target=spin_ros2, daemon=True)
            _ros2_thread.start()
            
            print("ROS2 bridge initialized successfully")
            
        except Exception as e:
            print(f"Failed to initialize ROS2 bridge: {e}")
            _ros2_bridge = None
    
    return _ros2_bridge

def shutdown_ros2_bridge():
    """Shutdown ROS2 bridge"""
    global _ros2_bridge
    
    if _ros2_bridge is not None:
        try:
            _ros2_bridge.destroy_node()
            rclpy.shutdown()
            _ros2_bridge = None
            print("ROS2 bridge shutdown")
        except Exception as e:
            print(f"Error shutting down ROS2 bridge: {e}")

# Test functions
def test_ros2_connection():
    """Test ROS2 connection"""
    try:
        bridge = get_ros2_bridge()
        if bridge is None:
            return False
        
        # Test joint command
        test_joints = {"pitch1_1": 0.5, "pitch2_1": -0.3}
        bridge.send_joint_commands(test_joints)
        
        print("ROS2 test command sent successfully")
        return True
        
    except Exception as e:
        print(f"ROS2 test failed: {e}")
        return False

if __name__ == "__main__":
    """Test the ROS2 bridge"""
    print("Testing GUI ROS2 Bridge...")
    
    # Test connection
    if test_ros2_connection():
        print("✅ ROS2 bridge working!")
        
        # Keep alive for testing
        try:
            bridge = get_ros2_bridge()
            print(f"Status: {bridge.get_connection_status()}")
            print("Press Ctrl+C to exit...")
            
            while True:
                time.sleep(1)
                if bridge.is_connected():
                    print("✅ Isaac Sim connected")
                else:
                    print("⚠️ Isaac Sim not connected")
                    
        except KeyboardInterrupt:
            print("Shutting down...")
            shutdown_ros2_bridge()
    else:
        print("❌ ROS2 bridge failed!")
        print("Make sure ROS2 is installed and Isaac Sim bridge is running")