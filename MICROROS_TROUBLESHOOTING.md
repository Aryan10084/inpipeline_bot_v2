# micro-ROS Connection Troubleshooting

## Problem: No ROS2 nodes listed - micro-ROS not connecting

### Step 1: Check ESP32 Serial Output

**Open Arduino IDE Serial Monitor (115200 baud):**

Expected output:
```
Initializing BNO055...
BNO055 initialized!
ESP32 micro-ROS node ready!
```

**If you see errors like:**
- `Failed to create node` 
- `Transport error`
- `Connection timeout`

→ **micro-ROS agent not running or wrong port**

### Step 2: Check USB Connection on Pi

```bash
# Check if ESP32 is detected
ls /dev/ttyUSB* /dev/ttyACM*

# Should show something like:
# /dev/ttyUSB0  or  /dev/ttyACM0
```

**If no device found:**
- Try different USB cable
- Try different USB port on Pi
- Check ESP32 is powered (LED should be on)

### Step 3: Start micro-ROS Agent with Debug

```bash
# Make sure ROS2 is sourced
source /opt/ros/jazzy/setup.bash

# Start agent with verbose output
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0 -b 115200 -v6
```

**Expected output:**
```
[INFO] [micro_ros_agent]: Serial port opened
[INFO] [micro_ros_agent]: Connected to client
[INFO] [micro_ros_agent]: Session established
```

**If you see:**
- `Failed to open serial port` → Wrong device path
- `No response from client` → ESP32 not running micro-ROS
- `Connection timeout` → Baud rate mismatch

### Step 4: Try Different Device Paths

```bash
# Check all possible devices
ls -la /dev/tty*

# Try different paths:
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyACM0 -b 115200
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB1 -b 115200
```

### Step 5: Reset ESP32 and Restart Agent

1. **Press ESP32 reset button**
2. **Wait 3 seconds**
3. **Start agent again**

### Step 6: Check ROS2 Environment

```bash
# Verify ROS2 is working
ros2 node list
# Should show at least: /micro_ros_agent (when connected)

# Check topics when connected
ros2 topic list
# Should show: /imu/data, /pressure, /battery_voltage, /battery_current
```

### Step 7: Alternative - Use WiFi Transport

If serial doesn't work, try WiFi:

**ESP32 Code Change:**
```cpp
// Replace serial transport setup with:
IPAddress agent_ip(192, 168, 29, 171);  // Your Pi IP
size_t agent_port = 8888;

rmw_uros_set_custom_transport(
  false,  // UDP instead of serial
  (void *) &agent_ip,
  esp32_wifi_transport_open,
  esp32_wifi_transport_close,
  esp32_wifi_transport_write,
  esp32_wifi_transport_read
);
```

**Pi Agent:**
```bash
ros2 run micro_ros_agent micro_ros_agent udp4 --port 8888
```

### Step 8: Minimal Test Code

If still not working, try this minimal ESP32 test:

```cpp
#include <micro_ros_arduino.h>
#include <rcl/rcl.h>
#include <rclc/rclc.h>
#include <std_msgs/msg/int32.h>

rcl_node_t node;
rcl_publisher_t publisher;
std_msgs__msg__Int32 msg;
rclc_support_t support;
rcl_allocator_t allocator;

void setup() {
  Serial.begin(115200);
  
  // Use default transport
  set_microros_transports();
  
  delay(2000);
  
  allocator = rcl_get_default_allocator();
  rclc_support_init(&support, 0, NULL, &allocator);
  rclc_node_init_default(&node, "test_node", "", &support);
  rclc_publisher_init_default(&publisher, &node, 
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Int32), "/test");
  
  Serial.println("Test node ready!");
}

void loop() {
  msg.data = millis();
  rcl_publish(&publisher, &msg, NULL);
  delay(1000);
}
```

### Step 9: Check Permissions

```bash
# Add user to dialout group (for serial access)
sudo usermod -a -G dialout $USER

# Logout and login again, then try:
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0 -b 115200
```

### Step 10: Manual Port Check

```bash
# Test serial communication manually
sudo apt install minicom
minicom -D /dev/ttyUSB0 -b 115200

# You should see ESP32 output
# Press Ctrl+A then X to exit
```

## Quick Fix Commands

```bash
# 1. Check device
ls /dev/ttyUSB* /dev/ttyACM*

# 2. Start agent with debug
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0 -b 115200 -v6

# 3. In another terminal, check nodes
ros2 node list

# 4. Check topics
ros2 topic list
```

## Success Indicators

**Agent terminal shows:**
```
[INFO] [micro_ros_agent]: Connected to client
[INFO] [micro_ros_agent]: Session established
```

**ros2 node list shows:**
```
/esp32_test_node
/micro_ros_agent
```

**ros2 topic list shows:**
```
/battery_current
/battery_voltage
/imu/data
/motor_control
/parameter_events
/pressure
/relay_control
/rosout
/servo_control
```

Try these steps in order and let me know what output you get!