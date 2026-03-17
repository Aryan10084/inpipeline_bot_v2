# Raspberry Pi Bridge Software

This is the bridge software that runs on the Raspberry Pi 5 to connect the laptop control application with the robot hardware (Teensy 4.1).

## Architecture

```
Laptop App (Windows)
    ↕ Ethernet (REST + WebSocket)
Pi Bridge (This Software)
    ↕ ROS2 Topics
ROS2 Nodes
    ↕ USB (micro-ROS)
Teensy 4.1
    ↕ Hardware
Sensors + Motors
```

## Components

### 1. API Bridge Server (`api_server.py`)
- FastAPI REST server
- WebSocket streaming server
- Handles commands from laptop
- Streams data to laptop

### 2. ROS2 Nodes
- `hardware_interface_node.py` - Talks to Teensy via micro-ROS
- `telemetry_node.py` - Aggregates sensor data
- `control_node.py` - Processes movement commands
- `video_stream_node.py` - Handles camera and ML processing
- `bridge_node.py` - Connects ROS2 to API server

## Installation

### Prerequisites
- Raspberry Pi 5 with Ubuntu 24.04.3
- ROS2 Jazzy installed
- Python 3.10+
- Camera connected

### Install Dependencies
```bash
cd pi_bridge
pip install -r requirements.txt
```

### Setup ROS2 Workspace
```bash
source /opt/ros/jazzy/setup.bash
colcon build
source install/setup.bash
```

## Running

### Start All Services
```bash
./start_all.sh
```

Or manually:

### 1. Start ROS2 Nodes
```bash
# Terminal 1: Hardware interface
ros2 run pi_bridge hardware_interface_node

# Terminal 2: Telemetry
ros2 run pi_bridge telemetry_node

# Terminal 3: Control
ros2 run pi_bridge control_node

# Terminal 4: Video stream
ros2 run pi_bridge video_stream_node
```

### 2. Start API Bridge
```bash
# Terminal 5: API server
python api_server.py
```

## Configuration

Edit `config.yaml` to configure:
- Network settings (IP, ports)
- Camera settings
- Sensor parameters
- ROS2 topic names

## Testing

### Test API Server
```bash
curl http://localhost:8000/health
```

### Test WebSocket
```bash
python test_websocket.py
```

### Test ROS2 Communication
```bash
ros2 topic list
ros2 topic echo /telemetry
```

## API Endpoints

### REST API (Port 8000)
- `GET /health` - Health check
- `POST /move` - Movement command
- `POST /stop` - Stop robot
- `POST /joint_control` - Joint control
- `POST /arm_control` - Arm commands
- `POST /calibrate/imu` - IMU calibration
- `POST /calibrate/motors` - Motor calibration
- `POST /calibrate/sensors` - Sensor calibration
- `GET /calibration/status` - Calibration status
- `POST /set/pipeline_diameter` - Set diameter
- `POST /capture_image` - Capture image

### WebSocket Streams (Port 8001)
- `/ws/video` - Video frames (MJPEG)
- `/ws/orientation` - Robot orientation
- `/ws/telemetry` - Sensor data
- `/ws/simulation` - Isaac Sim sync

## Troubleshooting

### Can't Connect from Laptop
- Check Pi IP address
- Verify firewall settings
- Test with `ping` from laptop

### ROS2 Nodes Not Starting
- Source ROS2: `source /opt/ros/jazzy/setup.bash`
- Check micro-ROS agent is running
- Verify Teensy is connected

### Camera Not Working
- Check camera connection: `v4l2-ctl --list-devices`
- Test camera: `raspistill -o test.jpg`
- Check permissions

### High CPU Usage
- Reduce video frame rate in config
- Lower telemetry update rate
- Check for memory leaks

## Next Steps

1. Install on Raspberry Pi
2. Configure network settings
3. Test API endpoints
4. Connect Teensy 4.1
5. Test with laptop app

## Support

See main project documentation for more details.
