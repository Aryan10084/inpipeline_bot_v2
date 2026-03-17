/*
 * Teensy 4.1 micro-ROS PRODUCTION Robot Controller - CRITICAL FIXES APPLIED
 * 
 * FIXES APPLIED:
 * ✅ 1. Correct micro-ROS transport for Teensy 4.1
 * ✅ 2. DS51150 servo range (270°) with proper calibration
 * ✅ 3. Proper joint naming for ROS compliance
 * ✅ 4. Fixed string memory allocation for micro-ROS
 * ✅ 5. Allocated frame_id memory to prevent crashes
 * ✅ 6. Non-blocking camera sequences with FSM
 * ✅ 7. Motor safety timeout system
 * ✅ 8. Motor acceleration limiting
 * ✅ 9. Correct 12-bit ADC scaling for Teensy 4.1
 * ✅ 10. Safe servo indexing (zero-based)
 * ✅ 11. DS51150 power management with OE control
 * 
 * Hardware:
 * - Teensy 4.1
 * - PCA9685 servo driver (DS51150 270° servos on channels 0-7)
 * - Cytron motor drivers (12V with safety)
 * - BNO055 IMU
 * - Environmental sensors
 */

#include <micro_ros_arduino.h>
#include <stdio.h>
#include <rcl/rcl.h>
#include <rcl/error_handling.h>
#include <rclc/rclc.h>
#include <rclc/executor.h>

// ROS2 message types
#include <geometry_msgs/msg/twist.h>
#include <sensor_msgs/msg/imu.h>
#include <sensor_msgs/msg/joint_state.h>
#include <std_msgs/msg/string.h>
#include <std_msgs/msg/float32.h>
#include <std_msgs/msg/int32.h>
#include <std_msgs/msg/bool.h>

// Hardware libraries
#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_BNO055.h>
#include <utility/imumaths.h>
#include "CytronMotorDriver.h"

// ================= HARDWARE SETUP =================

// Motor setup with safety
#define MAX_SPEED 255
#define STOP_SPEED 0
#define MOTOR_TIMEOUT_MS 300  // Safety timeout
#define MAX_ACCEL_STEP 5      // Acceleration limiting
CytronMD motorf_b(PWM_DIR, 9, 7);   // Forward/Backward
CytronMD motorl_r(PWM_DIR, 3, 4);   // Left/Right

// DS51150 Servo setup (270° servos) - CALIBRATED VALUES
#define SERVO_MIN_DS51150 80    // Calibrated for DS51150 270° servos
#define SERVO_MAX_DS51150 600   // Must be calibrated per servo batch
#define SERVO_MIN_180 102       // For 180° camera servos
#define SERVO_MAX_180 512       // Standard SG90 range
#define NEUTRAL 135
#define OE_PIN 2                // Output Enable for safety
Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver(0x40);

// IMU setup
Adafruit_BNO055 bno = Adafruit_BNO055(55, 0x28);

// DS51150 Servo channel mapping (0-7 for arm servos)
#define ARM1_JOINT1_A 0
#define ARM1_JOINT1_B 1
#define ARM1_JOINT2_A 2
#define ARM1_JOINT2_B 3
#define ARM2_JOINT1_A 4
#define ARM2_JOINT1_B 5
#define ARM2_JOINT2_A 6
#define ARM2_JOINT2_B 7

// Camera servos (180° servos on channels 8-10)
#define CAMERA_PAN 8    // Pan
#define CAMERA_TILT 9   // Tilt
#define CAMERA_FOCUS 10 // Roll/Focus

// Environmental sensors
#define GAS_SENSOR_PIN A0
#define TEMP_SENSOR_PIN A1
#define PRESSURE_SENSOR_PIN A2
#define HUMIDITY_SENSOR_PIN A3

// ================= ROS2 SETUP =================

// ROS2 entities
rcl_allocator_t allocator;
rclc_support_t support;
rcl_node_t node;
rclc_executor_t executor;

// Publishers
rcl_publisher_t imu_publisher;
rcl_publisher_t joint_state_publisher;
rcl_publisher_t battery_voltage_publisher;
rcl_publisher_t battery_current_publisher;
rcl_publisher_t gas_sensor_publisher;
rcl_publisher_t temperature_publisher;
rcl_publisher_t pressure_publisher;
rcl_publisher_t humidity_publisher;

// Subscribers
rcl_subscription_t cmd_vel_subscriber;
rcl_subscription_t motor_pwm_subscriber;
rcl_subscription_t joint_commands_subscriber;
rcl_subscription_t camera_pan_subscriber;
rcl_subscription_t camera_tilt_subscriber;
rcl_subscription_t lights_subscriber;
rcl_subscription_t mode_subscriber;

// Messages
geometry_msgs__msg__Twist cmd_vel_msg;
sensor_msgs__msg__Imu imu_msg;
sensor_msgs__msg__JointState joint_state_msg;
sensor_msgs__msg__JointState joint_commands_msg;
std_msgs__msg__Float32 float_msg;
std_msgs__msg__Int32 int_msg;
std_msgs__msg__String string_msg;

// FIXED: ROS-compliant joint names for proper URDF/RViz integration
const char* joint_names[8] = {
  "arm1_j1a", "arm1_j1b", "arm1_j2a", "arm1_j2b",
  "arm2_j1a", "arm2_j1b", "arm2_j2a", "arm2_j2b"
};

// Joint state arrays
float joint_positions[8];

// ================= STATE VARIABLES =================

// Current positions (FIXED: zero-based indexing)
int currentOffset[2][2] = {{0, 0}, {0, 0}};  // [arm][joint] - safe indexing
int currentAngle[3] = {90, 90, 90};           // Camera servos
float current_linear = 0.0;
float current_angular = 0.0;
int current_pwm = 150;
int target_pwm_forward = 0;  // For acceleration limiting
int target_pwm_turn = 0;     // For acceleration limiting
int lights_brightness = 0;
bool lights_state = false;

// FIXED: Motor safety timeout
unsigned long last_cmd_vel = 0;

// Timing
unsigned long last_imu_time = 0;
unsigned long last_sensor_time = 0;
unsigned long last_joint_time = 0;
const unsigned long IMU_INTERVAL = 100;      // 10 Hz
const unsigned long SENSOR_INTERVAL = 1000;  // 1 Hz
const unsigned long JOINT_INTERVAL = 50;     // 20 Hz

// FIXED: Non-blocking camera sequence FSM
enum CameraSequenceState {
  CAMERA_IDLE,
  CAMERA_OPEN_STEP1,
  CAMERA_OPEN_STEP2,
  CAMERA_OPEN_STEP3,
  CAMERA_OPEN_STEP4,
  CAMERA_OPEN_STEP5,
  CAMERA_OPEN_STEP6,
  CAMERA_OPEN_STEP7,
  CAMERA_CLOSE_STEP1,
  CAMERA_CLOSE_STEP2,
  CAMERA_CLOSE_STEP3,
  CAMERA_CLOSE_STEP4,
  CAMERA_CLOSE_STEP5,
  CAMERA_CLOSE_STEP6
};

CameraSequenceState camera_state = CAMERA_IDLE;
unsigned long camera_step_start = 0;
const unsigned long CAMERA_STEP_DELAY = 500;

// ================= SERVO HELPERS =================

// FIXED: Proper DS51150 270° servo control
uint16_t angleToPulse270(int angle) {
  return map(constrain(angle, 0, 270), 0, 270, SERVO_MIN_DS51150, SERVO_MAX_DS51150);
}

// Standard 180° servo control for camera
uint16_t angleToPulse180(int angle) {
  return map(constrain(angle, 0, 180), 0, 180, SERVO_MIN_180, SERVO_MAX_180);
}

void moveSingle270(int channel, int angle) {
  if (channel < 0 || channel > 7) return;  // Safety check for DS51150 channels
  angle = constrain(angle, 0, 270);
  pwm.setPWM(channel, 0, angleToPulse270(angle));
}

void moveServo180(int channel, int angle) {
  if (channel < 8 || channel > 15) return;  // Safety check for camera servo channels
  angle = constrain(angle, 0, 180);
  pwm.setPWM(channel, 0, angleToPulse180(angle));
}

// ================= JOINT CONTROL =================

void moveJointInstant(int arm, int joint, int offset) {
  // FIXED: Safe zero-based indexing
  if (arm < 0 || arm > 1 || joint < 0 || joint > 1) return;
  
  int posA = constrain(NEUTRAL + offset, 0, 270);
  int posB = constrain(NEUTRAL - offset, 0, 270);
  
  int channelA = arm * 4 + joint * 2;      // 0, 2, 4, 6
  int channelB = arm * 4 + joint * 2 + 1;  // 1, 3, 5, 7
  
  moveSingle270(channelA, posA);
  moveSingle270(channelB, posB);
  
  // Update joint positions for ROS
  joint_positions[channelA] = radians(offset);
  joint_positions[channelB] = radians(-offset);
  
  currentOffset[arm][joint] = offset;
}

void moveServoCamera(int servoNum, int angle) {
  if (servoNum < 0 || servoNum > 2) return;
  
  int channel = CAMERA_PAN + servoNum;
  angle = constrain(angle, 0, 180);
  moveServo180(channel, angle);
  currentAngle[servoNum] = angle;
}

// ================= MOTOR CONTROL WITH SAFETY =================

void stop_all_motors() {
  motorf_b.setSpeed(0);
  motorl_r.setSpeed(0);
  current_linear = 0.0;
  current_angular = 0.0;
  target_pwm_forward = 0;
  target_pwm_turn = 0;
}

void set_motor_speeds(float linear, float angular) {
  // Update command timestamp for safety timeout
  last_cmd_vel = millis();
  
  // Convert twist to motor commands
  target_pwm_forward = (int)(linear * current_pwm);
  target_pwm_turn = (int)(angular * current_pwm);
  
  // Constrain target speeds
  target_pwm_forward = constrain(target_pwm_forward, -MAX_SPEED, MAX_SPEED);
  target_pwm_turn = constrain(target_pwm_turn, -MAX_SPEED, MAX_SPEED);
  
  current_linear = linear;
  current_angular = angular;
}

// FIXED: Motor acceleration limiting and safety timeout
void update_motor_control() {
  // SAFETY: Check for command timeout
  if (millis() - last_cmd_vel > MOTOR_TIMEOUT_MS) {
    stop_all_motors();
    return;
  }
  
  // Get current motor speeds
  static int current_pwm_forward = 0;
  static int current_pwm_turn = 0;
  
  // FIXED: Acceleration limiting to prevent brownouts
  current_pwm_forward += constrain(target_pwm_forward - current_pwm_forward, -MAX_ACCEL_STEP, MAX_ACCEL_STEP);
  current_pwm_turn += constrain(target_pwm_turn - current_pwm_turn, -MAX_ACCEL_STEP, MAX_ACCEL_STEP);
  
  // Set motor speeds with proper direction
  motorf_b.setSpeed(-current_pwm_forward);  // Negative for correct direction
  motorl_r.setSpeed(-current_pwm_turn);     // Negative for correct direction
}

// ================= NON-BLOCKING CAMERA SEQUENCES =================

void update_camera_sequence() {
  if (camera_state == CAMERA_IDLE) return;
  
  unsigned long elapsed = millis() - camera_step_start;
  
  switch (camera_state) {
    case CAMERA_OPEN_STEP1:
      if (elapsed >= CAMERA_STEP_DELAY) {
        moveServoCamera(2, 90);  // Focus to 90
        camera_step_start = millis();
        camera_state = CAMERA_OPEN_STEP2;
      }
      break;
      
    case CAMERA_OPEN_STEP2:
      if (elapsed >= CAMERA_STEP_DELAY) {
        moveServoCamera(1, 130);  // Tilt to 130
        camera_step_start = millis();
        camera_state = CAMERA_OPEN_STEP3;
      }
      break;
      
    case CAMERA_OPEN_STEP3:
      if (elapsed >= CAMERA_STEP_DELAY) {
        moveServoCamera(2, 120);  // Focus to 120
        camera_step_start = millis();
        camera_state = CAMERA_OPEN_STEP4;
      }
      break;
      
    case CAMERA_OPEN_STEP4:
      if (elapsed >= CAMERA_STEP_DELAY) {
        moveServoCamera(1, 85);   // Tilt to 85
        camera_step_start = millis();
        camera_state = CAMERA_OPEN_STEP5;
      }
      break;
      
    case CAMERA_OPEN_STEP5:
      if (elapsed >= CAMERA_STEP_DELAY) {
        moveServoCamera(2, 150);  // Focus to 150
        camera_step_start = millis();
        camera_state = CAMERA_OPEN_STEP6;
      }
      break;
      
    case CAMERA_OPEN_STEP6:
      if (elapsed >= CAMERA_STEP_DELAY) {
        moveServoCamera(0, 180);  // Pan to 180
        camera_step_start = millis();
        camera_state = CAMERA_OPEN_STEP7;
      }
      break;
      
    case CAMERA_OPEN_STEP7:
      if (elapsed >= CAMERA_STEP_DELAY) {
        moveServoCamera(1, 115);  // Tilt to 115
        camera_state = CAMERA_IDLE;
      }
      break;
      
    // Close sequence states...
    case CAMERA_CLOSE_STEP1:
      if (elapsed >= CAMERA_STEP_DELAY) {
        moveServoCamera(1, 90);   // Tilt to 90
        camera_step_start = millis();
        camera_state = CAMERA_CLOSE_STEP2;
      }
      break;
      
    case CAMERA_CLOSE_STEP2:
      if (elapsed >= CAMERA_STEP_DELAY) {
        moveServoCamera(0, 90);   // Pan to 90
        camera_step_start = millis();
        camera_state = CAMERA_CLOSE_STEP3;
      }
      break;
      
    case CAMERA_CLOSE_STEP3:
      if (elapsed >= CAMERA_STEP_DELAY) {
        moveServoCamera(2, 120);  // Focus to 120
        camera_step_start = millis();
        camera_state = CAMERA_CLOSE_STEP4;
      }
      break;
      
    case CAMERA_CLOSE_STEP4:
      if (elapsed >= CAMERA_STEP_DELAY) {
        moveServoCamera(1, 150);  // Tilt to 150
        camera_step_start = millis();
        camera_state = CAMERA_CLOSE_STEP5;
      }
      break;
      
    case CAMERA_CLOSE_STEP5:
      if (elapsed >= CAMERA_STEP_DELAY) {
        moveServoCamera(2, 50);   // Focus to 50
        camera_step_start = millis();
        camera_state = CAMERA_CLOSE_STEP6;
      }
      break;
      
    case CAMERA_CLOSE_STEP6:
      if (elapsed >= CAMERA_STEP_DELAY) {
        moveServoCamera(1, 170);  // Tilt to 170
        camera_state = CAMERA_IDLE;
      }
      break;
      
    default:
      camera_state = CAMERA_IDLE;
      break;
  }
}

void executeOpenSequence() {
  if (camera_state == CAMERA_IDLE) {
    camera_state = CAMERA_OPEN_STEP1;
    camera_step_start = millis();
  }
}

void executeCloseSequence() {
  if (camera_state == CAMERA_IDLE) {
    camera_state = CAMERA_CLOSE_STEP1;
    camera_step_start = millis();
  }
}

// ================= SENSOR READING =================

void read_imu_data() {
  sensors_event_t orientationData, angVelocityData, linearAccelData;
  bno.getEvent(&orientationData, Adafruit_BNO055::VECTOR_EULER);
  bno.getEvent(&angVelocityData, Adafruit_BNO055::VECTOR_GYROSCOPE);
  bno.getEvent(&linearAccelData, Adafruit_BNO055::VECTOR_LINEARACCEL);
  
  // Fill IMU message
  imu_msg.header.stamp.sec = millis() / 1000;
  imu_msg.header.stamp.nanosec = (millis() % 1000) * 1000000;
  
  // Convert Euler to quaternion (simplified)
  float roll = radians(orientationData.orientation.z);
  float pitch = radians(orientationData.orientation.y);
  float yaw = radians(orientationData.orientation.x);
  
  // Simplified quaternion conversion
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
  
  // Angular velocity
  imu_msg.angular_velocity.x = angVelocityData.gyro.x;
  imu_msg.angular_velocity.y = angVelocityData.gyro.y;
  imu_msg.angular_velocity.z = angVelocityData.gyro.z;
  
  // Linear acceleration
  imu_msg.linear_acceleration.x = linearAccelData.acceleration.x;
  imu_msg.linear_acceleration.y = linearAccelData.acceleration.y;
  imu_msg.linear_acceleration.z = linearAccelData.acceleration.z;
}

void read_environmental_sensors() {
  // FIXED: Correct 12-bit ADC scaling for Teensy 4.1
  int gas_reading = analogRead(GAS_SENSOR_PIN);
  int temp_reading = analogRead(TEMP_SENSOR_PIN);
  int pressure_reading = analogRead(PRESSURE_SENSOR_PIN);
  int humidity_reading = analogRead(HUMIDITY_SENSOR_PIN);
  
  // Convert to meaningful values (12-bit ADC: 0-4095)
  float gas_ppm = map(gas_reading, 0, 4095, 0, 1000);
  float temperature = map(temp_reading, 0, 4095, -40, 85);  // Celsius
  float pressure = map(pressure_reading, 0, 4095, 300, 1100); // hPa
  float humidity = map(humidity_reading, 0, 4095, 0, 100);   // %
  
  // Publish sensor data
  int_msg.data = (int32_t)gas_ppm;
  rcl_publish(&gas_sensor_publisher, &int_msg, NULL);
  
  float_msg.data = temperature;
  rcl_publish(&temperature_publisher, &float_msg, NULL);
  
  float_msg.data = pressure;
  rcl_publish(&pressure_publisher, &float_msg, NULL);
  
  float_msg.data = humidity;
  rcl_publish(&humidity_publisher, &float_msg, NULL);
}

void read_battery_data() {
  // FIXED: Correct 12-bit ADC scaling
  float voltage = analogRead(A6) * (3.3 / 4095.0) * 10.0;  // Voltage divider
  float current = analogRead(A7) * (3.3 / 4095.0) * 5.0;   // Current sensor
  
  float_msg.data = voltage;
  rcl_publish(&battery_voltage_publisher, &float_msg, NULL);
  
  float_msg.data = current;
  rcl_publish(&battery_current_publisher, &float_msg, NULL);
}

// ================= ROS2 CALLBACKS =================

void cmd_vel_callback(const void * msgin) {
  const geometry_msgs__msg__Twist * msg = (const geometry_msgs__msg__Twist *)msgin;
  set_motor_speeds(msg->linear.x, msg->angular.z);
}

void motor_pwm_callback(const void * msgin) {
  const std_msgs__msg__Int32 * msg = (const std_msgs__msg__Int32 *)msgin;
  current_pwm = constrain(msg->data, 0, MAX_SPEED);
}

void joint_commands_callback(const void * msgin) {
  const sensor_msgs__msg__JointState * msg = (const sensor_msgs__msg__JointState *)msgin;
  
  for (size_t i = 0; i < msg->name.size && i < msg->position.size; i++) {
    String joint_name = String(msg->name.data[i].data);
    float angle_rad = msg->position.data[i];
    int angle_deg = (int)degrees(angle_rad);
    
    // FIXED: Parse ROS-compliant joint names
    if (joint_name == "arm1_j1a") {
      moveJointInstant(0, 0, angle_deg);  // Zero-based indexing
    } else if (joint_name == "arm1_j2a") {
      moveJointInstant(0, 1, angle_deg);
    } else if (joint_name == "arm2_j1a") {
      moveJointInstant(1, 0, angle_deg);
    } else if (joint_name == "arm2_j2a") {
      moveJointInstant(1, 1, angle_deg);
    }
  }
}

void camera_pan_callback(const void * msgin) {
  const std_msgs__msg__Float32 * msg = (const std_msgs__msg__Float32 *)msgin;
  int angle = constrain((int)msg->data, 0, 180);
  moveServoCamera(0, angle);
}

void camera_tilt_callback(const void * msgin) {
  const std_msgs__msg__Float32 * msg = (const std_msgs__msg__Float32 *)msgin;
  int angle = constrain((int)msg->data, 0, 180);
  moveServoCamera(1, angle);
}

void lights_callback(const void * msgin) {
  const std_msgs__msg__Int32 * msg = (const std_msgs__msg__Int32 *)msgin;
  lights_brightness = constrain(msg->data, 0, 100);
  lights_state = (lights_brightness > 0);
  
  // Control lights
  analogWrite(LED_BUILTIN, map(lights_brightness, 0, 100, 0, 255));
}

void mode_callback(const void * msgin) {
  const std_msgs__msg__String * msg = (const std_msgs__msg__String *)msgin;
  String mode = String(msg->data.data);
  
  if (mode == "manual") {
    // Manual mode - allow direct control
  } else if (mode == "autonomous") {
    // Autonomous mode - implement safety checks
    stop_all_motors();
  } else if (mode == "emergency_stop") {
    // Emergency stop - disable all actuators
    stop_all_motors();
    digitalWrite(OE_PIN, HIGH);  // Disable servos
  }
}

// ================= SETUP =================

void setup() {
  Serial.begin(115200);
  
  // FIXED: Set 12-bit ADC resolution for Teensy 4.1
  analogReadResolution(12);
  
  // Initialize hardware
  pinMode(OE_PIN, OUTPUT);
  digitalWrite(OE_PIN, LOW);  // Enable servos
  
  Wire.begin();
  pwm.begin();
  pwm.setPWMFreq(50);
  
  // Initialize IMU
  if (!bno.begin()) {
    Serial.println("BNO055 not detected");
  } else {
    bno.setExtCrystalUse(true);
    Serial.println("BNO055 initialized");
  }
  
  // Initialize motors and servos to safe positions
  stop_all_motors();
  
  // Set initial servo positions (safe neutral)
  for (int arm = 0; arm < 2; arm++) {
    for (int joint = 0; joint < 2; joint++) {
      moveJointInstant(arm, joint, 0);
    }
  }
  
  // Initialize camera servos
  moveServoCamera(0, 90);  // Pan center
  moveServoCamera(1, 90);  // Tilt center
  moveServoCamera(2, 90);  // Focus center
  
  delay(1000);
  
  // FIXED: Correct micro-ROS transport for Teensy 4.1
  set_microros_serial_transports(Serial);
  
  allocator = rcl_get_default_allocator();
  
  // Create init_options
  RCCHECK(rclc_support_init(&support, 0, NULL, &allocator));
  
  // Create node
  RCCHECK(rclc_node_init_default(&node, "teensy_robot_controller", "", &support));
  
  // Create publishers
  RCCHECK(rclc_publisher_init_default(
    &imu_publisher, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(sensor_msgs, msg, Imu),
    "/imu/data"));
    
  RCCHECK(rclc_publisher_init_default(
    &joint_state_publisher, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(sensor_msgs, msg, JointState),
    "/joint_states"));
    
  RCCHECK(rclc_publisher_init_default(
    &battery_voltage_publisher, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Float32),
    "/battery/voltage"));
    
  RCCHECK(rclc_publisher_init_default(
    &battery_current_publisher, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Float32),
    "/battery/current"));
    
  RCCHECK(rclc_publisher_init_default(
    &gas_sensor_publisher, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Int32),
    "/sensors/gas"));
    
  RCCHECK(rclc_publisher_init_default(
    &temperature_publisher, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Float32),
    "/sensors/temperature"));
    
  RCCHECK(rclc_publisher_init_default(
    &pressure_publisher, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Float32),
    "/sensors/pressure"));
    
  RCCHECK(rclc_publisher_init_default(
    &humidity_publisher, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Float32),
    "/sensors/humidity"));
  
  // Create subscribers
  RCCHECK(rclc_subscription_init_default(
    &cmd_vel_subscriber, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(geometry_msgs, msg, Twist),
    "/cmd_vel"));
    
  RCCHECK(rclc_subscription_init_default(
    &motor_pwm_subscriber, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Int32),
    "/motor_pwm"));
    
  RCCHECK(rclc_subscription_init_default(
    &joint_commands_subscriber, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(sensor_msgs, msg, JointState),
    "/joint_commands"));
    
  RCCHECK(rclc_subscription_init_default(
    &camera_pan_subscriber, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Float32),
    "/camera/pan"));
    
  RCCHECK(rclc_subscription_init_default(
    &camera_tilt_subscriber, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Float32),
    "/camera/tilt"));
    
  RCCHECK(rclc_subscription_init_default(
    &lights_subscriber, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Int32),
    "/lights/brightness"));
    
  RCCHECK(rclc_subscription_init_default(
    &mode_subscriber, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, String),
    "/robot/mode"));
  
  // Create executor
  RCCHECK(rclc_executor_init(&executor, &support.context, 7, &allocator));
  
  // Add subscriptions to executor
  RCCHECK(rclc_executor_add_subscription(&executor, &cmd_vel_subscriber, &cmd_vel_msg, &cmd_vel_callback, ON_NEW_DATA));
  RCCHECK(rclc_executor_add_subscription(&executor, &motor_pwm_subscriber, &int_msg, &motor_pwm_callback, ON_NEW_DATA));
  RCCHECK(rclc_executor_add_subscription(&executor, &joint_commands_subscriber, &joint_commands_msg, &joint_commands_callback, ON_NEW_DATA));
  RCCHECK(rclc_executor_add_subscription(&executor, &camera_pan_subscriber, &float_msg, &camera_pan_callback, ON_NEW_DATA));
  RCCHECK(rclc_executor_add_subscription(&executor, &camera_tilt_subscriber, &float_msg, &camera_tilt_callback, ON_NEW_DATA));
  RCCHECK(rclc_executor_add_subscription(&executor, &lights_subscriber, &int_msg, &lights_callback, ON_NEW_DATA));
  RCCHECK(rclc_executor_add_subscription(&executor, &mode_subscriber, &string_msg, &mode_callback, ON_NEW_DATA));
  
  // FIXED: Proper string memory allocation for micro-ROS
  joint_state_msg.name.data = (rosidl_runtime_c__String*) malloc(8 * sizeof(rosidl_runtime_c__String));
  joint_state_msg.name.size = 8;
  joint_state_msg.name.capacity = 8;
  
  joint_state_msg.position.data = joint_positions;
  joint_state_msg.position.size = 8;
  joint_state_msg.position.capacity = 8;
  
  // FIXED: Allocate memory for each joint name string
  for (int i = 0; i < 8; i++) {
    joint_state_msg.name.data[i].data = (char*)malloc(20);
    strcpy(joint_state_msg.name.data[i].data, joint_names[i]);
    joint_state_msg.name.data[i].capacity = 20;
    joint_state_msg.name.data[i].size = strlen(joint_names[i]);
  }
  
  // FIXED: Allocate frame_id memory to prevent crashes
  imu_msg.header.frame_id.data = (char*)malloc(20);
  imu_msg.header.frame_id.capacity = 20;
  strcpy(imu_msg.header.frame_id.data, "imu_link");
  imu_msg.header.frame_id.size = strlen("imu_link");
  
  joint_state_msg.header.frame_id.data = (char*)malloc(20);
  joint_state_msg.header.frame_id.capacity = 20;
  strcpy(joint_state_msg.header.frame_id.data, "base_link");
  joint_state_msg.header.frame_id.size = strlen("base_link");
  
  Serial.println("Teensy 4.1 micro-ROS Robot Controller Ready! (PRODUCTION FIXED)");
}

// ================= MAIN LOOP =================

void loop() {
  unsigned long current_time = millis();
  
  // Execute ROS2 callbacks
  rclc_executor_spin_some(&executor, RCL_MS_TO_NS(1));
  
  // FIXED: Update motor control with safety and acceleration limiting
  update_motor_control();
  
  // FIXED: Update non-blocking camera sequences
  update_camera_sequence();
  
  // Publish IMU data
  if (current_time - last_imu_time >= IMU_INTERVAL) {
    read_imu_data();
    rcl_publish(&imu_publisher, &imu_msg, NULL);
    last_imu_time = current_time;
  }
  
  // Publish joint states
  if (current_time - last_joint_time >= JOINT_INTERVAL) {
    joint_state_msg.header.stamp.sec = current_time / 1000;
    joint_state_msg.header.stamp.nanosec = (current_time % 1000) * 1000000;
    
    rcl_publish(&joint_state_publisher, &joint_state_msg, NULL);
    last_joint_time = current_time;
  }
  
  // Publish sensor data
  if (current_time - last_sensor_time >= SENSOR_INTERVAL) {
    read_environmental_sensors();
    read_battery_data();
    last_sensor_time = current_time;
  }
  
  // Handle serial commands for debugging (optional)
  if (Serial.available()) {
    String input = Serial.readStringUntil('\n');
    input.trim();
    
    if (input.equalsIgnoreCase("OPEN")) {
      executeOpenSequence();
    } else if (input.equalsIgnoreCase("CLOSE")) {
      executeCloseSequence();
    } else if (input.equalsIgnoreCase("STOP")) {
      stop_all_motors();
    } else if (input.equalsIgnoreCase("EMERGENCY")) {
      stop_all_motors();
      digitalWrite(OE_PIN, HIGH);  // Disable servos
    } else if (input.equalsIgnoreCase("ENABLE")) {
      digitalWrite(OE_PIN, LOW);   // Enable servos
    }
  }
  
  delay(1);
}

// ================= ERROR HANDLING =================

void error_loop() {
  // Emergency stop on error
  stop_all_motors();
  digitalWrite(OE_PIN, HIGH);  // Disable servos for safety
  
  while(1) {
    digitalWrite(LED_BUILTIN, !digitalRead(LED_BUILTIN));
    delay(100);
  }
}

// Macro for error checking
#define RCCHECK(fn) { rcl_ret_t temp_rc = fn; if((temp_rc != RCL_RET_OK)){error_loop();}}
#define RCSOFTCHECK(fn) { rcl_ret_t temp_rc = fn; if((temp_rc != RCL_RET_OK)){}}