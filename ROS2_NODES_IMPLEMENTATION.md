# ROS2 Nodes Implementation Guide for Copilot

**Context**: Create ROS2 nodes for pipeline inspection robot based on hardware specification in `ROBOT_HARDWARE_SPECIFICATION.md`.

**Location**: `~/pi_bridge/ros2_ws/src/pi_bridge/pi_bridge/`

---

## TASK 1: Create Hardware Interface Node

Create file: `~/pi_bridge/ros2_ws/src/pi_bridge/pi_bridge/hardware_interface_node.py`

### Purpose
Communicate with Teensy 4.1 via micro-ROS topics.

### Requirements

**Subscribe to (from API/Control)**:
- `/cmd_vel` (geometry_msgs/Twist) - Movement commands
- `/joint_command` (std_msgs/String) - Joint control (format: "J1A:45")
- `/camera_command` (std_msgs/String) - Camera open/close
- `/lights_command` (std_msgs/Bool) - Lights on/off
- `/mode_command` (std_msgs/String) - Manual/Autonomous mode

**Publish to (to Teensy)**:
- `/motor_control` (std_msgs/String) - Motor PWM+DIR commands
- `/servo_control` (std_msgs/String) - Servo angle commands
- `/relay_control` (std_msgs/Bool) - Relay on/off

**Subscribe from (from Teensy)**:
- `/imu/data` (sensor_msgs/Imu) - IMU data
- `/pressure` (std_msgs/Float32) - Pressure sensor
- `/battery_voltage` (std_msgs/Float32) - Battery voltage
- `/battery_current` (std_msgs/Float32) - Battery current

### Implementation

```python
#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import Imu
from std_msgs.msg import String, Float32, Bool
import json

class HardwareInterfaceNode(Node):
    def __init__(self):
        super().__init__('hardware_interface_node')
        
        # Publishers to Teensy
        self.motor_pub = self.create_publisher(String, '/motor_control', 10)
        self.servo_pub = self.create_publisher(String, '/servo_control', 10)
        self.relay_pub = self.create_publisher(Bool, '/relay_control', 10)
        
        # Subscribers from API/Control
        self.cmd_vel_sub = self.create_subscription(
            Twist, '/cmd_vel', self.cmd_vel_callback, 10)
        self.joint_sub = self.create_subscription(
            String, '/joint_command', self.joint_callback, 10)
        self.camera_sub = self.create_subscription(
            String, '/camera_command', self.camera_callback, 10)
        self.lights_sub = self.create_subscription(
            Bool, '/lights_command', self.lights_callback, 10)
        self.mode_sub = self.create_subscription(
            String, '/mode_command', self.mode_callback, 10)
        
        # Subscribers from Teensy
        self.imu_sub = self.create_subscription(
            Imu, '/imu/data', self.imu_callback, 10)
        self.pressure_sub = self.create_subscription(
            Float32, '/pressure', self.pressure_callback, 10)
        self.voltage_sub = self.create_subscription(
            Float32, '/battery_voltage', self.voltage_callback, 10)
        self.current_sub = self.create_subscription(
            Float32, '/battery_current', self.current_callback, 10)
        
        # State
        self.sensor_data = {
            'imu': {'roll': 0, 'pitch': 0, 'yaw': 0},
            'pressure': 0,
            'battery_voltage': 0,
            'battery_current': 0
        }
        self.mode = 'manual'
        
        self.get_logger().info('Hardware Interface Node started')
    
    def cmd_vel_callback(self, msg):
        """Convert Twist to motor commands"""
        linear = msg.linear.x  # Forward/backward
        angular = msg.angular.z  # Rotation
        
        # Convert to motor PWM (0-255)
        linear_pwm = int(abs(linear) * 255)
        angular_pwm = int(abs(angular) * 255)
        
        # Create motor command
        # Format: "CH1:PWM:DIR,CH2:PWM:DIR"
        ch1_dir = 1 if linear >= 0 else 0
        ch2_dir = 1 if angular >= 0 else 0
        
        command = f"{linear_pwm}:{ch1_dir},{angular_pwm}:{ch2_dir}"
        
        msg_out = String()
        msg_out.data = command
        self.motor_pub.publish(msg_out)
        self.get_logger().info(f'Motor: {command}')
    
    def joint_callback(self, msg):
        """Handle joint commands"""
        # Format: "J1A:45" or "J2B:-30"
        try:
            joint, angle_str = msg.data.split(':')
            angle = int(angle_str)
            
            # Each joint has 2 servos (opposite directions)
            # Send both servo commands
            servo_cmd = f"{joint}_S1:{angle},{joint}_S2:{-angle}"
            
            msg_out = String()
            msg_out.data = servo_cmd
            self.servo_pub.publish(msg_out)
            self.get_logger().info(f'Joint: {servo_cmd}')
        except Exception as e:
            self.get_logger().error(f'Joint command error: {e}')
    
    def camera_callback(self, msg):
        """Handle camera open/close sequences"""
        command = msg.data  # "OPEN" or "CLOSE"
        
        if command == "CLOSE":
            sequence = [
                "S2:90", "S1:90", "S3:120",
                "S2:150", "S3:50", "S2:170"
            ]
        elif command == "OPEN":
            sequence = [
                "S3:90", "S2:130", "S3:120", "S2:85",
                "S3:150", "S1:180", "S2:115"
            ]
        else:
            return
        
        # Send sequence (Teensy will handle timing)
        seq_str = ",".join(sequence)
        msg_out = String()
        msg_out.data = f"CAM_SEQ:{seq_str}"
        self.servo_pub.publish(msg_out)
        self.get_logger().info(f'Camera: {command}')
    
    def lights_callback(self, msg):
        """Handle lights on/off"""
        self.relay_pub.publish(msg)
        self.get_logger().info(f'Lights: {"ON" if msg.data else "OFF"}')
    
    def mode_callback(self, msg):
        """Handle mode switching"""
        self.mode = msg.data.lower()
        self.get_logger().info(f'Mode: {self.mode}')
    
    def imu_callback(self, msg):
        """Store IMU data"""
        # Convert quaternion to euler (simplified)
        # TODO: Proper quaternion to euler conversion
        self.sensor_data['imu'] = {
            'roll': 0,  # Calculate from quaternion
            'pitch': 0,
            'yaw': 0
        }
    
    def pressure_callback(self, msg):
        self.sensor_data['pressure'] = msg.data
    
    def voltage_callback(self, msg):
        self.sensor_data['battery_voltage'] = msg.data
    
    def current_callback(self, msg):
        self.sensor_data['battery_current'] = msg.data
    
    def get_sensor_data(self):
        return self.sensor_data

def main(args=None):
    rclpy.init(args=args)
    node = HardwareInterfaceNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

---

## TASK 2: Create Telemetry Aggregation Node

Create file: `~/pi_bridge/ros2_ws/src/pi_bridge/pi_bridge/telemetry_node.py`

### Purpose
Aggregate all sensor data and publish combined telemetry.

### Implementation

```python
#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import json
import time

class TelemetryNode(Node):
    def __init__(self):
        super().__init__('telemetry_node')
        
        # Publisher for combined telemetry
        self.telemetry_pub = self.create_publisher(
            String, '/telemetry_combined', 10)
        
        # Timer to publish telemetry
        self.timer = self.create_timer(0.1, self.publish_telemetry)  # 10 Hz
        
        # Telemetry data storage
        self.telemetry = {
            'timestamp': 0,
            'imu': {'roll': 0, 'pitch': 0, 'yaw': 0},
            'pressure': 0,
            'battery_voltage': 0,
            'battery_current': 0,
            'mode': 'manual'
        }
        
        self.get_logger().info('Telemetry Node started')
    
    def publish_telemetry(self):
        """Publish combined telemetry data"""
        self.telemetry['timestamp'] = time.time()
        
        msg = String()
        msg.data = json.dumps(self.telemetry)
        self.telemetry_pub.publish(msg)
    
    def update_telemetry(self, key, value):
        """Update telemetry data"""
        self.telemetry[key] = value

def main(args=None):
    rclpy.init(args=args)
    node = TelemetryNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

---

## TASK 3: Update API Server to Connect with ROS2

Update file: `~/pi_bridge/api_server.py`

### Add ROS2 Integration

Add at top of file:
```python
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import String, Bool
import threading
```

Add ROS2 node class:
```python
class APIBridgeNode(Node):
    def __init__(self):
        super().__init__('api_bridge_node')
        
        # Publishers
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.joint_pub = self.create_publisher(String, '/joint_command', 10)
        self.camera_pub = self.create_publisher(String, '/camera_command', 10)
        self.lights_pub = self.create_publisher(Bool, '/lights_command', 10)
        self.mode_pub = self.create_publisher(String, '/mode_command', 10)
        
        # Subscriber for telemetry
        self.telemetry_sub = self.create_subscription(
            String, '/telemetry_combined', self.telemetry_callback, 10)
        
        self.latest_telemetry = {}
    
    def telemetry_callback(self, msg):
        import json
        self.latest_telemetry = json.loads(msg.data)
    
    def publish_cmd_vel(self, linear, angular):
        msg = Twist()
        msg.linear.x = linear
        msg.angular.z = angular
        self.cmd_vel_pub.publish(msg)
    
    def publish_joint(self, joint, angle):
        msg = String()
        msg.data = f"{joint}:{angle}"
        self.joint_pub.publish(msg)
    
    def publish_camera(self, command):
        msg = String()
        msg.data = command
        self.camera_pub.publish(msg)
    
    def publish_lights(self, state):
        msg = Bool()
        msg.data = state
        self.lights_pub.publish(msg)
    
    def publish_mode(self, mode):
        msg = String()
        msg.data = mode
        self.mode_pub.publish(msg)

# Global ROS2 node
ros_node = None

def ros_spin():
    """Spin ROS2 in separate thread"""
    rclpy.spin(ros_node)
```

Update startup event:
```python
@app.on_event("startup")
async def startup_event():
    global ros_node
    logger.info("Starting Pipeline Robot Bridge API")
    
    # Initialize ROS2
    rclpy.init()
    ros_node = APIBridgeNode()
    
    # Start ROS2 spin in separate thread
    ros_thread = threading.Thread(target=ros_spin, daemon=True)
    ros_thread.start()
    
    robot_state.connected = True
```

Update move endpoint:
```python
@app.post("/move")
async def move_robot(command: MoveCommand):
    logger.info(f"Move: linear={command.linear}, angular={command.angular}")
    
    # Publish to ROS2
    if ros_node:
        ros_node.publish_cmd_vel(command.linear, command.angular)
    
    return {"status": "ok", "linear": command.linear, "angular": command.angular}
```

Update joint control:
```python
@app.post("/joint_control")
async def control_joint(command: JointCommand):
    logger.info(f"Joint: {command.joint} = {command.angle}°")
    
    if command.joint not in ["J1A", "J2A", "J1B", "J2B"]:
        raise HTTPException(400, "Invalid joint")
    if not -55 <= command.angle <= 55:
        raise HTTPException(400, "Angle out of range")
    
    # Publish to ROS2
    if ros_node:
        ros_node.publish_joint(command.joint, command.angle)
    
    return {"status": "ok", "joint": command.joint, "angle": command.angle}
```

Add new endpoints for camera and lights:
```python
class CameraCommand(BaseModel):
    command: str  # "OPEN" or "CLOSE"

class LightsCommand(BaseModel):
    state: bool  # True = ON, False = OFF

class ModeCommand(BaseModel):
    mode: str  # "manual" or "autonomous"

@app.post("/camera_control")
async def control_camera(command: CameraCommand):
    logger.info(f"Camera: {command.command}")
    
    if command.command not in ["OPEN", "CLOSE"]:
        raise HTTPException(400, "Invalid command")
    
    if ros_node:
        ros_node.publish_camera(command.command)
    
    return {"status": "ok", "command": command.command}

@app.post("/lights_control")
async def control_lights(command: LightsCommand):
    logger.info(f"Lights: {command.state}")
    
    if ros_node:
        ros_node.publish_lights(command.state)
    
    return {"status": "ok", "state": command.state}

@app.post("/mode_control")
async def control_mode(command: ModeCommand):
    logger.info(f"Mode: {command.mode}")
    
    if command.mode not in ["manual", "autonomous"]:
        raise HTTPException(400, "Invalid mode")
    
    if ros_node:
        ros_node.publish_mode(command.mode)
    
    return {"status": "ok", "mode": command.mode}
```

---

## TASK 4: Build and Test

### Build ROS2 workspace
```bash
cd ~/pi_bridge/ros2_ws
colcon build --symlink-install
source install/setup.bash
```

### Test nodes individually

**Terminal 1: Hardware Interface**
```bash
ros2 run pi_bridge hardware_interface_node
```

**Terminal 2: Telemetry**
```bash
ros2 run pi_bridge telemetry_node
```

**Terminal 3: Check topics**
```bash
ros2 topic list
ros2 topic echo /cmd_vel
```

**Terminal 4: Test publishing**
```bash
ros2 topic pub /cmd_vel geometry_msgs/Twist "{linear: {x: 0.5}, angular: {z: 0.0}}"
```

### Test with API server
```bash
# Start API server
cd ~/pi_bridge
python3 api_server.py

# Test from laptop
curl -X POST http://192.168.29.171:8000/move -H "Content-Type: application/json" -d "{\"linear\":0.5,\"angular\":0.0}"
```

---

## TASK 5: Update setup.py

Edit: `~/pi_bridge/ros2_ws/src/pi_bridge/setup.py`

Update entry_points:
```python
entry_points={
    'console_scripts': [
        'hardware_interface_node = pi_bridge.hardware_interface_node:main',
        'telemetry_node = pi_bridge.telemetry_node:main',
    ],
},
```

---

## Expected Behavior

After implementation:

1. **Laptop sends command** → API server receives
2. **API server** → Publishes to ROS2 topic
3. **Hardware Interface Node** → Receives from ROS2
4. **Hardware Interface Node** → Publishes to Teensy topics
5. **Teensy** → Executes motor/servo commands
6. **Teensy** → Publishes sensor data
7. **Hardware Interface Node** → Receives sensor data
8. **Telemetry Node** → Aggregates data
9. **API server** → Streams to laptop via WebSocket

---

## Testing Checklist

- [ ] ROS2 nodes build without errors
- [ ] Hardware interface node starts
- [ ] Telemetry node starts
- [ ] Topics are created (`ros2 topic list`)
- [ ] Can publish to /cmd_vel manually
- [ ] API server starts with ROS2 integration
- [ ] Laptop can send move commands
- [ ] Commands appear in ROS2 topics
- [ ] Ready for Teensy integration

---

## Next Steps

After ROS2 nodes are working:
1. Flash Teensy with micro-ROS firmware
2. Test Teensy-to-Pi communication
3. Implement motor control on Teensy
4. Implement sensor reading on Teensy
5. Full system integration test

---

**Execute these tasks in order. Each builds on the previous one.**
