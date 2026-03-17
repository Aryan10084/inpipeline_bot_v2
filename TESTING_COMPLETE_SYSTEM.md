# Testing Complete System - End-to-End

You've implemented the ROS2 nodes. Now let's test everything works together.

---

## STEP 1: Start All Services on Pi

### Terminal 1: Start micro-ROS Agent (if Teensy connected)
```bash
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyACM0
```

**If Teensy not connected yet**: Skip this for now. We'll test without it first.

### Terminal 2: Start Hardware Interface Node
```bash
source /opt/ros/jazzy/setup.bash
source ~/pi_bridge/ros2_ws/install/setup.bash
ros2 run pi_bridge hardware_interface_node
```

Should see:
```
[INFO] [hardware_interface_node]: Hardware Interface Node started
[INFO] [hardware_interface_node]: Subscribed to sensor topics
```

### Terminal 3: Start Telemetry Node
```bash
source /opt/ros/jazzy/setup.bash
source ~/pi_bridge/ros2_ws/install/setup.bash
ros2 run pi_bridge telemetry_node
```

Should see:
```
[INFO] [telemetry_node]: Telemetry Node started
```

### Terminal 4: Start API Server
```bash
cd ~/pi_bridge
python3 api_server.py
```

Should see:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

---

## STEP 2: Verify ROS2 Topics

### In a new terminal on Pi:
```bash
source /opt/ros/jazzy/setup.bash
source ~/pi_bridge/ros2_ws/install/setup.bash

# List all topics
ros2 topic list
```

**Expected topics**:
```
/cmd_vel
/joint_command
/camera_command
/lights_command
/mode_command
/motor_control
/servo_control
/relay_control
/imu/data
/pressure
/battery_voltage
/battery_current
/telemetry_combined
```

### Check if topics are active:
```bash
# Echo cmd_vel (should be empty until you send commands)
ros2 topic echo /cmd_vel

# In another terminal, test publishing
ros2 topic pub /cmd_vel geometry_msgs/Twist "{linear: {x: 0.5}, angular: {z: 0.0}}" --once
```

You should see the message appear in the echo terminal!

---

## STEP 3: Test API Server with ROS2

### Test from Pi terminal:
```bash
# Test move command
curl -X POST http://localhost:8000/move \
  -H "Content-Type: application/json" \
  -d '{"linear":0.5,"angular":0.0}'

# Test joint command
curl -X POST http://localhost:8000/joint_control \
  -H "Content-Type: application/json" \
  -d '{"joint":"J1A","angle":45}'

# Test camera command
curl -X POST http://localhost:8000/camera_control \
  -H "Content-Type: application/json" \
  -d '{"command":"OPEN"}'

# Test lights command
curl -X POST http://localhost:8000/lights_control \
  -H "Content-Type: application/json" \
  -d '{"state":true}'

# Test mode command
curl -X POST http://localhost:8000/mode_control \
  -H "Content-Type: application/json" \
  -d '{"mode":"manual"}'
```

### Check the logs:

**In Hardware Interface Node terminal**, you should see:
```
[INFO] [hardware_interface_node]: Motor: 127:1,0:0
[INFO] [hardware_interface_node]: Joint: J1A_S1:45,J1A_S2:-45
[INFO] [hardware_interface_node]: Camera: OPEN
[INFO] [hardware_interface_node]: Lights: ON
[INFO] [hardware_interface_node]: Mode: manual
```

**In API Server terminal**, you should see:
```
INFO: Move: linear=0.5, angular=0.0
INFO: Joint: J1A = 45°
INFO: Camera: OPEN
INFO: Lights: True
INFO: Mode: manual
```

✅ **If you see these logs, ROS2 integration is working!**

---

## STEP 4: Test from Laptop App

### On Windows Laptop:

1. **Make sure app is running**:
   ```powershell
   python main.py
   ```

2. **Connect to Pi**:
   - Should already be connected to `192.168.29.171`
   - Status should be green "Connected"

3. **Test Movement Controls**:
   - Click **Forward** button
   - Check Pi terminals - should see motor commands
   - Try other direction buttons

4. **Test Joint Control**:
   - Go to **Joint Control** tab
   - Move a slider (e.g., J1A to 45°)
   - Check Pi terminals - should see joint commands

5. **Test Camera Control**:
   - Go to **Dashboard** tab
   - Click **"Open Camera"**
   - Check Pi terminals - should see camera sequence

6. **Test Lights**:
   - Click **"Lights: OFF"** button
   - Should change to **"Lights: ON"**
   - Check Pi terminals - should see relay command

7. **Test Mode Switch**:
   - Click **"Autonomous"** button
   - Check Pi terminals - should see mode change

---

## STEP 5: Monitor ROS2 Topics in Real-Time

### While using laptop app, monitor topics:

**Terminal 1: Watch cmd_vel**
```bash
ros2 topic echo /cmd_vel
```

**Terminal 2: Watch joint commands**
```bash
ros2 topic echo /joint_command
```

**Terminal 3: Watch motor control**
```bash
ros2 topic echo /motor_control
```

**Terminal 4: Watch servo control**
```bash
ros2 topic echo /servo_control
```

As you use the laptop app, you should see messages appearing in these terminals!

---

## STEP 6: Check ROS2 Node Graph

```bash
# Install if not already installed
sudo apt install ros-jazzy-rqt-graph

# Run graph viewer
rqt_graph
```

You should see:
- `api_bridge_node` publishing to topics
- `hardware_interface_node` subscribing to topics
- `telemetry_node` publishing telemetry

---

## STEP 7: Test Telemetry Flow (When Teensy Connected)

Once Teensy is connected and publishing sensor data:

```bash
# Watch IMU data
ros2 topic echo /imu/data

# Watch battery voltage
ros2 topic echo /battery_voltage

# Watch combined telemetry
ros2 topic echo /telemetry_combined
```

This data will flow:
```
Teensy → micro-ROS → Hardware Interface Node → Telemetry Node → API Server → Laptop App
```

---

## Troubleshooting

### ROS2 topics not appearing
```bash
# Make sure you sourced ROS2
source /opt/ros/jazzy/setup.bash
source ~/pi_bridge/ros2_ws/install/setup.bash

# Check if nodes are running
ros2 node list
```

### API server not publishing to ROS2
```bash
# Check API server logs for errors
# Make sure rclpy.init() was called
# Check if ros_node is not None
```

### Commands not reaching hardware interface node
```bash
# Check topic names match
ros2 topic list

# Check if hardware interface node is subscribed
ros2 topic info /cmd_vel
```

### Python import errors
```bash
# Rebuild workspace
cd ~/pi_bridge/ros2_ws
colcon build --symlink-install
source install/setup.bash
```

---

## Success Criteria

✅ **System is working when**:
- [ ] All ROS2 nodes start without errors
- [ ] API server starts with ROS2 integration
- [ ] `ros2 topic list` shows all expected topics
- [ ] Laptop app connects successfully
- [ ] Movement commands appear in ROS2 topics
- [ ] Joint commands appear in ROS2 topics
- [ ] Camera/lights/mode commands work
- [ ] Logs show command flow through system

---

## What's Working Now

```
✅ Laptop App (Windows)
        ↓ WiFi (REST API)
✅ API Server (FastAPI)
        ↓ ROS2 Topics
✅ Hardware Interface Node
        ↓ ROS2 Topics (to Teensy)
🔄 Teensy 4.1 (Next Phase)
        ↓ Hardware Pins
🔄 Motors/Servos/Sensors (Next Phase)
```

---

## Next Steps

### If Everything Works:
**Phase 3: Teensy Firmware**
1. Flash Teensy with micro-ROS firmware
2. Implement motor control (PWM + DIR)
3. Implement servo control (11 servos)
4. Implement sensor reading (IMU, pressure, battery)
5. Test with real hardware

### Create Startup Script

Create `~/pi_bridge/start_system.sh`:
```bash
#!/bin/bash
echo "Starting Pipeline Robot System..."

# Source ROS2
source /opt/ros/jazzy/setup.bash
source ~/pi_bridge/ros2_ws/install/setup.bash

# Start micro-ROS agent (if Teensy connected)
# ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyACM0 &

# Start ROS2 nodes
ros2 run pi_bridge hardware_interface_node &
sleep 2
ros2 run pi_bridge telemetry_node &
sleep 2

# Start API server
cd ~/pi_bridge
python3 api_server.py
```

Make executable:
```bash
chmod +x ~/pi_bridge/start_system.sh
```

Run everything with one command:
```bash
~/pi_bridge/start_system.sh
```

---

## Performance Check

### Check CPU usage:
```bash
top
# Look for python3 and ros2 processes
```

### Check network latency:
```bash
# From laptop
ping 192.168.29.171
```

Should be <20ms for WiFi.

### Check ROS2 message rate:
```bash
ros2 topic hz /cmd_vel
```

---

## Summary

**You've completed**:
1. ✅ Laptop control app
2. ✅ Raspberry Pi setup
3. ✅ ROS2 nodes implementation
4. ✅ API-to-ROS2 integration
5. ✅ End-to-end communication

**Next**: Flash Teensy firmware and connect real hardware!

**The software stack is complete!** 🚀

Test everything thoroughly, then move to Phase 3 (Teensy firmware).
