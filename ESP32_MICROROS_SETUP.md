# ESP32 micro-ROS Setup for Testing

Use ESP32 with BNO055 to test the complete system before getting Teensy hardware.

---

## Hardware You Have

- **ESP32** (any variant)
- **BNO055** IMU sensor
- **Connection**: I2C (SDA, SCL)

---

## PART 1: Setup ESP32 with micro-ROS

### Step 1: Install PlatformIO (if not installed)

**On your Windows laptop**:
```powershell
# Install VS Code if not installed
# Then install PlatformIO extension from VS Code marketplace
```

Or use Arduino IDE with micro-ROS library.

### Step 2: Create ESP32 micro-ROS Project

Create folder: `esp32_microros_test`

Create `platformio.ini`:
```ini
[env:esp32dev]
platform = espressif32
board = esp32dev
framework = arduino
monitor_speed = 115200

lib_deps = 
    https://github.com/micro-ROS/micro_ros_platformio
    adafruit/Adafruit BNO055@^1.6.3
    adafruit/Adafruit Unified Sensor@^1.1.14
```

---

## PART 2: ESP32 Firmware Code

Create `src/main.cpp`:

```cpp
#include <Arduino.h>
#include <micro_ros_platformio.h>
#include <rcl/rcl.h>
#include <rclc/rclc.h>
#include <rclc/executor.h>
#include <std_msgs/msg/string.h>
#include <std_msgs/msg/float32.h>
#include <sensor_msgs/msg/imu.h>
#include <geometry_msgs/msg/twist.h>
#include <Wire.h>
#include <Adafruit_BNO055.h>

// micro-ROS objects
rcl_node_t node;
rcl_allocator_t allocator;
rclc_support_t support;
rclc_executor_t executor;

// Publishers (ESP32 -> Pi)
rcl_publisher_t imu_publisher;
rcl_publisher_t pressure_publisher;
rcl_publisher_t voltage_publisher;
rcl_publisher_t current_publisher;

// Subscribers (Pi -> ESP32)
rcl_subscription_t motor_subscriber;
rcl_subscription_t servo_subscriber;
rcl_subscription_t relay_subscriber;

// Messages
sensor_msgs__msg__Imu imu_msg;
std_msgs__msg__Float32 pressure_msg;
std_msgs__msg__Float32 voltage_msg;
std_msgs__msg__Float32 current_msg;
std_msgs__msg__String motor_msg;
std_msgs__msg__String servo_msg;
std_msgs__msg__String relay_msg;

// BNO055 sensor
Adafruit_BNO055 bno = Adafruit_BNO055(55, 0x28);

// Timing
unsigned long last_publish = 0;
const unsigned long PUBLISH_INTERVAL = 50; // 20 Hz

// Mock data
float mock_battery_voltage = 24.0;
float mock_battery_current = 1.5;
float mock_pressure = 101325.0;

// LED for status
#define LED_PIN 2

// Callback for motor commands
void motor_callback(const void *msgin) {
  const std_msgs__msg__String *msg = (const std_msgs__msg__String *)msgin;
  Serial.print("Motor command: ");
  Serial.println(msg->data.data);
  
  // Parse and control motors here
  // Format: "PWM1:DIR1,PWM2:DIR2"
  
  // Blink LED to show command received
  digitalWrite(LED_PIN, HIGH);
  delay(50);
  digitalWrite(LED_PIN, LOW);
}

// Callback for servo commands
void servo_callback(const void *msgin) {
  const std_msgs__msg__String *msg = (const std_msgs__msg__String *)msgin;
  Serial.print("Servo command: ");
  Serial.println(msg->data.data);
  
  // Parse and control servos here
  // Format: "J1A_S1:45,J1A_S2:-45"
}

// Callback for relay commands
void relay_callback(const void *msgin) {
  const std_msgs__msg__String *msg = (const std_msgs__msg__String *)msgin;
  Serial.print("Relay command: ");
  Serial.println(msg->data.data);
  
  // Control relay here
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  
  // Initialize I2C
  Wire.begin();
  
  // Initialize BNO055
  Serial.println("Initializing BNO055...");
  if (!bno.begin()) {
    Serial.println("No BNO055 detected!");
    // Continue anyway with mock data
  } else {
    Serial.println("BNO055 initialized!");
    bno.setExtCrystalUse(true);
  }
  
  // Setup micro-ROS
  Serial.println("Connecting to micro-ROS agent...");
  set_microros_serial_transports(Serial);
  
  delay(2000);
  
  allocator = rcl_get_default_allocator();
  
  // Create init options
  rclc_support_init(&support, 0, NULL, &allocator);
  
  // Create node
  rclc_node_init_default(&node, "esp32_test_node", "", &support);
  
  // Create publishers
  rclc_publisher_init_default(
    &imu_publisher,
    &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(sensor_msgs, msg, Imu),
    "/imu/data"
  );
  
  rclc_publisher_init_default(
    &pressure_publisher,
    &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Float32),
    "/pressure"
  );
  
  rclc_publisher_init_default(
    &voltage_publisher,
    &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Float32),
    "/battery_voltage"
  );
  
  rclc_publisher_init_default(
    &current_publisher,
    &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Float32),
    "/battery_current"
  );
  
  // Create subscribers
  rclc_subscription_init_default(
    &motor_subscriber,
    &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, String),
    "/motor_control"
  );
  
  rclc_subscription_init_default(
    &servo_subscriber,
    &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, String),
    "/servo_control"
  );
  
  rclc_subscription_init_default(
    &relay_subscriber,
    &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, String),
    "/relay_control"
  );
  
  // Create executor
  rclc_executor_init(&executor, &support.context, 3, &allocator);
  rclc_executor_add_subscription(&executor, &motor_subscriber, &motor_msg, &motor_callback, ON_NEW_DATA);
  rclc_executor_add_subscription(&executor, &servo_subscriber, &servo_msg, &servo_callback, ON_NEW_DATA);
  rclc_executor_add_subscription(&executor, &relay_subscriber, &relay_msg, &relay_callback, ON_NEW_DATA);
  
  // Allocate string memory
  motor_msg.data.data = (char*)malloc(100);
  motor_msg.data.capacity = 100;
  servo_msg.data.data = (char*)malloc(100);
  servo_msg.data.capacity = 100;
  relay_msg.data.data = (char*)malloc(100);
  relay_msg.data.capacity = 100;
  
  Serial.println("ESP32 micro-ROS node ready!");
  digitalWrite(LED_PIN, HIGH);
  delay(500);
  digitalWrite(LED_PIN, LOW);
}

void loop() {
  // Spin executor to handle incoming messages
  rclc_executor_spin_some(&executor, RCL_MS_TO_NS(10));
  
  // Publish sensor data at regular intervals
  if (millis() - last_publish >= PUBLISH_INTERVAL) {
    last_publish = millis();
    
    // Read BNO055 IMU
    sensors_event_t event;
    bno.getEvent(&event);
    
    // Get quaternion
    imu::Quaternion quat = bno.getQuat();
    
    // Fill IMU message
    imu_msg.header.stamp.sec = millis() / 1000;
    imu_msg.header.stamp.nanosec = (millis() % 1000) * 1000000;
    imu_msg.header.frame_id.data = (char*)"imu_link";
    
    imu_msg.orientation.x = quat.x();
    imu_msg.orientation.y = quat.y();
    imu_msg.orientation.z = quat.z();
    imu_msg.orientation.w = quat.w();
    
    // Get linear acceleration
    imu::Vector<3> accel = bno.getVector(Adafruit_BNO055::VECTOR_ACCELEROMETER);
    imu_msg.linear_acceleration.x = accel.x();
    imu_msg.linear_acceleration.y = accel.y();
    imu_msg.linear_acceleration.z = accel.z();
    
    // Get angular velocity
    imu::Vector<3> gyro = bno.getVector(Adafruit_BNO055::VECTOR_GYROSCOPE);
    imu_msg.angular_velocity.x = gyro.x();
    imu_msg.angular_velocity.y = gyro.y();
    imu_msg.angular_velocity.z = gyro.z();
    
    // Publish IMU
    rcl_publish(&imu_publisher, &imu_msg, NULL);
    
    // Publish mock pressure (simulate variation)
    mock_pressure = 101325.0 + random(-100, 100);
    pressure_msg.data = mock_pressure;
    rcl_publish(&pressure_publisher, &pressure_msg, NULL);
    
    // Publish mock battery voltage (slowly decreasing)
    mock_battery_voltage -= 0.0001;
    if (mock_battery_voltage < 21.0) mock_battery_voltage = 24.0;
    voltage_msg.data = mock_battery_voltage;
    rcl_publish(&voltage_publisher, &voltage_msg, NULL);
    
    // Publish mock battery current (simulate variation)
    mock_battery_current = 1.5 + random(-50, 50) / 100.0;
    current_msg.data = mock_battery_current;
    rcl_publish(&current_publisher, &current_msg, NULL);
    
    // Blink LED to show publishing
    digitalWrite(LED_PIN, !digitalRead(LED_PIN));
  }
}
```

---

## PART 3: Flash ESP32

### Using PlatformIO:
```bash
# Build
pio run

# Upload
pio run --target upload

# Monitor
pio device monitor
```

### Using Arduino IDE:
1. Install micro-ROS library
2. Install BNO055 library
3. Copy code to Arduino IDE
4. Select ESP32 board
5. Upload

---

## PART 4: Connect ESP32 to Raspberry Pi

### Physical Connection:
- **ESP32 USB** → **Raspberry Pi USB port**

### On Raspberry Pi:

**Check ESP32 is detected**:
```bash
ls /dev/ttyUSB*
# Should show /dev/ttyUSB0 or similar
```

**Start micro-ROS agent**:
```bash
source /opt/ros/jazzy/setup.bash
source ~/microros_ws/install/setup.bash

ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0 -b 115200
```

Should see:
```
[INFO] [micro_ros_agent]: Serial port /dev/ttyUSB0 opened
[INFO] [micro_ros_agent]: Connected to client
```

---

## PART 5: Test Complete System

### Terminal 1: micro-ROS Agent
```bash
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0 -b 115200
```

### Terminal 2: Hardware Interface Node
```bash
ros2 run pi_bridge hardware_interface_node
```

### Terminal 3: Telemetry Node
```bash
ros2 run pi_bridge telemetry_node
```

### Terminal 4: API Server
```bash
cd ~/pi_bridge
python3 api_server.py
```

### Terminal 5: Check Topics
```bash
ros2 topic list

# Should see:
# /imu/data
# /pressure
# /battery_voltage
# /battery_current
# /motor_control
# /servo_control
# /relay_control
```

### Test Data Flow:
```bash
# Watch IMU data from ESP32
ros2 topic echo /imu/data

# Watch battery voltage
ros2 topic echo /battery_voltage

# Send motor command
ros2 topic pub /motor_control std_msgs/String "{data: '100:1,50:0'}" --once
```

Check ESP32 serial monitor - should see "Motor command: 100:1,50:0"

---

## PART 6: Test with Laptop App

### On Laptop:
1. Open control app
2. Connect to Pi (192.168.29.171)
3. Go to **Telemetry** tab
4. Should see **real IMU data** from BNO055!
5. Should see **mock battery data**
6. Try movement buttons - ESP32 should receive commands

---

## PART 7: Wiring BNO055 to ESP32

```
BNO055          ESP32
------          -----
VIN     →       3.3V
GND     →       GND
SDA     →       GPIO 21 (SDA)
SCL     →       GPIO 22 (SCL)
```

---

## Expected Behavior

### ESP32 Serial Monitor:
```
Initializing BNO055...
BNO055 initialized!
Connecting to micro-ROS agent...
ESP32 micro-ROS node ready!
Motor command: 100:1,50:0
Servo command: J1A_S1:45,J1A_S2:-45
Relay command: 1
```

### Laptop App:
- **Telemetry tab**: Real IMU data updating
- **Diagnostics tab**: Battery voltage/current updating
- **Dashboard**: Commands sent when buttons clicked
- **All features working!**

---

## Troubleshooting

### ESP32 not connecting to agent
```bash
# Check USB connection
ls /dev/ttyUSB*

# Try different baud rate
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0 -b 115200

# Check ESP32 serial monitor for errors
```

### BNO055 not detected
```bash
# Check I2C connection
# On ESP32, run I2C scanner sketch first
# Verify address is 0x28 or 0x29
```

### No data in laptop app
```bash
# Check all nodes are running
ros2 node list

# Check topics have data
ros2 topic echo /imu/data

# Check API server is streaming
curl http://192.168.29.171:8000/health
```

---

## Simplified Version (No BNO055)

If BNO055 isn't working, use **pure mock data**:

Replace BNO055 code with:
```cpp
// Mock IMU data
imu_msg.orientation.w = 1.0;
imu_msg.orientation.x = 0.0;
imu_msg.orientation.y = 0.0;
imu_msg.orientation.z = 0.0;

imu_msg.linear_acceleration.x = random(-10, 10) / 10.0;
imu_msg.linear_acceleration.y = random(-10, 10) / 10.0;
imu_msg.linear_acceleration.z = 9.8;

imu_msg.angular_velocity.x = random(-5, 5) / 10.0;
imu_msg.angular_velocity.y = random(-5, 5) / 10.0;
imu_msg.angular_velocity.z = random(-5, 5) / 10.0;
```

---

## Summary

**What This Tests**:
- ✅ ESP32 → micro-ROS → Pi communication
- ✅ Real BNO055 IMU data
- ✅ Mock battery/pressure data
- ✅ Command flow: Laptop → Pi → ESP32
- ✅ Telemetry flow: ESP32 → Pi → Laptop
- ✅ Complete system integration

**This proves your entire software stack works!**

Once you get Teensy and full hardware, just replace ESP32 with Teensy firmware and everything will work the same way.

---

**Next**: Flash ESP32 and test the complete system! 🚀
