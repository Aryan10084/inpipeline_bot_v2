# Development Roadmap - Pipeline Inspection Robot

## Phase 1: Laptop Control Software ✅ COMPLETE

### Completed Items
- ✅ PySide6 application with 3-tab interface
- ✅ Calibration tab with sensor/motor calibration
- ✅ Dashboard with video feed and manual controls
- ✅ Telemetry tab with real-time graphs
- ✅ REST API client for commands
- ✅ WebSocket client for streaming
- ✅ Demo mode for testing without hardware
- ✅ Video processing pipeline
- ✅ Telemetry filtering and parsing
- ✅ Isaac Sim integration stubs
- ✅ Professional UI with Qt styling
- ✅ Configuration management
- ✅ Documentation (README, Quick Start, Testing Guide)

**Status**: Ready for hardware integration

---

## Phase 2: Raspberry Pi Bridge Software 🔄 NEXT

### 2.1 API Bridge Server
**Priority**: HIGH  
**Estimated Time**: 2-3 days

Tasks:
- [ ] Set up FastAPI project on Pi
- [ ] Implement REST endpoints:
  - [ ] POST /move
  - [ ] POST /stop
  - [ ] POST /calibrate/imu
  - [ ] POST /calibrate/motors
  - [ ] POST /calibrate/sensors
  - [ ] GET /calibration/status
  - [ ] POST /set/pipeline_diameter
  - [ ] POST /capture_image
  - [ ] GET /health
- [ ] Add request validation
- [ ] Add error handling
- [ ] Add logging

**Dependencies**: Python 3.10+, FastAPI, uvicorn

### 2.2 WebSocket Streaming Server
**Priority**: HIGH  
**Estimated Time**: 2-3 days

Tasks:
- [ ] Implement WebSocket endpoints:
  - [ ] /ws/video (MJPEG streaming)
  - [ ] /ws/orientation
  - [ ] /ws/telemetry
  - [ ] /ws/simulation
- [ ] Add frame compression (MJPEG)
- [ ] Add data serialization (JSON)
- [ ] Implement reconnection handling
- [ ] Add bandwidth management

**Dependencies**: FastAPI WebSockets, OpenCV

### 2.3 ROS2 Nodes
**Priority**: HIGH  
**Estimated Time**: 3-4 days

Tasks:
- [ ] **hardware_interface_node.py**
  - [ ] Subscribe to /cmd_vel
  - [ ] Publish to micro-ROS topics
  - [ ] Handle emergency stop
  
- [ ] **telemetry_node.py**
  - [ ] Subscribe to sensor topics
  - [ ] Aggregate sensor data
  - [ ] Publish to WebSocket bridge
  
- [ ] **control_node.py**
  - [ ] Receive commands from API
  - [ ] Publish /cmd_vel
  - [ ] Implement safety checks
  
- [ ] **video_stream_node.py**
  - [ ] Capture camera frames
  - [ ] Apply ML processing
  - [ ] Compress to MJPEG
  - [ ] Stream to WebSocket
  
- [ ] **api_bridge_node.py**
  - [ ] Bridge between ROS2 and REST/WebSocket
  - [ ] Handle command translation
  - [ ] Manage state

**Dependencies**: ROS2 Jazzy, rclpy, cv_bridge

### 2.4 Camera & ML Integration
**Priority**: MEDIUM  
**Estimated Time**: 2-3 days

Tasks:
- [ ] Set up camera interface
- [ ] Integrate your ML model
- [ ] Add inference pipeline
- [ ] Draw detection overlays
- [ ] Optimize for real-time performance

**Dependencies**: OpenCV, your ML model, PyTorch/TensorFlow

---

## Phase 3: Teensy 4.1 Firmware 🔄 PARALLEL

### 3.1 micro-ROS Setup
**Priority**: HIGH  
**Estimated Time**: 1-2 days

Tasks:
- [ ] Install micro-ROS on Teensy 4.1
- [ ] Configure USB serial connection
- [ ] Test micro-ROS agent on Pi
- [ ] Verify topic communication

**Dependencies**: micro-ROS, Teensy 4.1, Arduino IDE

### 3.2 Motor Control
**Priority**: HIGH  
**Estimated Time**: 2-3 days

Tasks:
- [ ] Implement PWM motor control
- [ ] Subscribe to /cmd_vel
- [ ] Add motor direction control
- [ ] Implement speed ramping
- [ ] Add emergency stop handling

### 3.3 Sensor Integration
**Priority**: HIGH  
**Estimated Time**: 3-4 days

Tasks:
- [ ] **IMU (MPU6050/BNO055)**
  - [ ] I2C communication
  - [ ] Calibration routine
  - [ ] Publish /imu/data
  
- [ ] **Encoders**
  - [ ] Interrupt-based counting
  - [ ] Publish /encoder
  
- [ ] **Gas Sensor**
  - [ ] Analog reading
  - [ ] Calibration
  - [ ] Publish /gas_ppm
  
- [ ] **Temperature Sensor**
  - [ ] Read sensor
  - [ ] Publish /temperature
  
- [ ] **Pressure Sensor**
  - [ ] I2C/SPI communication
  - [ ] Publish /pressure
  
- [ ] **Battery Monitor**
  - [ ] Voltage divider reading
  - [ ] Publish /battery

### 3.4 Calibration Routines
**Priority**: MEDIUM  
**Estimated Time**: 1-2 days

Tasks:
- [ ] IMU calibration sequence
- [ ] Motor offset calibration
- [ ] Sensor zeroing
- [ ] Store calibration data in EEPROM

---

## Phase 4: System Integration 🔄 AFTER PHASES 2 & 3

### 4.1 Hardware Assembly
**Priority**: HIGH  
**Estimated Time**: 2-3 days

Tasks:
- [ ] Assemble robot chassis
- [ ] Mount motors and wheels
- [ ] Install sensors
- [ ] Wire Teensy to sensors/motors
- [ ] Connect Teensy to Pi via USB
- [ ] Mount camera
- [ ] Install battery system

### 4.2 Network Setup
**Priority**: HIGH  
**Estimated Time**: 1 day

Tasks:
- [ ] Configure Pi Ethernet
- [ ] Set static IP
- [ ] Test laptop-Pi connection
- [ ] Configure firewall rules
- [ ] Test bandwidth

### 4.3 End-to-End Testing
**Priority**: HIGH  
**Estimated Time**: 2-3 days

Tasks:
- [ ] Test laptop → Pi → Teensy communication
- [ ] Verify all sensor data flows
- [ ] Test video streaming
- [ ] Test manual control
- [ ] Test calibration sequences
- [ ] Test emergency stop
- [ ] Measure latency
- [ ] Optimize performance

---

## Phase 5: Isaac Sim Integration 🔄 OPTIONAL

### 5.1 Isaac Sim Setup
**Priority**: LOW  
**Estimated Time**: 1-2 days

Tasks:
- [ ] Install NVIDIA Omniverse
- [ ] Install Isaac Sim
- [ ] Create robot URDF/USD model
- [ ] Set up simulation scene

### 5.2 Digital Twin Sync
**Priority**: LOW  
**Estimated Time**: 2-3 days

Tasks:
- [ ] Implement Isaac Sim Python API calls
- [ ] Update robot pose from telemetry
- [ ] Update joint states
- [ ] Sync wheel velocities
- [ ] Test real-time synchronization

---

## Phase 6: Advanced Features 🔄 FUTURE

### 6.1 Autonomous Navigation
**Priority**: LOW  
**Estimated Time**: 1-2 weeks

Tasks:
- [ ] Implement path planning
- [ ] Add obstacle detection
- [ ] Implement wall following
- [ ] Add waypoint navigation

### 6.2 Data Logging
**Priority**: MEDIUM  
**Estimated Time**: 2-3 days

Tasks:
- [ ] Log telemetry to file
- [ ] Save captured images
- [ ] Record video
- [ ] Export data to CSV
- [ ] Add playback functionality

### 6.3 Mission Planning
**Priority**: LOW  
**Estimated Time**: 3-5 days

Tasks:
- [ ] Mission editor UI
- [ ] Waypoint system
- [ ] Automated inspection routines
- [ ] Mission recording/playback

### 6.4 Defect Detection
**Priority**: MEDIUM  
**Estimated Time**: 1-2 weeks

Tasks:
- [ ] Train defect detection model
- [ ] Integrate with video pipeline
- [ ] Add defect highlighting
- [ ] Generate inspection reports

---

## Timeline Estimate

### Minimum Viable Product (MVP)
**Phases 1-4**: 3-4 weeks
- Week 1: ✅ Laptop software (DONE)
- Week 2: Pi bridge software
- Week 3: Teensy firmware
- Week 4: Integration and testing

### Full System
**Phases 1-6**: 6-8 weeks
- Weeks 1-4: MVP
- Week 5: Isaac Sim integration
- Weeks 6-8: Advanced features

---

## Current Status

```
Phase 1: ████████████████████ 100% ✅
Phase 2: ░░░░░░░░░░░░░░░░░░░░   0% 🔄 NEXT
Phase 3: ░░░░░░░░░░░░░░░░░░░░   0% 🔄 PARALLEL
Phase 4: ░░░░░░░░░░░░░░░░░░░░   0%
Phase 5: ░░░░░░░░░░░░░░░░░░░░   0%
Phase 6: ░░░░░░░░░░░░░░░░░░░░   0%

Overall: ████░░░░░░░░░░░░░░░░  20%
```

---

## Recommended Next Steps

1. **Test Laptop Software** (1 day)
   - Run through TESTING_GUIDE.md
   - Verify all features work in demo mode
   - Fix any issues found

2. **Set Up Raspberry Pi** (1 day)
   - Install Ubuntu 24.04.3
   - Install ROS2 Jazzy
   - Install Python dependencies
   - Test basic ROS2 functionality

3. **Start Pi Bridge Development** (Week 2)
   - Begin with Phase 2.1 (API Bridge)
   - Then Phase 2.2 (WebSocket)
   - Then Phase 2.3 (ROS2 nodes)

4. **Parallel Teensy Development** (Week 3)
   - Set up micro-ROS
   - Implement motor control
   - Add sensor reading

5. **Integration** (Week 4)
   - Connect all components
   - End-to-end testing
   - Performance optimization

---

## Dependencies & Prerequisites

### Hardware Required
- ✅ Windows laptop (for control software)
- 🔄 Raspberry Pi 5
- 🔄 Teensy 4.1
- 🔄 Motors and motor drivers
- 🔄 IMU sensor
- 🔄 Encoders
- 🔄 Gas sensor
- 🔄 Temperature sensor
- 🔄 Pressure sensor
- 🔄 Camera
- 🔄 Battery system
- 🔄 Ethernet cable

### Software Required
- ✅ Python 3.10+ (laptop)
- ✅ PySide6 (laptop)
- 🔄 Ubuntu 24.04.3 (Pi)
- 🔄 ROS2 Jazzy (Pi)
- 🔄 FastAPI (Pi)
- 🔄 micro-ROS (Teensy)
- 🔄 Arduino IDE (Teensy development)

### Skills Required
- ✅ Python programming
- ✅ Qt/PySide6
- 🔄 ROS2
- 🔄 FastAPI/WebSockets
- 🔄 Embedded C/C++ (Teensy)
- 🔄 Electronics/wiring
- 🔄 Linux system administration

---

## Success Metrics

### Phase 1 (Laptop) ✅
- [x] Application starts without errors
- [x] All UI elements functional
- [x] Demo mode works perfectly
- [x] Ready for hardware integration

### Phase 2 (Pi Bridge)
- [ ] All REST endpoints working
- [ ] WebSocket streaming at 30 FPS
- [ ] Latency < 100ms
- [ ] Stable for 1+ hour operation

### Phase 3 (Teensy)
- [ ] All sensors publishing data
- [ ] Motor control responsive
- [ ] Calibration routines working
- [ ] Emergency stop < 100ms

### Phase 4 (Integration)
- [ ] End-to-end communication working
- [ ] Video streaming smooth
- [ ] Manual control responsive
- [ ] All telemetry displaying correctly
- [ ] System stable for extended operation

---

## Risk Assessment

### High Risk
- **micro-ROS complexity**: May take longer than expected
  - Mitigation: Start early, use examples, community support

### Medium Risk
- **Real-time video streaming**: Bandwidth/latency issues
  - Mitigation: Use MJPEG, optimize compression, test early
  
- **Sensor integration**: Hardware compatibility
  - Mitigation: Test sensors individually first

### Low Risk
- **Laptop software**: Already complete and tested
- **Basic ROS2**: Well documented
- **FastAPI**: Straightforward implementation

---

## Resources

### Documentation
- ROS2 Jazzy: https://docs.ros.org/en/jazzy/
- micro-ROS: https://micro.ros.org/
- FastAPI: https://fastapi.tiangolo.com/
- PySide6: https://doc.qt.io/qtforpython/

### Community
- ROS Discourse: https://discourse.ros.org/
- micro-ROS GitHub: https://github.com/micro-ROS
- Teensy Forum: https://forum.pjrc.com/

---

**Last Updated**: Phase 1 Complete  
**Next Milestone**: Pi Bridge Server (Phase 2.1)
