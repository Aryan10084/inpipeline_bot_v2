/*
 * Teensy 4.1 micro-ROS Complete Robot Controller
 * 
 * Features:
 * - Dual arm servo control (PCA9685)
 * - Cytron motor drivers for movement
 * - Camera servo sequences
 * - IMU sensor integration
 * - Environmental sensors
 * - ROS2 topic communication
 * 
 * Hardware:
 * - Teensy 4.1
 * - PCA9685 servo driver
 * - Cytron motor drivers
 * - BNO055 IMU
 * - Environmental sensors
 */

#include <micro_ros_arduino.h>
#include <stdio.h>
#include <rcl/rcl.h>
#include <rcl/error_handling.h>
#include <rclc/rclc.h>
#include <rclc/executor.h>

// ROS2 message types (MINIMAL for micro-ROS)
#include <geometry_msgs/msg/twist.h>
#include <sensor_msgs/msg/imu.h>
#include <sensor_msgs/msg/joint_state.h>

// Hardware libraries
#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_BNO055.h>
#include <utility/imumaths.h>
#include "CytronMotorDriver.h"

// ================= ERROR HANDLING MACROS (MUST BE BEFORE USE) =================
// Forward declaration
void error_loop();

// Macro for error checking
#define RCCHECK(fn) { rcl_ret_t temp_rc = fn; if((temp_rc != RCL_RET_OK)){error_loop();}}
#define RCSOFTCHECK(fn) { rcl_ret_t temp_rc = fn; if((temp_rc != RCL_RET_OK)){}}


// ================= HARDWARE SETUP =================

// Motor setup
#define MAX_SPEED 255
#define STOP_SPEED 0
#define MOTOR_ACCEL_LIMIT 5  // Max speed change per loop (prevents brownout)
CytronMD motorf_b(PWM_DIR, 9, 7);   // Forward/Backward
CytronMD motorl_r(PWM_DIR, 3, 4);   // Left/Right

// Current motor speeds (for acceleration limiting)
int current_motor_fb = 0;
int current_motor_lr = 0;

// Servo setup (PCA9685) - DS51150 datasheet values
#define SERVO_MIN 102      // 500µs pulse
#define SERVO_CENTER 307   // 1500µs pulse (DS51150 center)
#define SERVO_MAX 512      // 2500µs pulse
#define OE_PIN 2
Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver(0x40);

// Individual servo calibration (PWM values, not degrees)
uint16_t servo_center_pwm[8] = {307, 307, 307, 307, 307, 307, 307, 307};

// IMU setup
Adafruit_BNO055 bno = Adafruit_BNO055(55, 0x28);

// Servo channel mapping
#define ARM1_JOINT1_A 0
#define ARM1_JOINT1_B 1
#define ARM1_JOINT2_A 2
#define ARM1_JOINT2_B 3
#define ARM2_JOINT1_A 4
#define ARM2_JOINT1_B 5
#define ARM2_JOINT2_A 6
#define ARM2_JOINT2_B 7

// Camera servos
#define SERVO1 8   // Pan
#define SERVO2 9   // Tilt
#define SERVO3 10  // Roll/Focus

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

// Publishers (MINIMAL - only essential topics)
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

// Joint state arrays (only actual robot joints, not camera/lights)
double joint_positions[4];  // ROS2 uses double, not float
const char* joint_names[4] = {  // const to avoid ISO C++ warning
  "arm1_j1a", "arm1_j1b", "arm1_j2a", "arm1_j2b"
};

// ================= STATE VARIABLES =================

// Current positions (FIX: correct array size for arm 1-2, joint 1-2)
int currentOffset[2][2] = {{0, 0}, {0, 0}};
int currentAngle[4] = {90, 90, 90, 90};
float current_linear = 0.0;
float current_angular = 0.0;
int current_pwm = 150;
int lights_brightness = 0;
bool lights_state = false;

// Timing
unsigned long last_imu_time = 0;
unsigned long last_sensor_time = 0;
unsigned long last_joint_time = 0;
unsigned long last_cmd_vel_time = 0;  // Motor safety timeout
unsigned long last_agent_check = 0;   // ROS agent watchdog
const unsigned long IMU_INTERVAL = 100;      // 10 Hz
const unsigned long SENSOR_INTERVAL = 1000;  // 1 Hz
const unsigned long JOINT_INTERVAL = 50;     // 20 Hz
const unsigned long CMD_VEL_TIMEOUT = 300;   // 300ms safety timeout
const unsigned long AGENT_CHECK_INTERVAL = 1000;  // Check agent every 1s
bool agent_connected = false;

// ================= SERVO HELPERS =================

// DS51150 center-based control: ±135° from center
uint16_t angleToPulse270(int angle_deg) {
  angle_deg = constrain(angle_deg, -135, 135);
  return SERVO_CENTER + (angle_deg * (SERVO_MAX - SERVO_MIN) / 270);
}

uint16_t angleToPulse180(int angle) {
  return map(constrain(angle, 0, 180), 0, 180, SERVO_MIN, SERVO_MAX);
}

void moveSingle(int channel, int angle_offset) {
  // Use calibrated center + offset
  uint16_t pulse = servo_center_pwm[channel] + (angle_offset * (SERVO_MAX - SERVO_MIN) / 270);
  pulse = constrain(pulse, SERVO_MIN, SERVO_MAX);
  pwm.setPWM(channel, 0, pulse);
}

void moveServo180(int channel, int angle) {
  angle = constrain(angle, 0, 180);
  pwm.setPWM(channel, 0, angleToPulse180(angle));
}

// ================= JOINT CONTROL =================

void moveJointInstant(int arm, int joint, int offset) {
  int channelA, channelB;
  
  if (arm == 1 && joint == 1) {
    channelA = ARM1_JOINT1_A;
    channelB = ARM1_JOINT1_B;
  } else if (arm == 1 && joint == 2) {
    channelA = ARM1_JOINT2_A;
    channelB = ARM1_JOINT2_B;
  } else if (arm == 2 && joint == 1) {
    channelA = ARM2_JOINT1_A;
    channelB = ARM2_JOINT1_B;
  } else if (arm == 2 && joint == 2) {
    channelA = ARM2_JOINT2_A;
    channelB = ARM2_JOINT2_B;
  } else {
    return;
  }
  
  // Constrain offset to ±135° (DS51150 range)
  offset = constrain(offset, -135, 135);
  
  // Use center-based control with calibrated PWM centers
  moveSingle(channelA, offset);
  moveSingle(channelB, -offset);
  
  // Update joint positions for publishing
  if (arm == 1 && joint == 1) {
    joint_positions[0] = radians(offset);
    joint_positions[1] = radians(-offset);
  } else if (arm == 1 && joint == 2) {
    joint_positions[2] = radians(offset);
    joint_positions[3] = radians(-offset);
  }
  
  // FIX: Use 0-based indexing for array access
  currentOffset[arm - 1][joint - 1] = offset;
}

void moveServoCamera(int servoNum, int angle) {
  int channel;
  
  if (servoNum == 1) channel = SERVO1;
  else if (servoNum == 2) channel = SERVO2;
  else if (servoNum == 3) channel = SERVO3;
  else return;
  
  angle = constrain(angle, 0, 180);
  moveServo180(channel, angle);
  currentAngle[servoNum - 1] = angle;  // FIX: 0-based indexing (servoNum is 1-3)
  // Camera servos NOT published in /joint_states (not URDF joints)
}

// ================= MOTOR CONTROL =================

void stop_all_motors() {
  motorf_b.setSpeed(0);
  motorl_r.setSpeed(0);
  current_motor_fb = 0;
  current_motor_lr = 0;
  current_linear = 0.0;
  current_angular = 0.0;
}

void set_motor_speeds(float linear, float angular) {
  // Convert twist to motor commands
  int target_fb = (int)(linear * current_pwm);
  int target_lr = (int)(angular * current_pwm);
  
  // Constrain targets
  target_fb = constrain(target_fb, -MAX_SPEED, MAX_SPEED);
  target_lr = constrain(target_lr, -MAX_SPEED, MAX_SPEED);
  
  // Apply acceleration limiting (prevents brownout)
  current_motor_fb += constrain(target_fb - current_motor_fb, -MOTOR_ACCEL_LIMIT, MOTOR_ACCEL_LIMIT);
  current_motor_lr += constrain(target_lr - current_motor_lr, -MOTOR_ACCEL_LIMIT, MOTOR_ACCEL_LIMIT);
  
  // Set motor speeds
  motorf_b.setSpeed(-current_motor_fb);  // Negative for correct direction
  motorl_r.setSpeed(-current_motor_lr);  // Negative for correct direction
  
  current_linear = linear;
  current_angular = angular;
}

// ================= CAMERA SEQUENCES (NON-BLOCKING FSM) =================

enum CameraSequenceState {
  CAM_IDLE,
  CAM_OPEN_STEP1, CAM_OPEN_STEP2, CAM_OPEN_STEP3, CAM_OPEN_STEP4, CAM_OPEN_STEP5, CAM_OPEN_STEP6, CAM_OPEN_STEP7,
  CAM_CLOSE_STEP1, CAM_CLOSE_STEP2, CAM_CLOSE_STEP3, CAM_CLOSE_STEP4, CAM_CLOSE_STEP5, CAM_CLOSE_STEP6
};

CameraSequenceState cam_state = CAM_IDLE;
unsigned long cam_step_time = 0;
const unsigned long CAM_STEP_DELAY = 500;

void startOpenSequence() {
  cam_state = CAM_OPEN_STEP1;
  cam_step_time = millis();
}

void startCloseSequence() {
  cam_state = CAM_CLOSE_STEP1;
  cam_step_time = millis();
}

void updateCameraSequence() {
  if (cam_state == CAM_IDLE) return;
  
  unsigned long elapsed = millis() - cam_step_time;
  if (elapsed < CAM_STEP_DELAY) return;  // Wait for step delay
  
  cam_step_time = millis();  // Reset timer for next step
  
  switch (cam_state) {
    // OPEN sequence
    case CAM_OPEN_STEP1:
      moveServoCamera(3, 90);
      cam_state = CAM_OPEN_STEP2;
      break;
    case CAM_OPEN_STEP2:
      moveServoCamera(2, 130);
      cam_state = CAM_OPEN_STEP3;
      break;
    case CAM_OPEN_STEP3:
      moveServoCamera(3, 120);
      cam_state = CAM_OPEN_STEP4;
      break;
    case CAM_OPEN_STEP4:
      moveServoCamera(2, 85);
      cam_state = CAM_OPEN_STEP5;
      break;
    case CAM_OPEN_STEP5:
      moveServoCamera(3, 150);
      cam_state = CAM_OPEN_STEP6;
      break;
    case CAM_OPEN_STEP6:
      moveServoCamera(1, 180);
      cam_state = CAM_OPEN_STEP7;
      break;
    case CAM_OPEN_STEP7:
      moveServoCamera(2, 115);
      cam_state = CAM_IDLE;
      break;
      
    // CLOSE sequence
    case CAM_CLOSE_STEP1:
      moveServoCamera(2, 90);
      cam_state = CAM_CLOSE_STEP2;
      break;
    case CAM_CLOSE_STEP2:
      moveServoCamera(1, 90);
      cam_state = CAM_CLOSE_STEP3;
      break;
    case CAM_CLOSE_STEP3:
      moveServoCamera(3, 120);
      cam_state = CAM_CLOSE_STEP4;
      break;
    case CAM_CLOSE_STEP4:
      moveServoCamera(2, 150);
      cam_state = CAM_CLOSE_STEP5;
      break;
    case CAM_CLOSE_STEP5:
      moveServoCamera(3, 50);
      cam_state = CAM_CLOSE_STEP6;
      break;
    case CAM_CLOSE_STEP6:
      moveServoCamera(2, 170);
      cam_state = CAM_IDLE;
      break;
      
    default:
      cam_state = CAM_IDLE;
      break;
  }
}

// ================= SENSOR READING =================

void read_imu_data() {
  sensors_event_t orientationData, angVelocityData, linearAccelData;
  bno.getEvent(&orientationData, Adafruit_BNO055::VECTOR_EULER);
  bno.getEvent(&angVelocityData, Adafruit_BNO055::VECTOR_GYROSCOPE);
  bno.getEvent(&linearAccelData, Adafruit_BNO055::VECTOR_LINEARACCEL);
  
  // Fill IMU message with synchronized ROS time
  int64_t ros_time = rmw_uros_epoch_millis();
  imu_msg.header.stamp.sec = ros_time / 1000;
  imu_msg.header.stamp.nanosec = (ros_time % 1000) * 1000000;
  // frame_id already allocated and set in setup()
  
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
  // Read analog sensors (Teensy 4.1 = 12-bit ADC)
  int gas_reading = analogRead(GAS_SENSOR_PIN);
  int temp_reading = analogRead(TEMP_SENSOR_PIN);
  int pressure_reading = analogRead(PRESSURE_SENSOR_PIN);
  int humidity_reading = analogRead(HUMIDITY_SENSOR_PIN);
  
  // Convert to meaningful values (adjust based on your sensors)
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
  // Teensy 4.1 has 12-bit ADC (0-4095)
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
  last_cmd_vel_time = millis();  // Update safety timeout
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
    
    // FIX: Match published joint names exactly
    if (joint_name == "arm1_j1a") {
      moveJointInstant(1, 1, angle_deg);
    } else if (joint_name == "arm1_j1b") {
      // This is the paired servo, offset is opposite
      moveJointInstant(1, 1, -angle_deg);
    } else if (joint_name == "arm1_j2a") {
      moveJointInstant(1, 2, angle_deg);
    } else if (joint_name == "arm1_j2b") {
      // This is the paired servo, offset is opposite
      moveJointInstant(1, 2, -angle_deg);
    } else if (joint_name == "servo_1" || joint_name == "cam_pan") {
      moveServoCamera(1, angle_deg);
    } else if (joint_name == "servo_2" || joint_name == "cam_tilt") {
      moveServoCamera(2, angle_deg);
    } else if (joint_name == "servo_3" || joint_name == "cam_focus") {
      moveServoCamera(3, angle_deg);
    }
  }
}

void camera_pan_callback(const void * msgin) {
  const std_msgs__msg__Float32 * msg = (const std_msgs__msg__Float32 *)msgin;
  int angle = constrain((int)msg->data, 0, 180);
  moveServoCamera(1, angle);
}

void camera_tilt_callback(const void * msgin) {
  const std_msgs__msg__Float32 * msg = (const std_msgs__msg__Float32 *)msgin;
  int angle = constrain((int)msg->data, 0, 180);
  moveServoCamera(2, angle);
}

void lights_callback(const void * msgin) {
  const std_msgs__msg__Int32 * msg = (const std_msgs__msg__Int32 *)msgin;
  lights_brightness = constrain(msg->data, 0, 100);
  lights_state = (lights_brightness > 0);
  
  // Control lights (adjust pin as needed)
  analogWrite(LED_BUILTIN, map(lights_brightness, 0, 100, 0, 255));
  // Note: lights not in joint_positions array (only 4 arm joints)
}

void mode_callback(const void * msgin) {
  const std_msgs__msg__String * msg = (const std_msgs__msg__String *)msgin;
  String mode = String(msg->data.data);
  
  if (mode == "manual") {
    // Manual mode - allow direct control
  } else if (mode == "autonomous") {
    // Autonomous mode - could implement safety checks
    stop_all_motors();
  } else if (mode == "emergency") {
    // Emergency stop - disable all servos
    stop_all_motors();
    digitalWrite(OE_PIN, HIGH);  // Disable servo driver
  }
}

void emergency_stop() {
  stop_all_motors();
  digitalWrite(OE_PIN, HIGH);  // Disable all servos for safety
}

// ================= SETUP =================

void setup() {
  Serial.begin(115200);
  
  // Initialize hardware - servos DISABLED on boot for safety
  pinMode(OE_PIN, OUTPUT);
  digitalWrite(OE_PIN, HIGH);  // Disable servos until ROS is ready
  
  // Set Teensy 4.1 ADC resolution to 12-bit
  analogReadResolution(12);
  
  Wire.begin();
  pwm.begin();
  pwm.setPWMFreq(60);  // 60Hz for better DS51150 response
  
  // Initialize IMU
  if (!bno.begin()) {
    Serial.println("BNO055 not detected");
  } else {
    bno.setExtCrystalUse(true);
    Serial.println("BNO055 initialized");
  }
  
  // Initialize IMU covariance matrices (required for ROS compliance)
  for (int i = 0; i < 9; i++) {
    imu_msg.orientation_covariance[i] = 0.0;
    imu_msg.angular_velocity_covariance[i] = 0.0;
    imu_msg.linear_acceleration_covariance[i] = 0.0;
  }
  // Set diagonal to small values (or -1 if unknown)
  imu_msg.orientation_covariance[0] = 0.01;
  imu_msg.orientation_covariance[4] = 0.01;
  imu_msg.orientation_covariance[8] = 0.01;
  imu_msg.angular_velocity_covariance[0] = 0.01;
  imu_msg.angular_velocity_covariance[4] = 0.01;
  imu_msg.angular_velocity_covariance[8] = 0.01;
  imu_msg.linear_acceleration_covariance[0] = 0.01;
  imu_msg.linear_acceleration_covariance[4] = 0.01;
  imu_msg.linear_acceleration_covariance[8] = 0.01;
  
  // Initialize servos to safe positions
  stop_all_motors();
  
  // Set initial servo positions
  for (int arm = 1; arm <= 2; arm++) {
    for (int joint = 1; joint <= 2; joint++) {
      moveJointInstant(arm, joint, 0);
    }
  }
  
  // Initialize camera servos
  moveServoCamera(1, 90);
  moveServoCamera(2, 90);
  moveServoCamera(3, 90);
  
  delay(1000);
  
  // Initialize micro-ROS (Teensy uses USB CDC internally)
  set_microros_transports();
  
  allocator = rcl_get_default_allocator();
  
  // Create init_options
  RCCHECK(rclc_support_init(&support, 0, NULL, &allocator));
  
  // Create node
  RCCHECK(rclc_node_init_default(&node, "teensy_robot_controller", "", &support));
  
  // Sync ROS time with agent
  rmw_uros_sync_session(1000);
  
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
  
  // CRITICAL: Allocate memory for string_msg BEFORE executor
  string_msg.data.data = (char*)malloc(50);
  string_msg.data.capacity = 50;
  string_msg.data.size = 0;
  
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
  
  // Initialize joint state message (only arm joints, not camera/lights)
  joint_state_msg.name.data = (rosidl_runtime_c__String*) malloc(4 * sizeof(rosidl_runtime_c__String));
  joint_state_msg.name.size = 4;
  joint_state_msg.name.capacity = 4;
  
  joint_state_msg.position.data = joint_positions;
  joint_state_msg.position.size = 4;
  joint_state_msg.position.capacity = 4;
  
  // Allocate owned memory for joint names (ROS requirement)
  for (int i = 0; i < 4; i++) {
    joint_state_msg.name.data[i].data = (char*)malloc(20);
    strcpy(joint_state_msg.name.data[i].data, joint_names[i]);
    joint_state_msg.name.data[i].size = strlen(joint_names[i]);
    joint_state_msg.name.data[i].capacity = 20;
  }
  
  // Allocate frame_id memory
  imu_msg.header.frame_id.data = (char*)malloc(20);
  imu_msg.header.frame_id.capacity = 20;
  strcpy(imu_msg.header.frame_id.data, "imu_link");
  imu_msg.header.frame_id.size = strlen("imu_link");
  
  joint_state_msg.header.frame_id.data = (char*)malloc(20);
  joint_state_msg.header.frame_id.capacity = 20;
  strcpy(joint_state_msg.header.frame_id.data, "base_link");
  joint_state_msg.header.frame_id.size = strlen("base_link");
  
  // Enable servos now that ROS is initialized
  digitalWrite(OE_PIN, LOW);
  agent_connected = true;  // Assume connected after successful init
  
  Serial.println("Teensy 4.1 micro-ROS Robot Controller Ready!");
}

// ================= MAIN LOOP =================

void loop() {
  unsigned long current_time = millis();
  
  // Execute ROS2 callbacks (increased timeout for stability)
  rclc_executor_spin_some(&executor, RCL_MS_TO_NS(5));
  
  // Update non-blocking camera sequence FSM
  updateCameraSequence();
  
  // ROS agent watchdog - check connection periodically
  if (current_time - last_agent_check >= AGENT_CHECK_INTERVAL) {
    bool was_connected = agent_connected;
    agent_connected = (rmw_uros_ping_agent(100, 1) == RMW_RET_OK);
    
    if (was_connected && !agent_connected) {
      // Agent disconnected - emergency stop
      emergency_stop();
      Serial.println("ROS agent disconnected - emergency stop");
    } else if (!was_connected && agent_connected) {
      // Agent reconnected - re-enable servos
      digitalWrite(OE_PIN, LOW);
      Serial.println("ROS agent reconnected");
    }
    
    last_agent_check = current_time;
  }
  
  // Motor safety timeout - stop if no cmd_vel for 300ms
  if (millis() - last_cmd_vel_time > CMD_VEL_TIMEOUT && (current_motor_fb != 0 || current_motor_lr != 0)) {
    stop_all_motors();
  }
  
  // Publish IMU data
  if (current_time - last_imu_time >= IMU_INTERVAL) {
    read_imu_data();
    rcl_publish(&imu_publisher, &imu_msg, NULL);
    last_imu_time = current_time;
  }
  
  // Publish joint states
  if (current_time - last_joint_time >= JOINT_INTERVAL) {
    int64_t ros_time = rmw_uros_epoch_millis();
    joint_state_msg.header.stamp.sec = ros_time / 1000;
    joint_state_msg.header.stamp.nanosec = (ros_time % 1000) * 1000000;
    // frame_id already allocated and set in setup()
    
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
      startOpenSequence();  // Non-blocking
    } else if (input.equalsIgnoreCase("CLOSE")) {
      startCloseSequence();  // Non-blocking
    } else if (input.equalsIgnoreCase("STOP")) {
      stop_all_motors();
      cam_state = CAM_IDLE;  // Stop camera sequence too
    }
  }
  
  // No delay(1) - ROS prefers no blocking delays
}

// ================= ERROR HANDLING =================

void error_loop() {
  // Emergency stop on error
  emergency_stop();
  while(1) {
    digitalWrite(LED_BUILTIN, !digitalRead(LED_BUILTIN));
    delay(100);
  }
}

// Macro for error checking
#define RCCHECK(fn) { rcl_ret_t temp_rc = fn; if((temp_rc != RCL_RET_OK)){error_loop();}}
#define RCSOFTCHECK(fn) { rcl_ret_t temp_rc = fn; if((temp_rc != RCL_RET_OK)){}}