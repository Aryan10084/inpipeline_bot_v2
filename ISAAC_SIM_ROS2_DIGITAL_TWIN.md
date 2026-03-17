# Isaac Sim + ROS2 Digital Twin Setup

Complete guide to create a digital twin of your Sony robot with Isaac Sim, ROS2, and GUI integration.

**Architecture**: GUI ↔ ROS2 ↔ Isaac Sim ↔ Real Robot

---

## Step 1: Setup Isaac Sim Python Environment

### Install Required Packages in Isaac Sim:
```powershell
# In PowerShell, go to Isaac Sim folder
cd C:\isaac-sim

# Install packages (use .\ prefix in PowerShell)
.\python.bat -m pip install rclpy
.\python.bat -m pip install sensor-msgs
.\python.bat -m pip install geometry-msgs
.\python.bat -m pip install std-msgs
.\python.bat -m pip install tf2-ros
.\python.bat -m pip install PySide6
.\python.bat -m pip install websocket-client
```

---

## Step 2: Load Your Robot URDF in Isaac Sim

### Manual Method (Easiest):
1. **Open Isaac Sim** (already running)
2. **File → Import**
3. **Select**: `sony urdf/sony urdf/urdf/sony_robot_fixed.urdf`
4. **Wait for import** (may take 1-2 minutes)
5. **Your robot appears** in 3D viewport!

### Script Method (Advanced):
```python
# In Isaac Sim Script Editor (Window → Script Editor)
from omni.isaac.core.utils.stage import add_reference_to_stage
import omni.usd

# Load your robot
urdf_path = "C:/Users/gamer/Documents/Projects/inpipeline_bot/sony urdf/sony urdf/urdf/sony_robot_fixed.urdf"
robot_prim_path = "/World/SonyRobot"

# Import URDF
from omni.isaac.urdf import _urdf
_urdf.acquire_urdf_interface().parse_urdf(
    urdf_path=urdf_path,
    import_config=_urdf.ImportConfig(
        merge_fixed_joints=False,
        convex_decomp=False,
        import_inertia_tensor=True,
        fix_base=True
    ),
    prim_path=robot_prim_path
)

print("Robot loaded successfully!")
```

---

## Step 3: Create ROS2 Bridge for Isaac Sim

### Create Isaac Sim ROS2 Node:
```python
# File: isaac_sim_ros2_bridge.py
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from geometry_msgs.msg import Twist
from std_msgs.msg import Float32MultiArray
import numpy as np

# Isaac Sim imports (run this inside Isaac Sim)
from omni.isaac.core import World
from omni.isaac.core.articulations import Articulation
from omni.isaac.core.utils.stage import get_stage_units

class IsaacSimROS2Bridge(Node):
    def __init__(self):
        super().__init__('isaac_sim_bridge')
        
        # Initialize Isaac Sim World
        self.world = World.instance()
        if self.world is None:
            self.world = World()
        
        # Get robot articulation
        self.robot = self.world.scene.get_object("SonyRobot")
        if self.robot is None:
            self.get_logger().error("Robot not found in Isaac Sim!")
            return
        
        # ROS2 Publishers
        self.joint_state_pub = self.create_publisher(
            JointState, '/joint_states', 10)
        
        # ROS2 Subscribers
        self.joint_cmd_sub = self.create_subscription(
            JointState, '/joint_commands', self.joint_command_callback, 10)
        
        self.cmd_vel_sub = self.create_subscription(
            Twist, '/cmd_vel', self.cmd_vel_callback, 10)
        
        # Timer for publishing joint states
        self.timer = self.create_timer(0.05, self.publish_joint_states)  # 20Hz
        
        self.get_logger().info("Isaac Sim ROS2 Bridge started!")
    
    def joint_command_callback(self, msg):
        """Receive joint commands from ROS2 and apply to Isaac Sim robot"""
        try:
            if self.robot is None:
                return
            
            # Map joint names to indices
            joint_positions = {}
            for i, name in enumerate(msg.name):
                if i < len(msg.position):
                    joint_positions[name] = msg.position[i]
            
            # Apply to Isaac Sim robot
            for joint_name, position in joint_positions.items():
                try:
                    joint_index = self.robot.get_dof_index(joint_name)
                    self.robot.set_joint_position(position, joint_index)
                except:
                    self.get_logger().warn(f"Joint {joint_name} not found")
            
            self.get_logger().debug(f"Applied joint commands: {len(joint_positions)} joints")
            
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
            
            # Create JointState message
            joint_state_msg = JointState()
            joint_state_msg.header.stamp = self.get_clock().now().to_msg()
            
            # Get joint names
            joint_names = [
                "pitch1_1", "pitch2_1", "roll1",
                "pitch1_2", "pitch2_2", "roll2", "roll3"
            ]
            
            joint_state_msg.name = joint_names
            joint_state_msg.position = joint_positions.tolist()
            joint_state_msg.velocity = joint_velocities.tolist()
            
            # Publish
            self.joint_state_pub.publish(joint_state_msg)
            
        except Exception as e:
            self.get_logger().error(f"Joint state publish error: {e}")

def main():
    rclpy.init()
    bridge = IsaacSimROS2Bridge()
    
    try:
        rclpy.spin(bridge)
    except KeyboardInterrupt:
        pass
    finally:
        bridge.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

---

## Step 4: Create GUI to ROS2 Bridge

### Update Your GUI to Publish ROS2 Commands:
```python
# File: gui_ros2_bridge.py
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from geometry_msgs.msg import Twist
import threading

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
        
        self.gui_callbacks = []
        
        self.get_logger().info("GUI ROS2 Bridge started!")
    
    def send_joint_commands(self, joint_positions):
        """Send joint commands from GUI to ROS2"""
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        
        msg.name = list(joint_positions.keys())
        msg.position = list(joint_positions.values())
        
        self.joint_cmd_pub.publish(msg)
        self.get_logger().info(f"Sent joint commands: {len(joint_positions)} joints")
    
    def send_velocity_command(self, linear_x, angular_z):
        """Send velocity commands from GUI to ROS2"""
        msg = Twist()
        msg.linear.x = linear_x
        msg.angular.z = angular_z
        
        self.cmd_vel_pub.publish(msg)
    
    def joint_state_callback(self, msg):
        """Receive joint states from Isaac Sim and update GUI"""
        joint_positions = {}
        for i, name in enumerate(msg.name):
            if i < len(msg.position):
                joint_positions[name] = msg.position[i]
        
        # Update GUI (call registered callbacks)
        for callback in self.gui_callbacks:
            try:
                callback(joint_positions)
            except Exception as e:
                self.get_logger().error(f"GUI callback error: {e}")
    
    def add_gui_callback(self, callback):
        """Register GUI update callback"""
        self.gui_callbacks.append(callback)

# Global ROS2 bridge instance
_ros2_bridge = None

def get_ros2_bridge():
    global _ros2_bridge
    if _ros2_bridge is None:
        rclpy.init()
        _ros2_bridge = GUIRos2Bridge()
        
        # Start ROS2 spinning in separate thread
        def spin_ros2():
            rclpy.spin(_ros2_bridge)
        
        ros2_thread = threading.Thread(target=spin_ros2, daemon=True)
        ros2_thread.start()
    
    return _ros2_bridge
```

---

## Step 5: Integration Steps

### Complete Setup Process:

#### 1. Start Isaac Sim:
```bash
# Already running - great!
```

#### 2. Load Robot in Isaac Sim:
- **File → Import → Select your URDF**
- **Wait for robot to appear**

#### 3. Start Isaac Sim ROS2 Bridge:
```bash
# In Isaac Sim Script Editor, run:
exec(open('isaac_sim_ros2_bridge.py').read())
```

#### 4. Start Your GUI with ROS2:
```bash
python main.py
```

#### 5. Test the Complete System:
1. **Move joint sliders in GUI**
2. **Commands sent via ROS2**
3. **Robot moves in Isaac Sim**
4. **Isaac Sim sends feedback to GUI**
5. **Complete digital twin loop!**

---

## Step 6: Expected Workflow

### Digital Twin Data Flow:
```
GUI Joint Slider → ROS2 /joint_commands → Isaac Sim Robot → ROS2 /joint_states → GUI Update
```

### Real Robot Integration:
```
GUI → ROS2 → Isaac Sim (Digital Twin)
    ↓
    ROS2 → Pi Bridge → Real Robot
```

### What You'll See:
- ✅ **Move GUI sliders** → Robot moves in Isaac Sim 3D
- ✅ **Real-time synchronization** between GUI and Isaac Sim
- ✅ **Physics simulation** in Isaac Sim
- ✅ **Collision detection** and realistic movement
- ✅ **Digital twin** of your real robot

---

## Step 7: Quick Test Commands

### Test ROS2 Topics:
```bash
# List topics
ros2 topic list

# Should see:
# /joint_commands
# /joint_states
# /cmd_vel

# Test joint command
ros2 topic pub /joint_commands sensor_msgs/JointState "{
  name: ['pitch1_1', 'pitch2_1'],
  position: [0.5, -0.3]
}"

# Check joint states
ros2 topic echo /joint_states
```

---

## Troubleshooting

### Issue 1: Robot doesn't appear in Isaac Sim
- **Check URDF path** is correct
- **Verify joint limits** are not 0,0
- **Try manual import**: File → Import

### Issue 2: ROS2 connection fails
- **Check ROS2 installation**: `ros2 --version`
- **Source ROS2**: `source /opt/ros/jazzy/setup.bash`
- **Install missing packages**: `pip install rclpy sensor-msgs`

### Issue 3: Joint commands not working
- **Check joint names** match URDF
- **Verify topic names**: `ros2 topic list`
- **Test with command line** first

---

## Success Indicators

### When Everything Works:
- ✅ **Robot visible in Isaac Sim 3D viewport**
- ✅ **GUI sliders move Isaac Sim robot**
- ✅ **ROS2 topics active** (`ros2 topic list`)
- ✅ **Real-time synchronization**
- ✅ **Physics simulation** working

**You'll have a complete digital twin of your pipeline robot! 🚀**

Start with Step 2 (loading URDF in Isaac Sim) and work through each step. The digital twin will be amazing!