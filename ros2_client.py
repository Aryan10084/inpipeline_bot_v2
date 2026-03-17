"""
ROS2 Client for Pipeline Robot Control
Publishes commands to ROS2 topics for robot control
"""

import threading
import time
from typing import Dict, Optional

# Try to import ROS2 - graceful fallback if not available
try:
    import rclpy
    from rclpy.node import Node
    from geometry_msgs.msg import Twist
    from std_msgs.msg import Float32, Int32, String
    from sensor_msgs.msg import JointState
    ROS2_AVAILABLE = True
except ImportError:
    ROS2_AVAILABLE = False
    print("ROS2 not available - running in mock mode")


class PipelineRobotROS2Client:
    """ROS2 client for pipeline robot control"""
    
    def __init__(self):
        if ROS2_AVAILABLE:
            # Initialize as ROS2 node
            import rclpy
            from rclpy.node import Node
            
            class ROS2Node(Node):
                def __init__(self):
                    super().__init__('pipeline_robot_gui_client')
            
            self.node = ROS2Node()
            self._setup_ros2_publishers()
        else:
            # Mock mode
            self.node = None
            print("ROS2 Client running in mock mode")
        
        # Current state
        self.current_joint_states = {}
        self.robot_status = "unknown"
        self.callbacks = []
    
    def _setup_ros2_publishers(self):
        """Setup ROS2 publishers and subscribers"""
        if not ROS2_AVAILABLE or not self.node:
            return
        
        # Publishers for different control types
        self.cmd_vel_publisher = self.node.create_publisher(Twist, '/cmd_vel', 10)
        self.joint_cmd_publisher = self.node.create_publisher(JointState, '/joint_commands', 10)
        self.pwm_publisher = self.node.create_publisher(Int32, '/motor_pwm', 10)
        self.camera_pan_publisher = self.node.create_publisher(Float32, '/camera/pan', 10)
        self.camera_tilt_publisher = self.node.create_publisher(Float32, '/camera/tilt', 10)
        self.lights_publisher = self.node.create_publisher(Int32, '/lights/brightness', 10)
        self.mode_publisher = self.node.create_publisher(String, '/robot/mode', 10)
        self.servo_publisher = self.node.create_publisher(JointState, '/servo_commands', 10)
        
        # Subscribers for feedback
        self.joint_state_subscriber = self.node.create_subscription(
            JointState, '/joint_states', self.joint_state_callback, 10)
        self.status_subscriber = self.node.create_subscription(
            String, '/robot/status', self.status_callback, 10)
        
        self.node.get_logger().info('Pipeline Robot ROS2 Client initialized')
    
    def add_callback(self, callback):
        """Add callback for status updates"""
        self.callbacks.append(callback)
    
    def joint_state_callback(self, msg):
        """Handle joint state updates from robot"""
        self.current_joint_states = {}
        for i, name in enumerate(msg.name):
            if i < len(msg.position):
                self.current_joint_states[name] = msg.position[i]
        
        # Notify callbacks
        for callback in self.callbacks:
            try:
                callback('joint_states', self.current_joint_states)
            except Exception as e:
                self.get_logger().error(f'Callback error: {e}')
    
    def status_callback(self, msg):
        """Handle robot status updates"""
        self.robot_status = msg.data
        
        # Notify callbacks
        for callback in self.callbacks:
            try:
                callback('status', self.robot_status)
            except Exception as e:
                self.get_logger().error(f'Callback error: {e}')
    
    def send_velocity_command(self, linear_x: float, angular_z: float):
        """Send velocity command for forward/backward/left/right movement
        
        Args:
            linear_x: Forward/backward velocity (m/s) - positive = forward
            angular_z: Rotation velocity (rad/s) - positive = left turn
        """
        if ROS2_AVAILABLE and self.node:
            msg = Twist()
            msg.linear.x = linear_x
            msg.linear.y = 0.0
            msg.linear.z = 0.0
            msg.angular.x = 0.0
            msg.angular.y = 0.0
            msg.angular.z = angular_z
            
            self.cmd_vel_publisher.publish(msg)
            self.node.get_logger().info(f'Published cmd_vel: linear_x={linear_x}, angular_z={angular_z}')
        else:
            print(f'MOCK ROS2: cmd_vel - linear_x={linear_x}, angular_z={angular_z}')
    
    def send_pwm_command(self, pwm_value: int):
        """Send PWM command for motor control
        
        Args:
            pwm_value: PWM value (0-255) for motor speed
        """
        pwm_clamped = max(0, min(255, pwm_value))  # Clamp to 0-255
        
        if ROS2_AVAILABLE and self.node:
            msg = Int32()
            msg.data = pwm_clamped
            self.pwm_publisher.publish(msg)
            self.node.get_logger().info(f'Published motor PWM: {msg.data}')
        else:
            print(f'MOCK ROS2: motor_pwm - {pwm_clamped}')
    
    def send_joint_command(self, joint_positions: Dict[str, float]):
        """Send joint position commands
        
        Args:
            joint_positions: Dictionary of joint names to positions (radians)
        """
        if ROS2_AVAILABLE and self.node:
            msg = JointState()
            msg.header.stamp = self.node.get_clock().now().to_msg()
            msg.name = list(joint_positions.keys())
            msg.position = list(joint_positions.values())
            
            self.joint_cmd_publisher.publish(msg)
            self.node.get_logger().info(f'Published joint commands: {len(joint_positions)} joints')
        else:
            print(f'MOCK ROS2: joint_commands - {len(joint_positions)} joints: {joint_positions}')
    
    def send_camera_pan(self, angle: float):
        """Send camera pan command
        
        Args:
            angle: Pan angle in degrees (-180 to 180)
        """
        angle_clamped = max(-180.0, min(180.0, angle))
        
        if ROS2_AVAILABLE and self.node:
            msg = Float32()
            msg.data = angle_clamped
            self.camera_pan_publisher.publish(msg)
            self.node.get_logger().info(f'Published camera pan: {msg.data}°')
        else:
            print(f'MOCK ROS2: camera_pan - {angle_clamped}°')
    
    def send_camera_tilt(self, angle: float):
        """Send camera tilt command
        
        Args:
            angle: Tilt angle in degrees (-90 to 90)
        """
        angle_clamped = max(-90.0, min(90.0, angle))
        
        if ROS2_AVAILABLE and self.node:
            msg = Float32()
            msg.data = angle_clamped
            self.camera_tilt_publisher.publish(msg)
            self.node.get_logger().info(f'Published camera tilt: {msg.data}°')
        else:
            print(f'MOCK ROS2: camera_tilt - {angle_clamped}°')
    
    def send_lights_command(self, brightness: int):
        """Send lights brightness command
        
        Args:
            brightness: Light brightness (0-100)
        """
        brightness_clamped = max(0, min(100, brightness))
        
        if ROS2_AVAILABLE and self.node:
            msg = Int32()
            msg.data = brightness_clamped
            self.lights_publisher.publish(msg)
            self.node.get_logger().info(f'Published lights brightness: {msg.data}%')
        else:
            print(f'MOCK ROS2: lights_brightness - {brightness_clamped}%')
    
    def send_mode_command(self, mode: str):
        """Send robot mode command
        
        Args:
            mode: Robot mode ('manual', 'auto', 'calibration', 'inspection')
        """
        if ROS2_AVAILABLE and self.node:
            msg = String()
            msg.data = mode
            self.mode_publisher.publish(msg)
            self.node.get_logger().info(f'Published robot mode: {mode}')
        else:
            print(f'MOCK ROS2: robot_mode - {mode}')
    
    def send_servo_command(self, servo_name: str, angle: int):
        """Send servo control command
        
        Args:
            servo_name: Servo identifier (servo_1, servo_2, servo_3)
            angle: Servo angle in degrees (0-180)
        """
        angle_clamped = max(0, min(180, angle))
        
        if ROS2_AVAILABLE and self.node:
            msg = JointState()
            msg.header.stamp = self.node.get_clock().now().to_msg()
            msg.name = [servo_name]
            msg.position = [float(angle_clamped)]
            
            self.servo_publisher.publish(msg)
            self.node.get_logger().info(f'Published servo command: {servo_name} = {angle_clamped}°')
        else:
            print(f'MOCK ROS2: servo_command - {servo_name} = {angle_clamped}°')
    
    def stop_robot(self):
        """Send stop command (zero velocity)"""
        self.send_velocity_command(0.0, 0.0)


class ROS2ClientManager:
    """Manager for ROS2 client with threading"""
    
    def __init__(self):
        self.client = None
        self.ros_thread = None
        self.running = False
    
    def start(self):
        """Start ROS2 client in separate thread"""
        if self.running:
            return True
        
        try:
            if ROS2_AVAILABLE:
                rclpy.init()
                self.client = PipelineRobotROS2Client()
                self.running = True
                
                # Start ROS2 spinning in separate thread
                self.ros_thread = threading.Thread(target=self._spin_ros)
                self.ros_thread.daemon = True
                self.ros_thread.start()
                
                print("ROS2 client started successfully")
            else:
                # Mock mode
                self.client = PipelineRobotROS2Client()
                self.running = True
                print("ROS2 client started in MOCK mode (ROS2 not installed)")
            
            return True
            
        except Exception as e:
            print(f"Failed to start ROS2 client: {e}")
            return False
    
    def stop(self):
        """Stop ROS2 client"""
        self.running = False
        
        if ROS2_AVAILABLE:
            if self.client and hasattr(self.client, 'node'):
                self.client.node.destroy_node()
            
            if rclpy.ok():
                rclpy.shutdown()
        
        if self.ros_thread and self.ros_thread.is_alive():
            self.ros_thread.join(timeout=2.0)
        
        print("ROS2 client stopped")
    
    def _spin_ros(self):
        """ROS2 spinning loop"""
        if not ROS2_AVAILABLE:
            return
        
        while self.running and rclpy.ok():
            try:
                rclpy.spin_once(self.client.node, timeout_sec=0.1)
            except Exception as e:
                print(f"ROS2 spin error: {e}")
                break
    
    def get_client(self) -> Optional[PipelineRobotROS2Client]:
        """Get the ROS2 client instance"""
        return self.client if self.running else None


# Global ROS2 manager instance
_ros2_manager = None

def get_ros2_manager() -> ROS2ClientManager:
    """Get singleton ROS2 manager"""
    global _ros2_manager
    if _ros2_manager is None:
        _ros2_manager = ROS2ClientManager()
    return _ros2_manager