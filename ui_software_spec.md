# Pipeline Inspection Robot — Laptop Control Software Specification
### **For AI Agent (Kiro) – Generate Complete Software Using This Document**
---
# 🧱 1. SYSTEM OVERVIEW
This document defines the **entire architecture, design, communication protocols, UI logic, and software requirements** for building the **Laptop Ground Control Software** for the **Pipeline Inspection Robot**.

This software will run on **Windows** and will **NOT run ROS2 locally**.  
It communicates with the robot’s **Raspberry Pi 5 (ROS2 Jazzy)** over **Ethernet** using a custom API bridge.

The robot hardware structure:
```
Laptop UI App (Windows)
        │ Ethernet (TCP/WebSocket)
        ▼
Raspberry Pi 5 (Ubuntu 24.04.3, ROS2 Jazzy)
        │ USB (micro-ROS Agent)
        ▼
Teensy 4.1 (micro-ROS Firmware)
        │
Sensors + Motors
```
Isaac Sim runs on the laptop and stays in sync with the real robot.

---
# 🧠 2. SOFTWARE STACK CHOICE (IMPORTANT)
We must choose between **Electron** and **PySide6 (Qt for Python)**.

## ✔ Recommended: **PySide6 (Qt)**
Reasons:
- Native Python integration
- Easy ML feed (OpenCV → Qt)
- Easy Isaac Sim API integration
- No browser overhead
- Professional robotics UIs use Qt
- Runs offline reliably

Electron is good for UI but bad for:
- Real‑time streaming
- 3D robotics
- Isaac Sim integration
- Video handling

Therefore, **PySide6 is the final choice** for this product.

---
# 🌀 3. HIGH-LEVEL LAPTOP SOFTWARE ARCHITECTURE
The application contains **three modules**:
```
UI Layer (Qt / PySide6)
Networking Layer (TCP/WebSocket Client)
Isaac Sim Integration Layer
Telemetry Processor
Video Feed Processor
Control Logic Layer
```
All run inside one Python application.

---
# 🧱 4. UI STRUCTURE (TABS)
The application has **3 major tabs**:

```
[ Calibration ]   [ Dashboard ]   [ Telemetry ]
```

---
## TAB 1 — CALIBRATION
Purpose: Calibrate sensors + motors before beginning operations.

### UI Elements
- Button: **Calibrate IMU**
- Button: **Calibrate Motors**
- Button: **Sensor Zeroing**
- Input: Pipeline Diameter
- Status Panel: Calibration Progress + Results

### API Calls to Pi
```
POST /calibrate/imu
POST /calibrate/motors
POST /calibrate/sensors
GET /calibration/status
```

### Data Returned
```
{ status: "running", progress: 62 }
{ status: "complete", imu_offset: {...}, motor_offsets: {...} }
```

---
## TAB 2 — MAIN DASHBOARD
The primary operational interface.

### UI Components
- **Live ML Camera Feed** (OpenCV to Qt widget)
- **Robot 3D Orientation Viewer** (Qt3D or embedded Isaac viewport)
- **Digital Twin Sync (Isaac Sim)**
- **Manual Motion Control Panel**
  - Forward / Backward
  - Rotate Left / Right
  - Stop
- **Capture Image Button**
- **Mission Status Box**
- **Connection Status Indicator**

### API WebSocket Data Incoming
```
/camera/frame
/orientation
/telemetry
/simulation_sync
```

### API Commands Outgoing
```
POST /move {linear: x, angular: z}
POST /stop
POST /capture_image
```

---
## TAB 3 — TELEMETRY
This tab displays everything measurable in the robot.

### UI Components
Real‑time graphs using PyQtGraph:
- Motor RPM
- Gas PPM levels
- Temperature
- Pressure
- Battery Voltage
- Encoder counts
- IMU roll/pitch/yaw

### Incoming Data (WebSocket)
```
{
  imu: {roll, pitch, yaw},
  encL: number,
  encR: number,
  gas: ppm,
  temp: celsius,
  pressure: pascal,
  battery: voltage,
}
```

---
# 🛰️ 5. ISAAC SIM INTEGRATION (DIGITAL TWIN)
Isaac Sim runs on laptop.  
Laptop app connects to Isaac using:
- Isaac Sim Python API
- ROS2 Bridge **disabled** (since laptop does not run ROS)
- Custom TCP or local Python bindings

### Data Flow
Robot sends orientation + wheel speed → Pi → Laptop → Isaac Sim.

Your software should:
1. Connect to Isaac Sim via Python
2. Update robot joint states
3. Update robot orientation
4. Move robot reference frame in simulation

Example interface:
```python
def update_sim_state(orientation, position, velocity):
    isaac_api.update_robot_pose(...)
```

---
# 🔗 6. NETWORK COMMUNICATION PROTOCOL
Communication will be between:
**Laptop App ↔ Pi bridge node**.

Raspberry Pi runs:
- ROS2 nodes for hardware
- **REST + WebSocket API bridge** (Python FastAPI recommended)

## ✔ Communication Type:
### **WebSocket** for live streams:
- Orientation
- ML feed
- Telemetry
- Simulation sync

### **HTTP (REST)** for commands:
- Move
- Stop
- Calibration
- Capture image
- Set parameters

---
# 📡 7. API DESIGN (VERY IMPORTANT)
## 7.1 REST Endpoints (Laptop → Pi)
```
POST /move
{ "linear": float, "angular": float }

POST /stop

POST /capture_image

POST /calibrate/imu
POST /calibrate/motors
POST /calibrate/sensors

POST /set/pipeline_diameter
{ "diameter": mm }
```

## 7.2 WebSocket Streams (Pi → Laptop)
```
/ws/video            → raw/encoded frames
/ws/orientation      → {roll, pitch, yaw}
/ws/telemetry        → sensor packet
/ws/simulation       → Isaac state data
```

---
# 🤖 8. RASPBERRY PI — INTERNAL ROS2 ARCHITECTURE
The Pi runs **ROS2 Jazzy** and performs all robot logic.

### Nodes on Pi
```
hardware_interface_node.py        → talks to Teensy
telemetry_node.py                 → aggregates sensor data
control_node.py                   → interprets commands
video_stream_node.py              → compresses camera frames
api_bridge_node.py                → WebSocket + HTTP server
isaac_sync_node.py                → publishes sim state
```

### Pi → Teensy micro-ROS Topics
```
/cmd_vel
/calibration_commands
```

### Teensy → Pi ROS2 Topics
```
/imu/data
/encoder
/gas_ppm
/temperature
/pressure
/battery
```

---
# 🛠️ 9. TEENSY 4.1 — micro-ROS FIRMWARE REQUIREMENTS
The Teensy firmware must:
- Subscribe to `/cmd_vel` (PWM output)
- Publish IMU data
- Publish encoders
- Publish analog sensors
- Handle emergency stop
- Implement calibration routines
- Return packets at fixed rate (20–50 Hz)

---
# 🧩 10. COMPLETE LAPTOP APP FOLDER STRUCTURE (PySide6)
```
laptop_app/
├── main.py
├── ui/
│   ├── main_window.py
│   ├── calibration_tab.py
│   ├── dashboard_tab.py
│   ├── telemetry_tab.py
│   ├── widgets/
│   │   ├── video_widget.py
│   │   ├── orientation_widget.py
│   │   ├── graph_widget.py
├── networking/
│   ├── api_client.py
│   ├── ws_client.py
├── simulation/
│   ├── isaac_bridge.py
├── processing/
│   ├── telemetry_parser.py
│   ├── video_decoder.py
│   ├── orientation_filter.py
├── assets/
│   ├── icons/
│   └── styles.qss
└── config/
    ├── settings.json
    └── robot_profile.json
```

---
# 🎬 11. EVENT LOOP ARCHITECTURE
```
Qt UI Thread
   │
   ├── periodic timers → update UI
   ├── signals/slots → dispatch commands
   │
Networking Thread
   ├── WebSocket receiver
   ├── REST sender
   │
Processing Thread
   ├── Video decoding
   ├── Telemetry filtering
   │
Isaac Thread
   ├── Update 3D robot state
```

---
# 🎯 12. WORKFLOW SUMMARY (Product Behavior)
1. User opens the application
2. App connects to Pi via Ethernet
3. WebSocket begins streaming:
   - ML video feed
   - Orientation
   - Telemetry
4. Isaac Sim is launched or embedded
5. User performs calibration
6. User begins operation
7. Robot moves based on dashboard commands
8. Telemetry + simulation update continuously

---
# 🏁 13. DELIVERABLES EXPECTED FROM AI AGENT
The AI agent (Kiro) should generate:

## ✔ Full PySide6 application
- Tabbed UI
- Custom widgets
- Styling
- Settings persistence

## ✔ Networking module
- WebSocket async client
- REST client
- Reconnection logic

## ✔ Video pipeline
- Frame decoding
- ML overlay support
- Frame rendering in Qt

## ✔ Telemetry pipeline
- Sensor fusion
- Graph updates

## ✔ Isaac Sim integration
- Python API wrapper
- Real-time state syncing

## ✔ Pi-side bridge code
- FastAPI server
- WebSocket streaming service
- ROS2 bridge handlers

## ✔ ROS2 nodes on Pi
- Hardware interface
- Control node
- Telemetry aggregator

---
# 📝 14. END OF SPECIFICATION
This markdown contains **full context** for building the entire software system.  
Give this to Kiro — an AI agent — to generate the full implementation.

If additional components or refinements are needed, append new sections to this document.

