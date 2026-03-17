# Arduino Uno Serial Communication Setup

Use Arduino Uno with BNO055 to test the complete system via simple serial communication.

---

## Hardware You Have

- **Arduino Uno**
- **BNO055** IMU sensor
- **Connection**: I2C (A4=SDA, A5=SCL)

---

## PART 1: Arduino Uno Code

### Install Libraries in Arduino IDE:
1. **Adafruit BNO055** library
2. **Adafruit Unified Sensor** library

### Arduino Code (`arduino_test_node.ino`):

```cpp
#include <Wire.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_BNO055.h>
#include <utility/imumaths.h>

// BNO055 sensor
Adafruit_BNO055 bno = Adafruit_BNO055(55, 0x28);

// Timing
unsigned long lastSensorRead = 0;
unsigned long lastHeartbeat = 0;
const unsigned long SENSOR_INTERVAL = 50;  // 20 Hz
const unsigned long HEARTBEAT_INTERVAL = 1000;  // 1 Hz

// Mock data
float mockBatteryVoltage = 24.0;
float mockBatteryCurrent = 1.5;
float mockPressure = 101325.0;
int mockEncoderLeft = 0;
int mockEncoderRight = 0;

// LED for status
#define LED_PIN 13

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  
  // Initialize I2C
  Wire.begin();
  
  // Initialize BNO055
  Serial.println("INIT: Starting BNO055...");
  if (!bno.begin()) {
    Serial.println("ERROR: No BNO055 detected!");
    // Continue with mock data
  } else {
    Serial.println("INFO: BNO055 initialized successfully");
    bno.setExtCrystalUse(true);
    delay(1000);
  }
  
  Serial.println("INFO: Arduino test node ready");
  digitalWrite(LED_PIN, HIGH);
  delay(500);
  digitalWrite(LED_PIN, LOW);
}

void loop() {
  // Handle incoming commands
  handleSerialCommands();
  
  // Publish sensor data
  if (millis() - lastSensorRead >= SENSOR_INTERVAL) {
    lastSensorRead = millis();
    publishSensorData();
  }
  
  // Heartbeat
  if (millis() - lastHeartbeat >= HEARTBEAT_INTERVAL) {
    lastHeartbeat = millis();
    Serial.println("HEARTBEAT: Arduino alive");
    digitalWrite(LED_PIN, !digitalRead(LED_PIN));
  }
}

void handleSerialCommands() {
  if (Serial.available()) {
    String command = Serial.readStringUntil('\n');
    command.trim();
    
    if (command.startsWith("MOTOR:")) {
      // Format: MOTOR:PWM1:DIR1,PWM2:DIR2
      String motorData = command.substring(6);
      Serial.println("CMD_RECEIVED: Motor - " + motorData);
      
      // Parse motor command
      int comma = motorData.indexOf(',');
      if (comma > 0) {
        String ch1 = motorData.substring(0, comma);
        String ch2 = motorData.substring(comma + 1);
        
        int colon1 = ch1.indexOf(':');
        int colon2 = ch2.indexOf(':');
        
        if (colon1 > 0 && colon2 > 0) {
          int pwm1 = ch1.substring(0, colon1).toInt();
          int dir1 = ch1.substring(colon1 + 1).toInt();
          int pwm2 = ch2.substring(0, colon2).toInt();
          int dir2 = ch2.substring(colon2 + 1).toInt();
          
          Serial.println("MOTOR_PARSED: CH1=" + String(pwm1) + ":" + String(dir1) + 
                        " CH2=" + String(pwm2) + ":" + String(dir2));
          
          // Here you would control actual motors
          // analogWrite(MOTOR1_PWM, pwm1);
          // digitalWrite(MOTOR1_DIR, dir1);
          // analogWrite(MOTOR2_PWM, pwm2);
          // digitalWrite(MOTOR2_DIR, dir2);
        }
      }
    }
    else if (command.startsWith("SERVO:")) {
      // Format: SERVO:J1A_S1:45,J1A_S2:-45
      String servoData = command.substring(6);
      Serial.println("CMD_RECEIVED: Servo - " + servoData);
      
      // Parse servo commands (multiple servos separated by commas)
      int startPos = 0;
      while (startPos < servoData.length()) {
        int commaPos = servoData.indexOf(',', startPos);
        if (commaPos == -1) commaPos = servoData.length();
        
        String servoCmd = servoData.substring(startPos, commaPos);
        int colonPos = servoCmd.indexOf(':');
        
        if (colonPos > 0) {
          String servoName = servoCmd.substring(0, colonPos);
          int angle = servoCmd.substring(colonPos + 1).toInt();
          
          Serial.println("SERVO_PARSED: " + servoName + " = " + String(angle) + "°");
          
          // Here you would control actual servos
          // servo.write(angle);
        }
        
        startPos = commaPos + 1;
      }
    }
    else if (command.startsWith("CAMERA:")) {
      // Format: CAMERA:OPEN or CAMERA:CLOSE
      String cameraCmd = command.substring(7);
      Serial.println("CMD_RECEIVED: Camera - " + cameraCmd);
      
      if (cameraCmd == "OPEN") {
        Serial.println("CAMERA_SEQ: Starting OPEN sequence");
        // Simulate camera open sequence
        Serial.println("CAMERA_SEQ: S2->90, S1->90, S3->120, S2->150, S3->50, S2->170");
      } else if (cameraCmd == "CLOSE") {
        Serial.println("CAMERA_SEQ: Starting CLOSE sequence");
        // Simulate camera close sequence
        Serial.println("CAMERA_SEQ: S3->90, S2->130, S3->120, S2->85, S3->150, S1->180, S2->115");
      }
    }
    else if (command.startsWith("LIGHTS:")) {
      // Format: LIGHTS:ON or LIGHTS:OFF
      String lightsCmd = command.substring(7);
      Serial.println("CMD_RECEIVED: Lights - " + lightsCmd);
      
      if (lightsCmd == "ON") {
        Serial.println("LIGHTS: Turned ON");
        // digitalWrite(RELAY_PIN, HIGH);
      } else if (lightsCmd == "OFF") {
        Serial.println("LIGHTS: Turned OFF");
        // digitalWrite(RELAY_PIN, LOW);
      }
    }
    else if (command.startsWith("MODE:")) {
      // Format: MODE:MANUAL or MODE:AUTONOMOUS
      String modeCmd = command.substring(5);
      Serial.println("CMD_RECEIVED: Mode - " + modeCmd);
      Serial.println("MODE_SET: " + modeCmd);
    }
    else {
      Serial.println("CMD_UNKNOWN: " + command);
    }
  }
}

void publishSensorData() {
  // Read BNO055 IMU
  sensors_event_t event;
  imu::Vector<3> euler;
  imu::Vector<3> accel;
  imu::Vector<3> gyro;
  
  bool bnoOk = bno.getEvent(&event);
  if (bnoOk) {
    euler = bno.getVector(Adafruit_BNO055::VECTOR_EULER);
    accel = bno.getVector(Adafruit_BNO055::VECTOR_ACCELEROMETER);
    gyro = bno.getVector(Adafruit_BNO055::VECTOR_GYROSCOPE);
  } else {
    // Use mock data if BNO055 not available
    euler.x() = random(-180, 180);  // Yaw
    euler.y() = random(-90, 90);    // Pitch
    euler.z() = random(-180, 180);  // Roll
    accel.x() = random(-10, 10) / 10.0;
    accel.y() = random(-10, 10) / 10.0;
    accel.z() = 9.8 + random(-5, 5) / 10.0;
    gyro.x() = random(-5, 5) / 10.0;
    gyro.y() = random(-5, 5) / 10.0;
    gyro.z() = random(-5, 5) / 10.0;
  }
  
  // Update mock data with some variation
  mockBatteryVoltage -= 0.001;
  if (mockBatteryVoltage < 21.0) mockBatteryVoltage = 24.0;
  
  mockBatteryCurrent = 1.5 + random(-50, 50) / 100.0;
  mockPressure = 101325.0 + random(-100, 100);
  
  mockEncoderLeft += random(-5, 5);
  mockEncoderRight += random(-5, 5);
  
  // Publish IMU data
  Serial.print("IMU:");
  Serial.print(euler.z()); Serial.print(",");  // Roll
  Serial.print(euler.y()); Serial.print(",");  // Pitch
  Serial.print(euler.x()); Serial.print(",");  // Yaw
  Serial.print(accel.x()); Serial.print(",");  // Accel X
  Serial.print(accel.y()); Serial.print(",");  // Accel Y
  Serial.print(accel.z()); Serial.print(",");  // Accel Z
  Serial.print(gyro.x()); Serial.print(",");   // Gyro X
  Serial.print(gyro.y()); Serial.print(",");   // Gyro Y
  Serial.println(gyro.z());                    // Gyro Z
  
  // Publish other sensors
  Serial.println("BATTERY_VOLTAGE:" + String(mockBatteryVoltage, 2));
  Serial.println("BATTERY_CURRENT:" + String(mockBatteryCurrent, 2));
  Serial.println("PRESSURE:" + String(mockPressure, 0));
  Serial.println("ENCODER_LEFT:" + String(mockEncoderLeft));
  Serial.println("ENCODER_RIGHT:" + String(mockEncoderRight));
}
```

---

## PART 2: Wiring Arduino Uno to BNO055

```
BNO055          Arduino Uno
------          -----------
VIN     →       5V
GND     →       GND
SDA     →       A4 (SDA)
SCL     →       A5 (SCL)
```

---

## PART 3: Create Serial Bridge on Raspberry Pi

Create file: `~/pi_bridge/serial_bridge_node.py`

```python
#!/usr/bin/env python3
"""
Serial Bridge Node
Converts between Arduino serial and ROS2 topics
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import Imu
from std_msgs.msg import String, Float32, Bool
import serial
import threading
import time
import json

class SerialBridgeNode(Node):
    def __init__(self):
        super().__init__('serial_bridge_node')
        
        # Serial connection to Arduino
        try:
            self.arduino = serial.Serial('/dev/ttyACM0', 115200, timeout=1)
            time.sleep(2)  # Wait for Arduino to reset
            self.get_logger().info('Connected to Arduino on /dev/ttyACM0')
        except Exception as e:
            self.get_logger().error(f'Failed to connect to Arduino: {e}')
            return
        
        # Publishers (Arduino -> ROS2)
        self.imu_pub = self.create_publisher(Imu, '/imu/data', 10)
        self.voltage_pub = self.create_publisher(Float32, '/battery_voltage', 10)
        self.current_pub = self.create_publisher(Float32, '/battery_current', 10)
        self.pressure_pub = self.create_publisher(Float32, '/pressure', 10)
        
        # Subscribers (ROS2 -> Arduino)
        self.motor_sub = self.create_subscription(
            String, '/motor_control', self.motor_callback, 10)
        self.servo_sub = self.create_subscription(
            String, '/servo_control', self.servo_callback, 10)
        self.relay_sub = self.create_subscription(
            Bool, '/relay_control', self.relay_callback, 10)
        
        # Start serial reading thread
        self.serial_thread = threading.Thread(target=self.read_serial, daemon=True)
        self.serial_thread.start()
        
        self.get_logger().info('Serial Bridge Node started')
    
    def motor_callback(self, msg):
        """Send motor command to Arduino"""
        command = f"MOTOR:{msg.data}\n"
        self.arduino.write(command.encode())
        self.get_logger().info(f'Sent to Arduino: {command.strip()}')
    
    def servo_callback(self, msg):
        """Send servo command to Arduino"""
        command = f"SERVO:{msg.data}\n"
        self.arduino.write(command.encode())
        self.get_logger().info(f'Sent to Arduino: {command.strip()}')
    
    def relay_callback(self, msg):
        """Send relay command to Arduino"""
        state = "ON" if msg.data else "OFF"
        command = f"LIGHTS:{state}\n"
        self.arduino.write(command.encode())
        self.get_logger().info(f'Sent to Arduino: {command.strip()}')
    
    def read_serial(self):
        """Read data from Arduino serial"""
        while rclpy.ok():
            try:
                if self.arduino.in_waiting > 0:
                    line = self.arduino.readline().decode().strip()
                    if line:
                        self.parse_arduino_data(line)
            except Exception as e:
                self.get_logger().error(f'Serial read error: {e}')
                time.sleep(0.1)
    
    def parse_arduino_data(self, line):
        """Parse data from Arduino"""
        try:
            if line.startswith("IMU:"):
                # Parse IMU data: roll,pitch,yaw,ax,ay,az,gx,gy,gz
                data = line[4:].split(',')
                if len(data) >= 9:
                    imu_msg = Imu()
                    imu_msg.header.stamp = self.get_clock().now().to_msg()
                    imu_msg.header.frame_id = "imu_link"
                    
                    # Convert euler to quaternion (simplified)
                    roll = float(data[0]) * 3.14159 / 180.0
                    pitch = float(data[1]) * 3.14159 / 180.0
                    yaw = float(data[2]) * 3.14159 / 180.0
                    
                    # Simple euler to quaternion conversion
                    cy = math.cos(yaw * 0.5)
                    sy = math.sin(yaw * 0.5)
                    cp = math.cos(pitch * 0.5)
                    sp = math.sin(pitch * 0.5)
                    cr = math.cos(roll * 0.5)
                    sr = math.sin(roll * 0.5)
                    
                    imu_msg.orientation.w = cy * cp * cr + sy * sp * sr
                    imu_msg.orientation.x = cy * cp * sr - sy * sp * cr
                    imu_msg.orientation.y = sy * cp * sr + cy * sp * cr
                    imu_msg.orientation.z = sy * cp * cr - cy * sp * sr
                    
                    # Linear acceleration
                    imu_msg.linear_acceleration.x = float(data[3])
                    imu_msg.linear_acceleration.y = float(data[4])
                    imu_msg.linear_acceleration.z = float(data[5])
                    
                    # Angular velocity
                    imu_msg.angular_velocity.x = float(data[6])
                    imu_msg.angular_velocity.y = float(data[7])
                    imu_msg.angular_velocity.z = float(data[8])
                    
                    self.imu_pub.publish(imu_msg)
            
            elif line.startswith("BATTERY_VOLTAGE:"):
                voltage = float(line.split(':')[1])
                msg = Float32()
                msg.data = voltage
                self.voltage_pub.publish(msg)
            
            elif line.startswith("BATTERY_CURRENT:"):
                current = float(line.split(':')[1])
                msg = Float32()
                msg.data = current
                self.current_pub.publish(msg)
            
            elif line.startswith("PRESSURE:"):
                pressure = float(line.split(':')[1])
                msg = Float32()
                msg.data = pressure
                self.pressure_pub.publish(msg)
            
            elif line.startswith("CMD_RECEIVED:") or line.startswith("INFO:") or line.startswith("HEARTBEAT:"):
                self.get_logger().info(f'Arduino: {line}')
            
        except Exception as e:
            self.get_logger().error(f'Parse error: {e} - Line: {line}')

def main(args=None):
    import math  # Import math for quaternion conversion
    
    rclpy.init(args=args)
    node = SerialBridgeNode()
    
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

## PART 4: Update ROS2 Package

### Add to setup.py:
```python
entry_points={
    'console_scripts': [
        'hardware_interface_node = pi_bridge.hardware_interface_node:main',
        'telemetry_node = pi_bridge.telemetry_node:main',
        'serial_bridge_node = pi_bridge.serial_bridge_node:main',
    ],
},
```

### Build:
```bash
cd ~/pi_bridge/ros2_ws
colcon build --symlink-install
source install/setup.bash
```

---

## PART 5: Test Complete System

### Terminal 1: Serial Bridge (replaces micro-ROS agent)
```bash
ros2 run pi_bridge serial_bridge_node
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
ros2 topic echo /imu/data
ros2 topic echo /battery_voltage
```

---

## PART 6: Test with Laptop App

1. **Open laptop control app**
2. **Connect to Pi** (should already be connected)
3. **Go to Telemetry tab** - should see real BNO055 data!
4. **Try movement buttons** - Arduino should receive commands
5. **Try camera/lights buttons** - Arduino should log commands

---

## Expected Serial Output from Arduino

```
INIT: Starting BNO055...
INFO: BNO055 initialized successfully
INFO: Arduino test node ready
HEARTBEAT: Arduino alive
IMU:-1.25,2.34,45.67,0.12,-0.05,9.78,0.01,-0.02,0.03
BATTERY_VOLTAGE:23.95
BATTERY_CURRENT:1.52
PRESSURE:101298
CMD_RECEIVED: Motor - 127:1,0:0
MOTOR_PARSED: CH1=127:1 CH2=0:0
CMD_RECEIVED: Servo - J1A_S1:45,J1A_S2:-45
SERVO_PARSED: J1A_S1 = 45°
SERVO_PARSED: J1A_S2 = -45°
CMD_RECEIVED: Camera - OPEN
CAMERA_SEQ: Starting OPEN sequence
```

---

## Troubleshooting

### Arduino not detected on Pi
```bash
# Check USB connection
ls /dev/ttyACM*
ls /dev/ttyUSB*

# Try different port in serial_bridge_node.py
# Change '/dev/ttyACM0' to '/dev/ttyUSB0'
```

### BNO055 not working
- Check wiring (A4=SDA, A5=SCL)
- Try I2C scanner sketch first
- Code will use mock data if BNO055 fails

### No data in laptop app
```bash
# Check serial bridge is running
ros2 node list

# Check Arduino serial monitor
# Should see IMU data being printed

# Check topics
ros2 topic echo /imu/data
```

---

## Summary

**This setup gives you**:
- ✅ Real BNO055 IMU data in laptop app
- ✅ Mock battery/pressure data
- ✅ Command flow: Laptop → Pi → Arduino
- ✅ Simple serial communication (no micro-ROS complexity)
- ✅ Complete system test

**Much simpler than micro-ROS and proves everything works!**

Upload the Arduino code, start the Pi nodes, and test! 🚀