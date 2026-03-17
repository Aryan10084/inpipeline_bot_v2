# ESP32 micro-ROS with Arduino IDE

Simple setup for ESP32 with micro-ROS using Arduino IDE (no PlatformIO needed).

---

## Step 1: Setup Arduino IDE for ESP32

### Install ESP32 Board Support:
1. **Open Arduino IDE**
2. **File → Preferences**
3. **Additional Board Manager URLs**, add:
   ```
   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
   ```
4. **Tools → Board → Board Manager**
5. **Search "esp32"**
6. **Install "esp32 by Espressif Systems" version 2.0.2** (important!)

### Install micro-ROS Library:
1. **Tools → Manage Libraries**
2. **Search "micro_ros_arduino"**
3. **Install latest version**

### Install BNO055 Libraries:
1. **Search "Adafruit BNO055"**
2. **Install "Adafruit BNO055"**
3. **Install "Adafruit Unified Sensor"**

---

## Step 2: ESP32 Arduino Code

Create new sketch: `esp32_microros_test.ino`

```cpp
#include <micro_ros_arduino.h>
#include <stdio.h>
#include <rcl/rcl.h>
#include <rcl/error_handling.h>
#include <rclc/rclc.h>
#include <rclc/executor.h>
#include <std_msgs/msg/string.h>
#include <std_msgs/msg/float32.h>
#include <sensor_msgs/msg/imu.h>
#include <Wire.h>
#include <Adafruit_BNO055.h>

// =====================================================
// ========== CUSTOM SERIAL TRANSPORT FOR ESP32 =========
// =====================================================

extern "C" bool esp32_serial_open(struct uxrCustomTransport * transport)
{
  Serial.begin(115200);
  return true;
}

extern "C" bool esp32_serial_close(struct uxrCustomTransport * transport)
{
  Serial.end();
  return true;
}

extern "C" size_t esp32_serial_write(struct uxrCustomTransport* transport,
                                     const uint8_t * buf,
                                     size_t len,
                                     uint8_t * err)
{
  return Serial.write(buf, len);
}

extern "C" size_t esp32_serial_read(struct uxrCustomTransport* transport,
                                    uint8_t* buf,
                                    size_t len,
                                    int timeout,
                                    uint8_t* err)
{
  unsigned long start = millis();
  size_t count = 0;

  while ((millis() - start) < (unsigned long)timeout)
  {
    if (Serial.available())
    {
      buf[count++] = Serial.read();
      if (count >= len)
        break;
    }
  }

  return count;
}

// ================= END OF SERIAL TRANSPORT ===============


// micro-ROS objects
rcl_node_t node;
rcl_allocator_t allocator;
rclc_support_t support;
rclc_executor_t executor;

// Publishers
rcl_publisher_t imu_publisher;
rcl_publisher_t pressure_publisher;
rcl_publisher_t voltage_publisher;
rcl_publisher_t current_publisher;

// Subscribers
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

// IMU
Adafruit_BNO055 bno = Adafruit_BNO055(55, 0x28);

// Timing
unsigned long last_publish = 0;
const unsigned long PUBLISH_INTERVAL = 50;

// Mock data
float mock_battery_voltage = 24.0;
float mock_battery_current = 1.5;
float mock_pressure = 101325.0;

#define LED_PIN 2

// Error handling
#define RCCHECK(fn) { rcl_ret_t temp_rc = fn; if((temp_rc != RCL_RET_OK)){error_loop();}}
#define RCSOFTCHECK(fn) { rcl_ret_t temp_rc = fn; if((temp_rc != RCL_RET_OK)){}}

void error_loop(){
  while(1){
    digitalWrite(LED_PIN, !digitalRead(LED_PIN));
    delay(100);
  }
}

// ------------ CALLBACKS -------------
void motor_callback(const void *msgin) {
  const std_msgs__msg__String *msg = (const std_msgs__msg__String *)msgin;
  Serial.print("Motor command: ");
  Serial.println(msg->data.data);
}

void servo_callback(const void *msgin) {
  const std_msgs__msg__String *msg = (const std_msgs__msg__String *)msgin;
  Serial.print("Servo command: ");
  Serial.println(msg->data.data);
}

void relay_callback(const void *msgin) {
  const std_msgs__msg__String *msg = (const std_msgs__msg__String *)msgin;
  Serial.print("Relay command: ");
  Serial.println(msg->data.data);
}


// ====================== SETUP ============================
void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);

  Wire.begin(21, 22);

  Serial.println("Initializing BNO055...");
  if (!bno.begin()) {
    Serial.println("No BNO055 detected! Using mock data.");
  } else {
    Serial.println("BNO055 initialized!");
    bno.setExtCrystalUse(true);
  }

  // ----------- USE CUSTOM SERIAL TRANSPORT -------------
  rmw_uros_set_custom_transport(
    true,
    NULL,
    esp32_serial_open,
    esp32_serial_close,
    esp32_serial_write,
    esp32_serial_read
  );
  // ------------------------------------------------------

  delay(2000);

  allocator = rcl_get_default_allocator();
  RCCHECK(rclc_support_init(&support, 0, NULL, &allocator));
  RCCHECK(rclc_node_init_default(&node, "esp32_test_node", "", &support));

  // Publishers
  RCCHECK(rclc_publisher_init_default(
    &imu_publisher, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(sensor_msgs, msg, Imu),
    "/imu/data"));

  RCCHECK(rclc_publisher_init_default(
    &pressure_publisher, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Float32),
    "/pressure"));

  RCCHECK(rclc_publisher_init_default(
    &voltage_publisher, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Float32),
    "/battery_voltage"));

  RCCHECK(rclc_publisher_init_default(
    &current_publisher, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Float32),
    "/battery_current"));

  // Subscribers
  RCCHECK(rclc_subscription_init_default(
    &motor_subscriber, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, String),
    "/motor_control"));

  RCCHECK(rclc_subscription_init_default(
    &servo_subscriber, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, String),
    "/servo_control"));

  RCCHECK(rclc_subscription_init_default(
    &relay_subscriber, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, String),
    "/relay_control"));

  // Executor
  RCCHECK(rclc_executor_init(&executor, &support.context, 3, &allocator));
  RCCHECK(rclc_executor_add_subscription(&executor, &motor_subscriber, &motor_msg, &motor_callback, ON_NEW_DATA));
  RCCHECK(rclc_executor_add_subscription(&executor, &servo_subscriber, &servo_msg, &servo_callback, ON_NEW_DATA));
  RCCHECK(rclc_executor_add_subscription(&executor, &relay_subscriber, &relay_msg, &relay_callback, ON_NEW_DATA));

  // Allocate strings
  motor_msg.data.data = (char*)malloc(100);
  motor_msg.data.capacity = 100;
  servo_msg.data.data = (char*)malloc(100);
  servo_msg.data.capacity = 100;
  relay_msg.data.data = (char*)malloc(100);
  relay_msg.data.capacity = 100;

  imu_msg.header.frame_id.data = (char*)malloc(20);
  imu_msg.header.frame_id.capacity = 20;
  strcpy(imu_msg.header.frame_id.data, "imu_link");
  imu_msg.header.frame_id.size = strlen(imu_msg.header.frame_id.data);

  Serial.println("ESP32 micro-ROS node ready!");
}


// ======================== LOOP ============================
void loop() {
  RCSOFTCHECK(rclc_executor_spin_some(&executor, RCL_MS_TO_NS(10)));

  if (millis() - last_publish >= PUBLISH_INTERVAL) {
    last_publish = millis();

    imu_msg.header.stamp.sec = millis() / 1000;
    imu_msg.header.stamp.nanosec = (millis() % 1000) * 1000000;

    sensors_event_t event;
    bool ok = bno.getEvent(&event);

    if (ok) {
      // Convert Euler angles to quaternion (simplified)
      float roll = event.orientation.x * PI / 180.0;
      float pitch = event.orientation.y * PI / 180.0;
      float yaw = event.orientation.z * PI / 180.0;
      
      // Simple Euler to quaternion conversion
      float cy = cos(yaw * 0.5);
      float sy = sin(yaw * 0.5);
      float cp = cos(pitch * 0.5);
      float sp = sin(pitch * 0.5);
      float cr = cos(roll * 0.5);
      float sr = sin(roll * 0.5);

      imu_msg.orientation.w = cr * cp * cy + sr * sp * sy;
      imu_msg.orientation.x = sr * cp * cy - cr * sp * sy;
      imu_msg.orientation.y = cr * sp * cy + sr * cp * sy;
      imu_msg.orientation.z = cr * cp * sy - sr * sp * cy;
    } else {
      // Fallback to identity quaternion
      imu_msg.orientation.w = 1;
      imu_msg.orientation.x = 0;
      imu_msg.orientation.y = 0;
      imu_msg.orientation.z = 0;
    }

    RCSOFTCHECK(rcl_publish(&imu_publisher, &imu_msg, NULL));

    mock_pressure = 101325 + random(-100, 100);
    pressure_msg.data = mock_pressure;
    RCSOFTCHECK(rcl_publish(&pressure_publisher, &pressure_msg, NULL));

    mock_battery_voltage -= 0.001;
    if (mock_battery_voltage < 20) mock_battery_voltage = 24;
    voltage_msg.data = mock_battery_voltage;
    RCSOFTCHECK(rcl_publish(&voltage_publisher, &voltage_msg, NULL));

    mock_battery_current = 1.5 + random(-50, 50) / 100.0;
    current_msg.data = mock_battery_current;
    RCSOFTCHECK(rcl_publish(&current_publisher, &current_msg, NULL));

    digitalWrite(LED_PIN, !digitalRead(LED_PIN));
  }
}

```

---

## Step 3: Configure Arduino IDE

1. **Select Board**: Tools → Board → ESP32 Arduino → ESP32 Dev Module
2. **Select Port**: Tools → Port → (your ESP32 port)
3. **Upload Speed**: Tools → Upload Speed → 921600
4. **CPU Frequency**: Tools → CPU Frequency → 240MHz
5. **Flash Size**: Tools → Flash Size → 4MB
6. **Partition Scheme**: Tools → Partition Scheme → Default 4MB

---

## Step 4: Wiring ESP32 to BNO055

```
BNO055          ESP32
------          -----
VIN     →       3.3V
GND     →       GND
SDA     →       GPIO 21
SCL     →       GPIO 22
```

---

## Step 5: Upload and Test

### Upload Code:
1. **Connect ESP32** to laptop via USB
2. **Compile**: Sketch → Verify/Compile
3. **Upload**: Sketch → Upload
4. **Open Serial Monitor**: Tools → Serial Monitor (115200 baud)

### Expected Serial Output:
```
Initializing BNO055...
BNO055 initialized!
ESP32 micro-ROS node ready!
```

---

## Step 6: Connect to Raspberry Pi

### Physical Connection:
- **ESP32 USB** → **Raspberry Pi USB port**

### On Raspberry Pi:
```bash
# Check ESP32 is detected
ls /dev/ttyUSB*
# Should show /dev/ttyUSB0

# Start micro-ROS agent
source /opt/ros/jazzy/setup.bash
source ~/microros_ws/install/setup.bash
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0 -b 115200
```

Should see:
```
[INFO] [micro_ros_agent]: Serial port opened
[INFO] [micro_ros_agent]: Connected to client
```

### Check Topics:
```bash
ros2 topic list
# Should see:
# /imu/data
# /pressure
# /battery_voltage
# /battery_current
```

### Test Data:
```bash
ros2 topic echo /imu/data
# Should see real BNO055 data!

# Send command
ros2 topic pub /motor_control std_msgs/String "{data: '100:1,50:0'}" --once
```

Check ESP32 serial monitor - should see "Motor command: 100:1,50:0"

---

## Step 7: Complete System Test

### Start All Services on Pi:

**Terminal 1: micro-ROS Agent**
```bash
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0 -b 115200
```

**Terminal 2: Hardware Interface**
```bash
ros2 run pi_bridge hardware_interface_node
```

**Terminal 3: Telemetry**
```bash
ros2 run pi_bridge telemetry_node
```

**Terminal 4: API Server**
```bash
cd ~/pi_bridge
python3 api_server.py
```

### Test with Laptop:
1. Open control app
2. Connect to Pi
3. **Telemetry tab** → Real BNO055 data!
4. **Dashboard** → Commands sent to ESP32
5. **All working!**

---

## Troubleshooting

### ESP32 not detected on Pi:
```bash
# Check different USB ports
ls /dev/ttyUSB*
ls /dev/ttyACM*

# Try different baud rate
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0 -b 115200
```

### Compilation errors:
- Make sure ESP32 board version is **2.0.2**
- Install all required libraries
- Check board selection (ESP32 Dev Module)

### micro-ROS connection fails:
- Check ESP32 serial monitor for errors
- Try restarting micro-ROS agent
- Check USB cable quality

### BNO055 not working:
- Check I2C wiring (GPIO 21=SDA, GPIO 22=SCL)
- Code will use mock data if sensor fails
- Try I2C scanner sketch first

---

## Summary

**ESP32 with Arduino IDE micro-ROS:**
- ✅ Uses Arduino IDE (familiar)
- ✅ ESP32 board version 2.0.2 (compatible)
- ✅ Real BNO055 integration
- ✅ Full micro-ROS functionality
- ✅ Tests complete system

**This proves your software stack works with real micro-ROS!** 🚀

Upload the code and test the complete system!