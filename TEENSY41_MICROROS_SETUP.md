# Teensy 4.1 micro-ROS Setup Guide - PRODUCTION READY

## 🔴 CRITICAL FIXES APPLIED

**IMPORTANT**: Use `teensy41_microros_production_fixed.ino` - the original firmware had critical safety and stability issues.

### ✅ Production Fixes Applied:
1. **Correct micro-ROS transport** - `set_microros_serial_transports(Serial)` for Teensy 4.1
2. **DS51150 servo calibration** - Proper 270° range (80-600 PWM)
3. **ROS-compliant joint names** - `arm1_j1a`, `arm1_j1b`, etc.
4. **Fixed string memory allocation** - Prevents micro-ROS crashes
5. **Allocated frame_id memory** - Prevents hard crashes
6. **Non-blocking camera sequences** - FSM-based, no `delay()`
7. **Motor safety timeout** - 300ms timeout prevents runaway
8. **Motor acceleration limiting** - Prevents brownouts
9. **12-bit ADC scaling** - Correct for Teensy 4.1 (0-4095)
10. **Safe servo indexing** - Zero-based, bounds checking
11. **DS51150 power management** - OE pin safety control

## 🎯 Complete Hardware Integration

This guide sets up your Teensy 4.1 with micro-ROS to integrate with your Pi5 ROS2 system.

### 📋 **Hardware Requirements**

#### **Teensy 4.1 Board**
- Teensy 4.1 microcontroller
- USB cable for programming and communication
- Breadboard or PCB for connections

#### **Motor Control**
- 2x Cytron motor drivers (PWM/DIR)
- DC motors for forward/backward and left/right movement
- Power supply for motors (12V recommended)

#### **Servo Control**
- PCA9685 16-channel servo driver
- 8x servos for dual arm control (4 per arm)
- 3x servos for camera control (pan/tilt/roll)
- 5V power supply for servos

#### **Sensors**
- BNO055 IMU sensor (I2C)
- Gas sensor (analog)
- Temperature sensor (analog)
- Pressure sensor (analog)
- Humidity sensor (analog)
- Battery voltage/current sensors

### 🔌 **Wiring Diagram**

#### **I2C Connections (SDA=18, SCL=19)**
```
Teensy 4.1    PCA9685       BNO055
Pin 18 (SDA) → SDA         → SDA
Pin 19 (SCL) → SCL         → SCL
3.3V         → VCC         → VIN
GND          → GND         → GND
Pin 2        → OE (Output Enable)
```

#### **Motor Driver Connections**
```
Teensy 4.1    Cytron 1 (F/B)    Cytron 2 (L/R)
Pin 9 (PWM)  → PWM              
Pin 7 (DIR)  → DIR              
Pin 3 (PWM)                    → PWM
Pin 4 (DIR)                    → DIR
```

#### **Servo Connections (via PCA9685)**
```
PCA9685 Channel    Servo Function
0                → ARM1_JOINT1_A
1                → ARM1_JOINT1_B  
2                → ARM1_JOINT2_A
3                → ARM1_JOINT2_B
4                → ARM2_JOINT1_A
5                → ARM2_JOINT1_B
6                → ARM2_JOINT2_A
7                → ARM2_JOINT2_B
8                → Camera Servo 1 (Pan)
9                → Camera Servo 2 (Tilt)
10               → Camera Servo 3 (Roll)
```

#### **Analog Sensor Connections**
```
Teensy 4.1    Sensor
A0           → Gas sensor output
A1           → Temperature sensor output
A2           → Pressure sensor output
A3           → Humidity sensor output
A6           → Battery voltage (via voltage divider)
A7           → Battery current sensor output
```

### 💻 **Software Setup**

#### **1. Install Arduino IDE and Teensy Support**

1. **Download Arduino IDE 2.x**
   - https://www.arduino.cc/en/software

2. **Install Teensyduino**
   - https://www.pjrc.com/teensy/teensyduino.html
   - Follow installation instructions for your OS

3. **Install Required Libraries**
   ```
   Tools → Manage Libraries → Install:
   - Adafruit PWM Servo Driver Library
   - Adafruit BNO055
   - Adafruit Unified Sensor
   - CytronMotorDriver
   ```

#### **2. Install micro-ROS for Arduino**

1. **Download micro-ROS Arduino Library**
   ```bash
   # Download from: https://github.com/micro-ROS/micro_ros_arduino
   # Or use Arduino Library Manager: Search "micro_ros_arduino"
   ```

2. **Configure Board Settings**
   ```
   Tools → Board → Teensyduino → Teensy 4.1
   Tools → USB Type → Serial
   Tools → CPU Speed → 600 MHz
   Tools → Optimize → Faster
   ```

#### **3. Upload the Firmware**

1. **Open the Code**
   - Open `teensy41_microros_complete.ino` in Arduino IDE

2. **Verify Libraries**
   - Ensure all libraries are installed
   - Check for any compilation errors

3. **Upload to Teensy**
   - Connect Teensy 4.1 via USB
   - Click Upload button
   - Press reset button on Teensy if needed

### 🚀 **Pi5 Integration**

#### **1. Connect Teensy to Pi5**
```bash
# Connect Teensy 4.1 to Pi5 via USB
# Check if detected
lsusb | grep -i teensy
ls /dev/ttyACM*
```

#### **2. Start micro-ROS Agent on Pi5**
```bash
# Install micro-ROS agent (if not already installed)
sudo apt install ros-jazzy-micro-ros-agent

# Start the agent
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyACM0 -b 115200
```

#### **3. Verify Communication**
```bash
# In another terminal, check topics
ros2 topic list

# Should see:
# /cmd_vel
# /imu/data
# /joint_states
# /joint_commands
# /battery/voltage
# /battery/current
# /sensors/gas
# /sensors/temperature
# /sensors/pressure
# /sensors/humidity
# /camera/pan
# /camera/tilt
# /lights/brightness
# /robot/mode
```

### 🧪 **Testing Commands**

#### **1. Test Motor Control**
```bash
# Move forward
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.5}, angular: {z: 0.0}}'

# Turn left
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.0}, angular: {z: 0.5}}'

# Stop
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.0}, angular: {z: 0.0}}'
```

#### **2. Test Joint Control**
```bash
# Move arm joint
ros2 topic pub /joint_commands sensor_msgs/msg/JointState '{name: ["J1A"], position: [0.5]}'

# Move camera servo
ros2 topic pub /camera/pan std_msgs/msg/Float32 '{data: 90.0}'
ros2 topic pub /camera/tilt std_msgs/msg/Float32 '{data: 45.0}'
```

#### **3. Test Lights**
```bash
# Turn on lights (50% brightness)
ros2 topic pub /lights/brightness std_msgs/msg/Int32 '{data: 50}'

# Turn off lights
ros2 topic pub /lights/brightness std_msgs/msg/Int32 '{data: 0}'
```

#### **4. Monitor Sensors**
```bash
# Watch IMU data
ros2 topic echo /imu/data

# Watch joint states
ros2 topic echo /joint_states

# Watch battery voltage
ros2 topic echo /battery/voltage

# Watch environmental sensors
ros2 topic echo /sensors/temperature
ros2 topic echo /sensors/gas
```

### 🔧 **Troubleshooting**

#### **Connection Issues**
```bash
# Check USB connection
lsusb | grep -i teensy

# Check permissions
sudo chmod 666 /dev/ttyACM0

# Restart micro-ROS agent
sudo systemctl restart micro-ros-agent
```

#### **Compilation Errors**
- Ensure all libraries are installed
- Check Arduino IDE board settings
- Verify Teensy 4.1 is selected
- Update Teensyduino if needed

#### **ROS2 Communication Issues**
```bash
# Check ROS2 environment
source /opt/ros/jazzy/setup.bash

# Restart micro-ROS agent with verbose output
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyACM0 -v6
```

### 📊 **ROS2 Topic Reference**

#### **Subscribed Topics (Teensy receives)**
| Topic | Message Type | Description |
|-------|-------------|-------------|
| `/cmd_vel` | `geometry_msgs/Twist` | Motor movement commands |
| `/motor_pwm` | `std_msgs/Int32` | PWM speed setting |
| `/joint_commands` | `sensor_msgs/JointState` | Joint position commands |
| `/camera/pan` | `std_msgs/Float32` | Camera pan angle |
| `/camera/tilt` | `std_msgs/Float32` | Camera tilt angle |
| `/lights/brightness` | `std_msgs/Int32` | Light brightness (0-100) |
| `/robot/mode` | `std_msgs/String` | Robot mode (manual/autonomous) |

#### **Published Topics (Teensy sends)**
| Topic | Message Type | Description |
|-------|-------------|-------------|
| `/imu/data` | `sensor_msgs/Imu` | IMU orientation and motion |
| `/joint_states` | `sensor_msgs/JointState` | Current joint positions |
| `/battery/voltage` | `std_msgs/Float32` | Battery voltage |
| `/battery/current` | `std_msgs/Float32` | Battery current |
| `/sensors/gas` | `std_msgs/Int32` | Gas sensor reading (ppm) |
| `/sensors/temperature` | `std_msgs/Float32` | Temperature (°C) |
| `/sensors/pressure` | `std_msgs/Float32` | Pressure (hPa) |
| `/sensors/humidity` | `std_msgs/Float32` | Humidity (%) |

### 🎯 **Integration with Your System**

Once the Teensy is running:

1. **Pi5 Hardware Interface Node** will automatically connect
2. **GUI controls** will send commands through Pi5 → Teensy
3. **Sensor data** will flow: Teensy → Pi5 → Laptop GUI
4. **Real-time control** of all hardware components

Your complete system architecture:
```
Laptop GUI ↔ Pi5 (ROS2 + WebSocket) ↔ Teensy 4.1 (micro-ROS) ↔ Hardware
```

The Teensy firmware provides the same functionality as your Arduino code but integrated with ROS2 for seamless communication with your Pi5 system! 🚀