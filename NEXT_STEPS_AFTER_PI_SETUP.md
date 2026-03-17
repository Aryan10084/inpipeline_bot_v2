# Next Steps After Pi Setup Complete

Congratulations! Your Raspberry Pi is now set up. Here's what to do next.

---

## STEP 1: Test Laptop-to-Pi Connection (5 minutes)

### On Raspberry Pi
Make sure API server is running:
```bash
cd ~/pi_bridge
python3 api_server.py
```

You should see:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### On Your Laptop (Windows)

1. **Find Pi's IP address**
   - On Pi, run: `ip addr show eth0`
   - Note the IP (e.g., 192.168.1.100)

2. **Test connection from laptop**
   ```powershell
   # Test ping
   ping 192.168.1.100
   
   # Test API
   curl http://192.168.1.100:8000/health
   ```
   
   Should return: `{"status":"healthy","timestamp":"..."}`

3. **Open your laptop control app**
   ```powershell
   cd C:\Users\gamer\Documents\Projects\inpipeline_bot
   python main.py
   ```

4. **Configure laptop app**
   - Click **File → Settings**
   - Set **Pi IP Address**: `192.168.1.100` (or your Pi's IP)
   - **Uncheck** "Demo Mode"
   - Click **Save**

5. **Connect to Pi**
   - Click **Connection → Connect**
   - Status should turn **green** "Connected"
   - Check Pi terminal - you should see connection logs

6. **Test basic commands**
   - Try clicking movement buttons (Forward, Backward, etc.)
   - Check Pi terminal - you should see log messages like:
     ```
     INFO: Move: linear=0.3, angular=0.0
     ```
   - Try joint control sliders
   - Try calibration buttons

### ✅ Success Criteria
- [ ] Laptop can ping Pi
- [ ] Health check returns success
- [ ] Laptop app connects (green status)
- [ ] Commands appear in Pi logs
- [ ] No connection errors

---

## STEP 2: Create ROS2 Nodes (Next Phase)

Now we need to create the ROS2 nodes that will:
1. Receive commands from API server
2. Publish to ROS2 topics
3. Subscribe to sensor topics
4. Send data back to laptop

### Node 1: Hardware Interface Node

Create file `~/pi_bridge/ros2_ws/src/pi_bridge/pi_bridge/hardware_interface_node.py`:

```python
#!/usr/bin/env python3
"""
Hardware Interface Node
Communicates with Teensy 4.1 via micro-ROS
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import String, Float32, Int32
from sensor_msgs.msg import Imu

class HardwareInterfaceNode(Node):
    def __init__(self):
        super().__init__('hardware_interface_node')
        self.get_logger().info('Hardware Interface Node started')
        
        # Publishers (to Teensy)
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.joint_pub = self.create_publisher(String, '/joint_command', 10)
        
        # Subscribers (from Teensy)
        self.imu_sub = self.create_subscription(
            Imu, '/imu/data', self.imu_callback, 10)
        self.encoder_sub = self.create_subscription(
            String, '/encoders', self.encoder_callback, 10)
        self.gas_sub = self.create_subscription(
            Int32, '/gas_sensor', self.gas_callback, 10)
        self.temp_sub = self.create_subscription(
            Float32, '/temperature', self.temp_callback, 10)
        self.battery_sub = self.create_subscription(
            Float32, '/battery', self.battery_callback, 10)
        
        # Store latest sensor data
        self.sensor_data = {
            'imu': {'roll': 0, 'pitch': 0, 'yaw': 0},
            'encoders': {'left': 0, 'right': 0},
            'gas': 0,
            'temperature': 0,
            'battery': 0
        }
        
        self.get_logger().info('Subscribed to sensor topics')
    
    def imu_callback(self, msg):
        # Convert quaternion to euler angles (simplified)
        self.sensor_data['imu'] = {
            'roll': 0,  # TODO: Convert from quaternion
            'pitch': 0,
            'yaw': 0
        }
    
    def encoder_callback(self, msg):
        # Parse encoder data
        try:
            data = msg.data.split(',')
            self.sensor_data['encoders'] = {
                'left': int(data[0]),
                'right': int(data[1])
            }
        except:
            pass
    
    def gas_callback(self, msg):
        self.sensor_data['gas'] = msg.data
    
    def temp_callback(self, msg):
        self.sensor_data['temperature'] = msg.data
    
    def battery_callback(self, msg):
        self.sensor_data['battery'] = msg.data
    
    def publish_cmd_vel(self, linear, angular):
        """Publish movement command"""
        msg = Twist()
        msg.linear.x = linear
        msg.angular.z = angular
        self.cmd_vel_pub.publish(msg)
        self.get_logger().info(f'Published cmd_vel: {linear}, {angular}')
    
    def publish_joint_command(self, joint, angle):
        """Publish joint command"""
        msg = String()
        msg.data = f"{joint}:{angle}"
        self.joint_pub.publish(msg)
        self.get_logger().info(f'Published joint: {joint}={angle}')
    
    def get_sensor_data(self):
        """Get latest sensor data"""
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

### Node 2: Bridge Node (Connects ROS2 to API)

Create file `~/pi_bridge/ros2_ws/src/pi_bridge/pi_bridge/bridge_node.py`:

```python
#!/usr/bin/env python3
"""
Bridge Node
Connects ROS2 to FastAPI server
"""

import rclpy
from rclpy.node import Node
import asyncio
import json
from threading import Thread

# Import the hardware interface
from .hardware_interface_node import HardwareInterfaceNode

class BridgeNode(Node):
    def __init__(self):
        super().__init__('bridge_node')
        self.get_logger().info('Bridge Node started')
        
        # Create hardware interface
        self.hw_interface = HardwareInterfaceNode()
        
        # Timer to publish sensor data
        self.timer = self.create_timer(0.1, self.publish_telemetry)  # 10 Hz
        
        self.get_logger().info('Bridge ready')
    
    def publish_telemetry(self):
        """Publish telemetry data to API server"""
        data = self.hw_interface.get_sensor_data()
        # TODO: Send to API server via WebSocket
        # For now, just log
        # self.get_logger().info(f'Telemetry: {data}')
    
    def handle_move_command(self, linear, angular):
        """Handle movement command from API"""
        self.hw_interface.publish_cmd_vel(linear, angular)
    
    def handle_joint_command(self, joint, angle):
        """Handle joint command from API"""
        self.hw_interface.publish_joint_command(joint, angle)

def main(args=None):
    rclpy.init(args=args)
    node = BridgeNode()
    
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

### Build the nodes
```bash
cd ~/pi_bridge/ros2_ws
colcon build --symlink-install
source install/setup.bash
```

### Test the nodes
```bash
# Terminal 1: Start hardware interface
ros2 run pi_bridge hardware_interface_node

# Terminal 2: Check topics
ros2 topic list

# Terminal 3: Test publishing
ros2 topic pub /cmd_vel geometry_msgs/Twist "{linear: {x: 0.5}, angular: {z: 0.0}}"
```

---

## STEP 3: Integrate ROS2 with API Server

Now we need to connect the API server to ROS2 nodes.

### Update api_server.py

Add ROS2 integration at the top:
```python
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import String
```

Add ROS2 node initialization in startup:
```python
@app.on_event("startup")
async def startup_event():
    logger.info("Starting Pipeline Robot Bridge API")
    
    # Initialize ROS2
    rclpy.init()
    # Create a simple publisher node
    # TODO: Connect to bridge_node
    
    robot_state.connected = True
```

Update move endpoint to publish to ROS2:
```python
@app.post("/move")
async def move_robot(command: MoveCommand):
    logger.info(f"Move: linear={command.linear}, angular={command.angular}")
    
    # TODO: Publish to ROS2 /cmd_vel topic
    # For now, just log
    
    return {"status": "ok", "linear": command.linear, "angular": command.angular}
```

---

## STEP 4: Test End-to-End

### Start everything on Pi:

```bash
# Terminal 1: Start micro-ROS agent (if Teensy connected)
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyACM0

# Terminal 2: Start hardware interface
ros2 run pi_bridge hardware_interface_node

# Terminal 3: Start API server
cd ~/pi_bridge
python3 api_server.py
```

### On laptop:
1. Open control app
2. Connect to Pi
3. Try movement commands
4. Check Pi terminals for activity

---

## STEP 5: What's Still Needed

### Immediate Tasks:
1. ✅ Test laptop-to-Pi connection
2. 🔄 Create ROS2 nodes (started above)
3. 🔄 Integrate ROS2 with API server
4. 🔄 Test with simulated data

### Next Phase (Teensy):
1. Flash Teensy with micro-ROS firmware
2. Implement motor control on Teensy
3. Implement sensor reading on Teensy
4. Test Teensy-to-Pi communication

### Future:
1. Add camera streaming
2. Integrate ML model
3. Add calibration routines
4. Full system integration

---

## Quick Test Commands

### Test from laptop PowerShell:
```powershell
# Test health
curl http://192.168.1.100:8000/health

# Test move command
curl -X POST http://192.168.1.100:8000/move -H "Content-Type: application/json" -d "{\"linear\":0.5,\"angular\":0.0}"

# Test stop
curl -X POST http://192.168.1.100:8000/stop

# Test joint control
curl -X POST http://192.168.1.100:8000/joint_control -H "Content-Type: application/json" -d "{\"joint\":\"J1A\",\"angle\":45}"
```

### Test ROS2 on Pi:
```bash
# List topics
ros2 topic list

# Echo cmd_vel
ros2 topic echo /cmd_vel

# Publish test command
ros2 topic pub /cmd_vel geometry_msgs/Twist "{linear: {x: 0.5}}"
```

---

## Troubleshooting

### Laptop can't connect
- Check Pi IP: `ip addr show`
- Check firewall: `sudo ufw status`
- Restart API server

### ROS2 topics not appearing
- Source ROS2: `source /opt/ros/jazzy/setup.bash`
- Check node is running: `ros2 node list`
- Check for errors in node output

### Commands not working
- Check API server logs
- Check ROS2 node logs
- Verify topic names match

---

## Success Criteria

✅ **Phase 2 Complete When:**
- [ ] Laptop connects to Pi successfully
- [ ] Commands from laptop appear in Pi logs
- [ ] ROS2 nodes are running
- [ ] Topics are being published
- [ ] No connection errors
- [ ] Ready for Teensy integration

---

## Time Estimate

- Test connection: 5 minutes
- Create ROS2 nodes: 1 hour
- Integration: 30 minutes
- Testing: 30 minutes

**Total: ~2 hours**

---

**You're making great progress!** 🚀

Next: Test the laptop connection, then we'll create the full ROS2 nodes.
