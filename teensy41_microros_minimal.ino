/*
 * Teensy 4.1 micro-ROS MINIMAL Robot Controller
 * 
 * SOLUTION 1: Absolute minimum for Teensy linking
 * 
 * Publishers: /imu/data, /joint_states ONLY
 * Subscribers: /cmd_vel, /joint_commands ONLY
 * 
 * Hardware:
 * - Teensy 4.1
 * - PCA9685 servo driver
 * - Cytron motor drivers
 * - BNO055 IMU
 */

#include <micro_ros_arduino.h>
#include <stdio.h>
#include <rcl/rcl.h>
#include <rcl/error_handling.h>
#include <rclc/rclc.h>
#include <rclc/executor.h>

// ROS2 message types - ONLY these 3 for minimal footprint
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

// ================= ERROR HANDLING MACROS =================
void error_loop();
#define RCCHECK(fn) { rcl_ret_t temp_rc = fn; if((temp_rc != RCL_RET_OK)){error_loop();}}
#define RCSOFTCHECK(fn) { rcl_ret_t temp_rc = fn; if((temp_rc != RCL_RET_OK)){}}

// ================= HARDWARE SETUP =================

// Motor setup
#define MAX_SPEED 255
#define MOTOR_ACCEL_LIMIT 5
CytronMD motorf_b(PWM_DIR, 9, 7);
CytronMD motorl_r(PWM_DIR, 3, 4);

int current_motor_fb = 0;
int current_motor_lr = 0;

// Servo setup (PCA9685)
#define SERVO_MIN 102
#define SERVO_CENTER 307
#define SERVO_MAX 512
#define OE_PIN 2
Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver(0x40);

uint16_t servo_center_pwm[8] = {307, 307, 307, 307, 307, 307, 307, 307};

// IMU setup
Adafruit_BNO055 bno = Adafruit_BNO055(55, 0x28);

// Servo channels
#define ARM1_JOINT1_A 0
#define ARM1_JOINT1_B 1
#define ARM1_JOINT2_A 2
#define ARM1_JOINT2_B 3
#define ARM2_JOINT1_A 4
#define ARM2_JOINT1_B 5
#define ARM2_JOINT2_A 6
#define ARM2_JOINT2_B 7

// Camera servos (controlled locally, not via ROS)
#define SERVO1 8
#define SERVO2 9
#define SERVO3 10

// ================= ROS2 MINIMAL SETUP =================

rcl_allocator_t allocator;
rclc_support_t support;
rcl_node_t node;
rclc_executor_t executor;

// ONLY 2 publishers
rcl_publisher_t imu_publisher;
rcl_publisher_t joint_state_publisher;

// ONLY 2 subscribers
rcl_subscription_t cmd_vel_subscriber;
rcl_subscription_t joint_commands_subscriber;

// Messages
geometry_msgs__msg__Twist cmd_vel_msg;
sensor_msgs__msg__Imu imu_msg;
sensor_msgs__msg__JointState joint_state_msg;
sensor_msgs__msg__JointState joint_commands_msg;

// Joint state arrays
double joint_positions[4];
const char* joint_names[4] = {
  "arm1_j1a", "arm1_j1b", "arm1_j2a", "arm1_j2b"
};

// ================= STATE VARIABLES =================

int currentOffset[2][2] = {{0, 0}, {0, 0}};
int currentAngle[3] = {90, 90, 90};  // Camera servos
float current_linear = 0.0;
float current_angular = 0.0;
int current_pwm = 150;

// Timing
unsigned long last_imu_time = 0;
unsigned long last_joint_time = 0;
unsigned long last_cmd_vel_time = 0;
const unsigned long IMU_INTERVAL = 100;
const unsigned long JOINT_INTERVAL = 50;
const unsigned long CMD_VEL_TIMEOUT = 300;

// Camera sequence FSM
enum CameraSequenceState {
  CAM_IDLE,
  CAM_OPEN_STEP1, CAM_OPEN_STEP2, CAM_OPEN_STEP3, CAM_OPEN_STEP4, CAM_OPEN_STEP5, CAM_OPEN_STEP6, CAM_OPEN_STEP7,
  CAM_CLOSE_STEP1, CAM_CLOSE_STEP2, CAM_CLOSE_STEP3, CAM_CLOSE_STEP4, CAM_CLOSE_STEP5, CAM_CLOSE_STEP6
};

CameraSequenceState cam_state = CAM_IDLE;
unsigned long cam_step_time = 0;
const unsigned long CAM_STEP_DELAY = 500;

// ================= SERVO HELPERS =================

uint16_t angleToPulse270(int angle_deg) {
  angle_deg = constrain(angle_deg, -135, 135);
  return SERVO_CENTER + (angle_deg * (SERVO_MAX - SERVO_MIN) / 270);
}

uint16_t angleToPulse180(int angle) {
  return map(constrain(angle, 0, 180), 0, 180, SERVO_MIN, SERVO_MAX);
}

void moveSingle(int channel, int angle_offset) {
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
  
  offset = constrain(offset, -135, 135);
  
  moveSingle(channelA, offset);
  moveSingle(channelB, -offset);
  
  if (arm == 1 && joint == 1) {
    joint_positions[0] = radians(offset);
    joint_positions[1] = radians(-offset);
  } else if (arm == 1 && joint == 2) {
    joint_positions[2] = radians(offset);
    joint_positions[3] = radians(-offset);
  }
  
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
  currentAngle[servoNum - 1] = angle;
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
  int target_fb = (int)(linear * current_pwm);
  int target_lr = (int)(angular * current_pwm);
  
  target_fb = constrain(target_fb, -MAX_SPEED, MAX_SPEED);
  target_lr = constrain(target_lr, -MAX_SPEED, MAX_SPEED);
  
  current_motor_fb += constrain(target_fb - current_motor_fb, -MOTOR_ACCEL_LIMIT, MOTOR_ACCEL_LIMIT);
  current_motor_lr += constrain(target_lr - current_motor_lr, -MOTOR_ACCEL_LIMIT, MOTOR_ACCEL_LIMIT);
  
  motorf_b.setSpeed(-current_motor_fb);
  motorl_r.setSpeed(-current_motor_lr);
  
  current_linear = linear;
  current_angular = angular;
}

void emergency_stop() {
  stop_all_motors();
  digitalWrite(OE_PIN, HIGH);
}

// ================= CAMERA SEQUENCES (NON-BLOCKING) =================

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
  if (elapsed < CAM_STEP_DELAY) return;
  
  cam_step_time = millis();
  
  switch (cam_state) {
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
  
  int64_t ros_time = rmw_uros_epoch_millis();
  imu_msg.header.stamp.sec = ros_time / 1000;
  imu_msg.header.stamp.nanosec = (ros_time % 1000) * 1000000;
  
  float roll = radians(orientationData.orientation.z);
  float pitch = radians(orientationData.orientation.y);
  float yaw = radians(orientationData.orientation.x);
  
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
  
  imu_msg.angular_velocity.x = angVelocityData.gyro.x;
  imu_msg.angular_velocity.y = angVelocityData.gyro.y;
  imu_msg.angular_velocity.z = angVelocityData.gyro.z;
  
  imu_msg.linear_acceleration.x = linearAccelData.acceleration.x;
  imu_msg.linear_acceleration.y = linearAccelData.acceleration.y;
  imu_msg.linear_acceleration.z = linearAccelData.acceleration.z;
}

// ================= ROS2 CALLBACKS =================

void cmd_vel_callback(const void * msgin) {
  const geometry_msgs__msg__Twist * msg = (const geometry_msgs__msg__Twist *)msgin;
  set_motor_speeds(msg->linear.x, msg->angular.z);
  last_cmd_vel_time = millis();
}

void joint_commands_callback(const void * msgin) {
  const sensor_msgs__msg__JointState * msg = (const sensor_msgs__msg__JointState *)msgin;
  
  for (size_t i = 0; i < msg->name.size && i < msg->position.size; i++) {
    String joint_name = String(msg->name.data[i].data);
    float angle_rad = msg->position.data[i];
    int angle_deg = (int)degrees(angle_rad);
    
    if (joint_name == "arm1_j1a") {
      moveJointInstant(1, 1, angle_deg);
    } else if (joint_name == "arm1_j1b") {
      moveJointInstant(1, 1, -angle_deg);
    } else if (joint_name == "arm1_j2a") {
      moveJointInstant(1, 2, angle_deg);
    } else if (joint_name == "arm1_j2b") {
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

// ================= SETUP =================

void setup() {
  Serial.begin(115200);
  
  // Hardware init - servos disabled on boot
  pinMode(OE_PIN, OUTPUT);
  digitalWrite(OE_PIN, HIGH);
  
  analogReadResolution(12);
  
  Wire.begin();
  pwm.begin();
  pwm.setPWMFreq(60);
  
  // IMU init
  if (!bno.begin()) {
    Serial.println("BNO055 not detected");
  } else {
    bno.setExtCrystalUse(true);
    Serial.println("BNO055 initialized");
  }
  
  // IMU covariance
  for (int i = 0; i < 9; i++) {
    imu_msg.orientation_covariance[i] = 0.0;
    imu_msg.angular_velocity_covariance[i] = 0.0;
    imu_msg.linear_acceleration_covariance[i] = 0.0;
  }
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
  
  for (int arm = 1; arm <= 2; arm++) {
    for (int joint = 1; joint <= 2; joint++) {
      moveJointInstant(arm, joint, 0);
    }
  }
  
  moveServoCamera(1, 90);
  moveServoCamera(2, 90);
  moveServoCamera(3, 90);
  
  delay(1000);
  
  // Initialize micro-ROS
  set_microros_transports();
  
  allocator = rcl_get_default_allocator();
  
  RCCHECK(rclc_support_init(&support, 0, NULL, &allocator));
  RCCHECK(rclc_node_init_default(&node, "teensy_robot_controller", "", &support));
  
  rmw_uros_sync_session(1000);
  
  // Create ONLY 2 publishers
  RCCHECK(rclc_publisher_init_default(
    &imu_publisher, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(sensor_msgs, msg, Imu),
    "/imu/data"));
    
  RCCHECK(rclc_publisher_init_default(
    &joint_state_publisher, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(sensor_msgs, msg, JointState),
    "/joint_states"));
  
  // Create ONLY 2 subscribers
  RCCHECK(rclc_subscription_init_default(
    &cmd_vel_subscriber, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(geometry_msgs, msg, Twist),
    "/cmd_vel"));
    
  RCCHECK(rclc_subscription_init_default(
    &joint_commands_subscriber, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(sensor_msgs, msg, JointState),
    "/joint_commands"));
  
  // Create executor with ONLY 2 handles
  RCCHECK(rclc_executor_init(&executor, &support.context, 2, &allocator));
  
  RCCHECK(rclc_executor_add_subscription(&executor, &cmd_vel_subscriber, &cmd_vel_msg, &cmd_vel_callback, ON_NEW_DATA));
  RCCHECK(rclc_executor_add_subscription(&executor, &joint_commands_subscriber, &joint_commands_msg, &joint_commands_callback, ON_NEW_DATA));
  
  // Initialize joint state message
  joint_state_msg.name.data = (rosidl_runtime_c__String*) malloc(4 * sizeof(rosidl_runtime_c__String));
  joint_state_msg.name.size = 4;
  joint_state_msg.name.capacity = 4;
  
  joint_state_msg.position.data = joint_positions;
  joint_state_msg.position.size = 4;
  joint_state_msg.position.capacity = 4;
  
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
  
  // Enable servos now that ROS is ready
  digitalWrite(OE_PIN, LOW);
  
  Serial.println("Teensy 4.1 MINIMAL micro-ROS Controller Ready!");
}

// ================= MAIN LOOP =================

void loop() {
  unsigned long current_time = millis();
  
  // Execute ROS2 callbacks
  rclc_executor_spin_some(&executor, RCL_MS_TO_NS(5));
  
  // Update camera sequence FSM
  updateCameraSequence();
  
  // Motor safety timeout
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
    
    rcl_publish(&joint_state_publisher, &joint_state_msg, NULL);
    last_joint_time = current_time;
  }
  
  // Serial commands for debugging
  if (Serial.available()) {
    String input = Serial.readStringUntil('\n');
    input.trim();
    
    if (input.equalsIgnoreCase("OPEN")) {
      startOpenSequence();
    } else if (input.equalsIgnoreCase("CLOSE")) {
      startCloseSequence();
    } else if (input.equalsIgnoreCase("STOP")) {
      stop_all_motors();
      cam_state = CAM_IDLE;
    }
  }
}

// ================= ERROR HANDLING =================

void error_loop() {
  emergency_stop();
  while(1) {
    digitalWrite(LED_BUILTIN, !digitalRead(LED_BUILTIN));
    delay(100);
  }
}
