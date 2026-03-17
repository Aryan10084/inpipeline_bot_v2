# ROS2 Command Reference for Pipeline Robot

This document describes all ROS2 commands that the GUI interface will send to control the pipeline inspection robot.

## ROS2 Topics and Message Types

### 1. Movement Control

#### `/cmd_vel` (geometry_msgs/Twist)
**Purpose**: Main robot movement control
**Message Structure**:
```
linear:
  x: forward/backward velocity (m/s)
  y: 0.0 (not used)
  z: 0.0 (not used)
angular:
  x: 0.0 (not used)
  y: 0.0 (not used)
  z: rotation velocity (rad/s)
```

**GUI Button Commands**:
- **Forward Button**: `linear.x = 0.5, angular.z = 0.0`
- **Backward Button**: `linear.x = -0.5, angular.z = 0.0`
- **Left Button**: `linear.x = 0.0, angular.z = 0.5`
- **Right Button**: `linear.x = 0.0, angular.z = -0.5`
- **Stop Button**: `linear.x = 0.0, angular.z = 0.0`

#### `/motor_pwm` (std_msgs/Int32)
**Purpose**: Direct PWM control for motors
**Message Structure**:
```
data: PWM value (0-255)
```

**GUI PWM Commands**:
- **Forward PWM**: Configurable (default: 150)
- **Backward PWM**: Configurable (default: 150)
- **Left Turn PWM**: Configurable (default: 120)
- **Right Turn PWM**: Configurable (default: 120)
- **Stop PWM**: 0

### 2. Joint Control

#### `/joint_commands` (sensor_msgs/JointState)
**Purpose**: Control robot arm joints
**Message Structure**:
```
header:
  stamp: current timestamp
name: [list of joint names]
position: [list of joint positions in radians]
```

**GUI Joint Commands**:
- **Joint Names**: ["pitch1_1", "pitch2_1", "roll1", "pitch1_2", "pitch2_2", "roll2", "roll3"]
- **Position Range**: -π to π radians
- **GUI Sliders**: Convert degrees to radians before sending

### 3. Camera Control

#### `/camera/pan` (std_msgs/Float32)
**Purpose**: Control camera pan servo
**Message Structure**:
```
data: pan angle in degrees (-180 to 180)
```

#### `/camera/tilt` (std_msgs/Float32)
**Purpose**: Control camera tilt servo
**Message Structure**:
```
data: tilt angle in degrees (-90 to 90)
```

**GUI Camera Commands**:
- **Pan Slider**: Sends angle from -180° to 180°
- **Tilt Slider**: Sends angle from -90° to 90°

### 4. Lighting Control

#### `/lights/brightness` (std_msgs/Int32)
**Purpose**: Control LED light brightness
**Message Structure**:
```
data: brightness percentage (0-100)
```

**GUI Light Commands**:
- **Lights OFF**: `data = 0`
- **Lights ON**: `data = 100`
- **Brightness Slider**: `data = slider_value (0-100)`

### 5. Robot Mode Control

#### `/robot/mode` (std_msgs/String)
**Purpose**: Set robot operating mode
**Message Structure**:
```
data: mode string
```

**GUI Mode Commands**:
- **Manual Mode**: `data = "manual"`
- **Autonomous Mode**: `data = "auto"`
- **Calibration Mode**: `data = "calibration"`
- **Inspection Mode**: `data = "inspection"`

## ROS2 Feedback Topics (Subscribed)

### 1. Joint State Feedback

#### `/joint_states` (sensor_msgs/JointState)
**Purpose**: Receive current joint positions from robot
**Updates**: Joint position sliders in GUI

### 2. Robot Status

#### `/robot/status` (std_msgs/String)
**Purpose**: Receive robot status messages
**Updates**: Status display in GUI

## GUI Control Mapping

### Dashboard Tab Controls

| GUI Element | ROS2 Topic | Message Type | Value |
|-------------|------------|--------------|-------|
| Forward Button | `/cmd_vel` | Twist | linear.x = 0.5 |
| Backward Button | `/cmd_vel` | Twist | linear.x = -0.5 |
| Left Button | `/cmd_vel` | Twist | angular.z = 0.5 |
| Right Button | `/cmd_vel` | Twist | angular.z = -0.5 |
| Stop Button | `/cmd_vel` | Twist | All zeros |
| PWM Settings | `/motor_pwm` | Int32 | 0-255 |
| Mode Buttons | `/robot/mode` | String | "manual"/"auto" |

### Joint Control Tab

| GUI Element | ROS2 Topic | Message Type | Value |
|-------------|------------|--------------|-------|
| Joint Sliders | `/joint_commands` | JointState | Degrees → Radians |
| All joints | `/joint_commands` | JointState | Array of 7 joints |

### Camera Controls

| GUI Element | ROS2 Topic | Message Type | Value |
|-------------|------------|--------------|-------|
| Pan Slider | `/camera/pan` | Float32 | -180 to 180° |
| Tilt Slider | `/camera/tilt` | Float32 | -90 to 90° |

### Lighting Controls

| GUI Element | ROS2 Topic | Message Type | Value |
|-------------|------------|--------------|-------|
| Lights Toggle | `/lights/brightness` | Int32 | 0 or 100 |
| Brightness Slider | `/lights/brightness` | Int32 | 0-100 |

## PWM Configuration Dialog

The PWM dialog allows setting custom PWM values for each movement direction:

- **Forward PWM**: 0-255 (default: 150)
- **Backward PWM**: 0-255 (default: 150)
- **Left PWM**: 0-255 (default: 120)
- **Right PWM**: 0-255 (default: 120)
- **Speed Presets**: Slow (80), Normal (150), Fast (200)
- **Safety Limit**: Maximum PWM value (default: 255)

## ROS2 Node Requirements

Your ROS2 robot node should subscribe to these topics and implement the corresponding hardware control:

```bash
# Required ROS2 packages
sudo apt install ros-humble-geometry-msgs
sudo apt install ros-humble-std-msgs
sudo apt install ros-humble-sensor-msgs
```

## Example ROS2 Robot Node Structure

```python
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import Int32, Float32, String
from sensor_msgs.msg import JointState

class PipelineRobotNode(Node):
    def __init__(self):
        super().__init__('pipeline_robot')
        
        # Subscribers
        self.cmd_vel_sub = self.create_subscription(Twist, '/cmd_vel', self.cmd_vel_callback, 10)
        self.pwm_sub = self.create_subscription(Int32, '/motor_pwm', self.pwm_callback, 10)
        self.joint_sub = self.create_subscription(JointState, '/joint_commands', self.joint_callback, 10)
        # ... other subscribers
        
        # Publishers
        self.joint_state_pub = self.create_publisher(JointState, '/joint_states', 10)
        self.status_pub = self.create_publisher(String, '/robot/status', 10)
```

This ensures full compatibility between the GUI and your ROS2 robot implementation.