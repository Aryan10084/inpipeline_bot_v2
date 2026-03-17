# Robot Hardware Specification

Complete hardware configuration for the Pipeline Inspection Robot.

---

## Hardware Overview

### Main Components
- **Microcontroller**: Teensy 4.1 (micro-ROS)
- **Single Board Computer**: Raspberry Pi 5 (ROS2 Jazzy)
- **Motor Driver**: Cytron Dual Channel Motor Driver
- **IMU**: BNO055 9-axis sensor
- **Camera**: USB/CSI Camera with ML processing

---

## 1. ARM SYSTEM (4 Joints Total)

### Arm Configuration
- **2 Arms** (Arm A and Arm B)
- **2 Joints per arm** (J1 and J2)
- **2 Servos per joint** (facing opposite directions)

### Joint Details

#### Arm A
**Joint 1A (J1A)**:
- Servo 1: Rotates clockwise
- Servo 2: Rotates counter-clockwise (opposite)
- **Control**: Both servos get same angle but opposite direction
- **Range**: -55° to +55°

**Joint 2A (J2A)**:
- Servo 1: Rotates clockwise
- Servo 2: Rotates counter-clockwise (opposite)
- **Control**: Both servos get same angle but opposite direction
- **Range**: -55° to +55°

#### Arm B
**Joint 1B (J1B)**:
- Servo 1: Rotates clockwise
- Servo 2: Rotates counter-clockwise (opposite)
- **Control**: Both servos get same angle but opposite direction
- **Range**: -55° to +55°

**Joint 2B (J2B)**:
- Servo 1: Rotates clockwise
- Servo 2: Rotates counter-clockwise (opposite)
- **Control**: Both servos get same angle but opposite direction
- **Range**: -55° to +55°

### Control Logic
```
When command is: J1A = 45°
  Servo 1 (J1A_S1) = 45°
  Servo 2 (J1A_S2) = -45° (opposite)
```

---

## 2. CAMERA MECHANISM (3 Joints)

### Camera Joint Configuration
- **3 Servos** (S1, S2, S3)
- **Sequential operation** required
- **Two modes**: Open and Close

### Camera Servo Positions

#### CLOSE CAMERA SEQUENCE
Execute in this order:
```
1. S2 → 90°
2. S1 → 90°
3. S3 → 120°
4. S2 → 150°
5. S3 → 50°
6. S2 → 170°
```

#### OPEN CAMERA SEQUENCE
Execute in this order:
```
1. S3 → 90°
2. S2 → 130°
3. S3 → 120°
4. S2 → 85°
5. S3 → 150°
6. S1 → 180°
7. S2 → 115°
```

### Timing
- **Delay between steps**: 500ms (adjustable)
- **Total sequence time**: ~3-4 seconds

---

## 3. DRIVE SYSTEM

### Motor Configuration
- **1 Dual Channel Cytron Motor Driver**
- **3 Motors Total**:
  - 1 Center motor (forward/backward)
  - 2 End motors (rotation)

### Motor Channels

#### Channel 1: Forward/Backward Motion
- **Motor**: Center motor
- **Control**: PWM + Direction
- **Function**: 
  - Forward: DIR=HIGH, PWM=0-255
  - Backward: DIR=LOW, PWM=0-255
  - Stop: PWM=0

#### Channel 2: Rotation (Clockwise/Counter-clockwise)
- **Motors**: 2 end motors (wired together)
- **Control**: PWM + Direction
- **Function**:
  - Clockwise: DIR=HIGH, PWM=0-255
  - Counter-clockwise: DIR=LOW, PWM=0-255
  - Stop: PWM=0

### Cytron Control Pins (Teensy)
```
Channel 1 (Forward/Backward):
  - PWM Pin: Pin X
  - DIR Pin: Pin Y

Channel 2 (Rotation):
  - PWM Pin: Pin Z
  - DIR Pin: Pin W
```

---

## 4. SENSORS

### BNO055 IMU
- **Type**: 9-axis absolute orientation sensor
- **Interface**: I2C
- **Data**: Roll, Pitch, Yaw, Acceleration, Gyro, Magnetometer
- **Update Rate**: 100 Hz
- **Calibration**: Required on startup

### Pressure Sensor
- **Attached to**: BNO055 board
- **Type**: Barometric pressure
- **Interface**: I2C (shared with BNO055)
- **Data**: Atmospheric pressure (Pa)
- **Use**: Pipeline depth/altitude measurement

### Battery Monitoring
**Voltage Sensor**:
- **Measures**: Battery voltage
- **Range**: 0-25V (6S LiPo)
- **Interface**: Analog input (Teensy)
- **Pin**: A0

**Current Sensor**:
- **Measures**: Current draw
- **Range**: 0-30A
- **Interface**: Analog input (Teensy)
- **Pin**: A1
- **Use**: Power consumption monitoring

---

## 5. CAMERA & LIGHTING

### Camera
- **Type**: USB/CSI Camera
- **Resolution**: 640x480 (configurable)
- **Frame Rate**: 30 FPS
- **ML Processing**: On Raspberry Pi
- **Connection**: USB to Raspberry Pi

### Lighting System
- **Control**: Relay module
- **Interface**: Digital output (Teensy)
- **Pin**: Digital Pin X
- **Function**:
  - HIGH = Lights ON
  - LOW = Lights OFF
- **Power**: Separate power supply through relay

---

## 6. CONTROL MODES

### Manual Mode
- **Control**: Via laptop GUI
- **Features**:
  - Manual movement (forward/backward/rotate)
  - Manual joint control
  - Camera open/close
  - Lights on/off

### Autonomous Mode
- **Control**: Pre-programmed sequences
- **Features**:
  - Automatic navigation
  - Obstacle avoidance
  - Automatic inspection
  - Data collection

### Mode Switching
- **GUI Button**: "Manual" / "Autonomous"
- **Safety**: Emergency stop works in both modes
- **Default**: Manual mode on startup

---

## 7. TEENSY PIN ASSIGNMENTS

### PWM Outputs (Motors)
```
Pin 2:  Channel 1 PWM (Forward/Backward)
Pin 3:  Channel 1 DIR (Forward/Backward)
Pin 4:  Channel 2 PWM (Rotation)
Pin 5:  Channel 2 DIR (Rotation)
```

### Servo Outputs (Arms)
```
Pin 6:  J1A Servo 1
Pin 7:  J1A Servo 2
Pin 8:  J2A Servo 1
Pin 9:  J2A Servo 2
Pin 10: J1B Servo 1
Pin 11: J1B Servo 2
Pin 12: J2B Servo 1
Pin 13: J2B Servo 2
```

### Servo Outputs (Camera)
```
Pin 14: Camera S1
Pin 15: Camera S2
Pin 16: Camera S3
```

### I2C (Sensors)
```
Pin 18: SDA (BNO055 + Pressure)
Pin 19: SCL (BNO055 + Pressure)
```

### Analog Inputs (Battery)
```
Pin A0: Battery Voltage
Pin A1: Battery Current
```

### Digital Outputs (Lights)
```
Pin 17: Relay Control (Lights)
```

---

## 8. POWER SYSTEM

### Battery
- **Type**: 6S LiPo (22.2V nominal)
- **Capacity**: TBD
- **Voltage Range**: 21.0V - 25.2V
- **Low Voltage Cutoff**: 21.0V

### Power Distribution
```
Battery (22.2V)
  ├─> Cytron Motor Driver (motors)
  ├─> 5V Regulator → Raspberry Pi
  ├─> 5V Regulator → Teensy 4.1
  ├─> 5V Regulator → Servos
  └─> Relay → Lights
```

---

## 9. COMMUNICATION ARCHITECTURE

```
Laptop (Windows)
    ↕ WiFi (REST + WebSocket)
Raspberry Pi 5 (ROS2 Jazzy)
    ↕ USB Serial (micro-ROS)
Teensy 4.1 (micro-ROS)
    ↕ Hardware Pins
Motors, Servos, Sensors
```

---

## 10. SAFETY FEATURES

### Emergency Stop
- **Trigger**: Stop button in GUI or Space key
- **Action**:
  - All motors → 0 PWM
  - All servos → hold position
  - Mode → Manual
  - Lights → OFF

### Low Battery Protection
- **Threshold**: 21.0V
- **Warning**: 21.5V (yellow indicator)
- **Action**: Reduce motor power, alert user

### Overcurrent Protection
- **Threshold**: 25A
- **Action**: Emergency stop, alert user

### Watchdog Timer
- **Timeout**: 2 seconds
- **Action**: If no command received, emergency stop

---

## 11. CALIBRATION REQUIREMENTS

### IMU Calibration
- **When**: On startup or when requested
- **Process**: 
  1. Place robot on level surface
  2. Keep stationary for 10 seconds
  3. Store calibration offsets

### Servo Calibration
- **When**: First time setup
- **Process**:
  1. Move each servo to 0°, 90°, 180°
  2. Verify positions
  3. Store trim values

### Motor Calibration
- **When**: First time setup
- **Process**:
  1. Test forward/backward at different speeds
  2. Test rotation at different speeds
  3. Store speed curves

---

## 12. OPERATIONAL LIMITS

### Movement
- **Max Speed**: 0.5 m/s (configurable)
- **Max Rotation**: 1.0 rad/s (configurable)
- **Acceleration**: 0.5 m/s² (configurable)

### Joints
- **Max Angle**: ±55°
- **Max Speed**: 60°/s
- **Min Update**: 20ms

### Camera
- **Sequence Time**: 3-4 seconds
- **Min Interval**: 5 seconds between operations

---

## Summary

**Total Components**:
- 11 Servos (8 arm + 3 camera)
- 3 Motors (1 drive + 2 rotation)
- 1 IMU (BNO055)
- 1 Pressure sensor
- 2 Battery sensors (voltage + current)
- 1 Camera
- 1 Relay (lights)
- 1 Cytron dual channel driver
- 1 Teensy 4.1
- 1 Raspberry Pi 5

**Control Modes**: Manual + Autonomous  
**Communication**: WiFi (Laptop-Pi) + USB Serial (Pi-Teensy)  
**Power**: 6S LiPo (22.2V)

---

This specification will be used to create the ROS2 nodes and Teensy firmware.
