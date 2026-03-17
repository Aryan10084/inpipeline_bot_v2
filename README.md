# Pipeline Inspection Robot - Control Software

Ground control station software for pipeline inspection robot built with PySide6.

## Features

- **5-Tab Interface**
  - Dashboard: Live video feed, manual control, orientation display
  - Joint Control: Individual servo/joint control with presets and mirror mode
  - Calibration: Sensor and motor calibration
  - Telemetry: Real-time sensor graphs (9+ sensors)
  - Diagnostics: System health monitoring and hardware status

- **Real-time Communication**
  - REST API for commands
  - WebSocket for live data streaming
  - Demo mode for testing without hardware

- **Isaac Sim Integration**
  - Digital twin synchronization (placeholder for future implementation)

## Installation

### Prerequisites

- Python 3.10 or higher
- Windows OS

### Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure settings:
Edit `config/settings.json` to set your Raspberry Pi IP address.

## Running the Application

### Demo Mode (No Hardware Required)

```bash
python main.py
```

Then go to **File → Settings** and enable "Demo Mode".

### With Hardware

1. Ensure Raspberry Pi is connected via Ethernet
2. Set correct IP in settings
3. Run the application:
```bash
python main.py
```

## Project Structure

```
laptop_app/
├── main.py                      # Application entry point
├── ui/
│   ├── main_window.py          # Main window with tabs
│   ├── dashboard_tab.py        # Main control dashboard
│   ├── joint_control_tab.py    # Joint/servo control (NEW)
│   ├── calibration_tab.py      # Calibration interface
│   ├── telemetry_tab.py        # Telemetry graphs (enhanced)
│   ├── diagnostics_tab.py      # System diagnostics (NEW)
│   └── widgets/
│       ├── video_widget.py     # Video display widget
│       └── orientation_widget.py # 3D orientation display
├── networking/
│   ├── api_client.py           # REST API client (enhanced)
│   └── ws_client.py            # WebSocket client (enhanced)
├── simulation/
│   └── isaac_bridge.py         # Isaac Sim integration
├── processing/
│   ├── telemetry_parser.py    # Telemetry filtering
│   └── video_decoder.py       # Video decoding
└── config/
    ├── settings.json           # Application settings
    └── robot_profile.json      # Robot configuration
```

## Usage

### Calibration Tab

1. Set pipeline diameter
2. Click "Calibrate All" or individual calibration buttons
3. Wait for calibration to complete
4. Check results in the status panel

### Dashboard Tab

1. View live camera feed
2. Use arrow buttons or keyboard arrows for manual control
3. Adjust speed with sliders
4. Monitor robot orientation
5. Capture images with "Capture Image" button

### Joint Control Tab

1. Control individual joints (J1A, J2A, J1B, J2B)
2. Use sliders with ±55° range
3. Quick preset buttons (0°, ±45°)
4. Enable "Mirror Arms" to synchronize dual arms
5. Sliders auto-reset to 0° on release
6. View command log

### Diagnostics Tab

1. Monitor system uptime and connection status
2. View hardware status (Pi, Teensy, Camera, IMU)
3. Track voltage readings with progress bars
4. Monitor current draw per joint
5. View error count and data rate
6. Check system log

### Telemetry Tab

- View real-time sensor data with graphs
- Monitor IMU orientation (roll, pitch, yaw)
- Track encoder counts (left/right wheels)
- Check environmental sensors (gas, temperature, pressure, humidity)
- Monitor battery voltage
- Track total current draw
- View odometry (X, Y, Z position)

## Configuration

### Settings (config/settings.json)

- `pi_ip`: Raspberry Pi IP address
- `pi_port`: REST API port (default: 8000)
- `websocket_port`: WebSocket port (default: 8001)
- `demo_mode`: Enable demo mode without hardware
- `pipeline_diameter`: Default pipeline diameter in mm
- `video_quality`: MJPEG quality (0-100)
- `telemetry_update_rate`: Telemetry update rate in Hz

### Robot Profile (config/robot_profile.json)

- Robot specifications
- Sensor ranges
- Physical parameters

## API Endpoints (Raspberry Pi)

### REST API

- `POST /move` - Send movement command
- `POST /stop` - Stop robot
- `POST /joint_control` - Control individual joint (NEW)
- `POST /arm_control` - Arm commands (INIT, RESET, OPEN, CLOSE) (NEW)
- `POST /calibrate/imu` - Calibrate IMU
- `POST /calibrate/motors` - Calibrate motors
- `POST /calibrate/sensors` - Zero sensors
- `GET /calibration/status` - Get calibration status
- `POST /set/pipeline_diameter` - Set pipeline diameter
- `POST /capture_image` - Capture image

### WebSocket Streams

- `/ws/video` - Video frames (MJPEG)
- `/ws/orientation` - Robot orientation
- `/ws/telemetry` - Sensor data
- `/ws/simulation` - Isaac Sim sync data

## Troubleshooting

### Cannot connect to robot

1. Check Ethernet connection
2. Verify Pi IP address in settings
3. Ensure Pi bridge software is running
4. Try demo mode to test UI

### Video not displaying

1. Check WebSocket connection
2. Verify video stream is running on Pi
3. Check firewall settings

### Telemetry not updating

1. Verify WebSocket connection
2. Check telemetry stream on Pi
3. Ensure sensors are connected

## New Features (Added from Web GUI Analysis)

- ✅ Joint Control tab with individual servo control
- ✅ Mirror Arms mode for synchronized dual arm control
- ✅ Auto-reset sliders (return to 0° on release)
- ✅ Preset angle buttons (0°, ±45°)
- ✅ Command log display
- ✅ Keyboard controls (arrow keys + space)
- ✅ System Diagnostics tab
- ✅ Hardware status monitoring
- ✅ Voltage monitoring with progress bars
- ✅ Current monitoring per joint
- ✅ Humidity sensor support
- ✅ Odometry display (X, Y, Z)
- ✅ Error count tracking
- ✅ Uptime display
- ✅ Data rate monitoring

## Future Enhancements

- [ ] Implement actual WebSocket connection (currently demo mode only)
- [ ] Add Isaac Sim integration when installed
- [ ] Add mission recording/playback
- [ ] Add autonomous navigation mode
- [ ] Add defect detection overlay
- [ ] Add data logging and export
- [ ] Add joystick/gamepad support

## License

Proprietary - Pipeline Inspection Robot Project
