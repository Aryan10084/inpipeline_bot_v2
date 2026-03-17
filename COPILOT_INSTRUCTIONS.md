# Complete Raspberry Pi Setup Instructions for GitHub Copilot

**Context**: I have Ubuntu 24.04.3 installed on Raspberry Pi 5. I need to set up the complete bridge software to connect my laptop control application to the robot hardware.

---

## TASK 1: Install ROS2 Jazzy

### Set up locale
```bash
sudo apt install locales
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
export LANG=en_US.UTF-8
```

### Add ROS2 repository
```bash
sudo apt install software-properties-common
sudo add-apt-repository universe
sudo apt update && sudo apt install curl -y
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null
```

### Install ROS2 Jazzy
```bash
sudo apt update
sudo apt install ros-jazzy-desktop -y
sudo apt install ros-dev-tools -y
```

### Setup environment
```bash
echo "source /opt/ros/jazzy/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

### Verify installation
```bash
ros2 --version
```
Expected output: `ros2 cli version jazzy`

---

## TASK 2: Install Python Dependencies

### Install pip and basic tools
```bash
sudo apt install python3-pip python3-venv -y
```

### Install project dependencies
Create `requirements.txt` with:
```
fastapi==0.109.0
uvicorn[standard]==0.27.0
websockets==12.0
python-multipart==0.0.6
opencv-python==4.9.0.80
numpy==1.26.3
Pillow==10.2.0
requests==2.31.0
aiofiles==23.2.1
pyyaml==6.0.1
python-dotenv==1.0.0
psutil==5.9.8
```

Install:
```bash
pip3 install -r requirements.txt
```

### Install ROS2 Python packages
```bash
sudo apt install python3-colcon-common-extensions -y
sudo apt install ros-jazzy-cv-bridge -y
sudo apt install ros-jazzy-image-transport -y
```

---

## TASK 3: Setup Camera

### Install camera tools
```bash
sudo apt install v4l-utils -y
```

### Test camera
```bash
v4l2-ctl --list-devices
python3 -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Camera FAIL')"
```

### Configure permissions
```bash
sudo usermod -a -G video $USER
```
Then logout and login again.

---

## TASK 4: Install micro-ROS Agent

### Create workspace
```bash
mkdir -p ~/microros_ws/src
cd ~/microros_ws
```

### Clone and build micro-ROS
```bash
git clone -b jazzy https://github.com/micro-ROS/micro_ros_setup.git src/micro_ros_setup
colcon build
source install/setup.bash
```

### Create and build agent
```bash
ros2 run micro_ros_setup create_agent_ws.sh
ros2 run micro_ros_setup build_agent.sh
```

### Add to bashrc
```bash
echo "source ~/microros_ws/install/setup.bash" >> ~/.bashrc
```

---

## TASK 5: Create Project Structure

### Create main project directory
```bash
mkdir -p ~/pi_bridge
cd ~/pi_bridge
```

### Create config.yaml
Create file `~/pi_bridge/config.yaml`:
```yaml
network:
  host: "0.0.0.0"
  rest_port: 8000
  websocket_port: 8001
  
camera:
  device: 0
  width: 640
  height: 480
  fps: 30
  mjpeg_quality: 85
  
video:
  stream_fps: 10
  enable_ml: false
  
telemetry:
  update_rate: 10
  buffer_size: 100
  
logging:
  level: "INFO"
  file: "/var/log/pi_bridge.log"
```

---

## TASK 6: Create API Server

Create file `~/pi_bridge/api_server.py`:

```python
#!/usr/bin/env python3
"""
FastAPI Server for Raspberry Pi Bridge
"""

import asyncio
import json
import logging
from datetime import datetime
from typing import Dict
import yaml

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load configuration
with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

# Create FastAPI app
app = FastAPI(title="Pipeline Robot Bridge API")

# Add CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request models
class MoveCommand(BaseModel):
    linear: float
    angular: float

class JointCommand(BaseModel):
    joint: str
    angle: int

class ArmCommand(BaseModel):
    command: str

class PipelineDiameter(BaseModel):
    diameter: float

# WebSocket manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, list] = {
            "video": [], "telemetry": [], "orientation": [], "simulation": []
        }
    
    async def connect(self, websocket: WebSocket, stream_type: str):
        await websocket.accept()
        self.active_connections[stream_type].append(websocket)
        logger.info(f"Client connected to {stream_type}")
    
    def disconnect(self, websocket: WebSocket, stream_type: str):
        self.active_connections[stream_type].remove(websocket)
        logger.info(f"Client disconnected from {stream_type}")

manager = ConnectionManager()

# Endpoints
@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/move")
async def move_robot(command: MoveCommand):
    logger.info(f"Move: linear={command.linear}, angular={command.angular}")
    # TODO: Publish to ROS2 /cmd_vel
    return {"status": "ok", "linear": command.linear, "angular": command.angular}

@app.post("/stop")
async def stop_robot():
    logger.info("Stop command")
    # TODO: Publish stop to ROS2
    return {"status": "ok"}

@app.post("/joint_control")
async def control_joint(command: JointCommand):
    logger.info(f"Joint: {command.joint} = {command.angle}°")
    if command.joint not in ["J1A", "J2A", "J1B", "J2B"]:
        raise HTTPException(400, "Invalid joint")
    if not -55 <= command.angle <= 55:
        raise HTTPException(400, "Angle out of range")
    # TODO: Publish to ROS2 joint topic
    return {"status": "ok", "joint": command.joint, "angle": command.angle}

@app.post("/arm_control")
async def control_arm(command: ArmCommand):
    logger.info(f"Arm: {command.command}")
    valid = ["INIT_ARMS", "RESET_ARMS", "OPEN_ARMS", "CLOSE_ARMS"]
    if command.command not in valid:
        raise HTTPException(400, "Invalid command")
    # TODO: Publish to ROS2
    return {"status": "ok", "command": command.command}

@app.post("/calibrate/imu")
async def calibrate_imu():
    logger.info("IMU calibration started")
    # TODO: Start calibration
    return {"status": "ok"}

@app.post("/calibrate/motors")
async def calibrate_motors():
    logger.info("Motor calibration started")
    # TODO: Start calibration
    return {"status": "ok"}

@app.post("/calibrate/sensors")
async def calibrate_sensors():
    logger.info("Sensor calibration started")
    # TODO: Start calibration
    return {"status": "ok"}

@app.get("/calibration/status")
async def get_calibration_status():
    return {"status": "idle", "progress": 0}

@app.post("/set/pipeline_diameter")
async def set_diameter(data: PipelineDiameter):
    logger.info(f"Diameter: {data.diameter} mm")
    return {"status": "ok", "diameter": data.diameter}

@app.post("/capture_image")
async def capture_image():
    logger.info("Image capture")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return {"status": "ok", "filename": f"capture_{timestamp}.jpg"}

# WebSocket endpoints
@app.websocket("/ws/video")
async def ws_video(websocket: WebSocket):
    await manager.connect(websocket, "video")
    try:
        while True:
            await asyncio.sleep(0.1)
    except WebSocketDisconnect:
        manager.disconnect(websocket, "video")

@app.websocket("/ws/telemetry")
async def ws_telemetry(websocket: WebSocket):
    await manager.connect(websocket, "telemetry")
    try:
        while True:
            await asyncio.sleep(0.1)
    except WebSocketDisconnect:
        manager.disconnect(websocket, "telemetry")

@app.websocket("/ws/orientation")
async def ws_orientation(websocket: WebSocket):
    await manager.connect(websocket, "orientation")
    try:
        while True:
            await asyncio.sleep(0.1)
    except WebSocketDisconnect:
        manager.disconnect(websocket, "orientation")

@app.websocket("/ws/simulation")
async def ws_simulation(websocket: WebSocket):
    await manager.connect(websocket, "simulation")
    try:
        while True:
            await asyncio.sleep(0.1)
    except WebSocketDisconnect:
        manager.disconnect(websocket, "simulation")

# Run server
if __name__ == "__main__":
    uvicorn.run(
        "api_server:app",
        host=config['network']['host'],
        port=config['network']['rest_port'],
        reload=False
    )
```

Make executable:
```bash
chmod +x ~/pi_bridge/api_server.py
```

---

## TASK 7: Create ROS2 Workspace

### Create workspace structure
```bash
mkdir -p ~/pi_bridge/ros2_ws/src/pi_bridge
cd ~/pi_bridge/ros2_ws/src/pi_bridge
```

### Create package.xml
Create file `~/pi_bridge/ros2_ws/src/pi_bridge/package.xml`:
```xml
<?xml version="1.0"?>
<package format="3">
  <name>pi_bridge</name>
  <version>1.0.0</version>
  <description>Pi bridge for pipeline robot</description>
  <maintainer email="your@email.com">Your Name</maintainer>
  <license>MIT</license>
  <buildtool_depend>ament_python</buildtool_depend>
  <depend>rclpy</depend>
  <depend>std_msgs</depend>
  <depend>sensor_msgs</depend>
  <depend>geometry_msgs</depend>
  <export>
    <build_type>ament_python</build_type>
  </export>
</package>
```

### Create setup.py
Create file `~/pi_bridge/ros2_ws/src/pi_bridge/setup.py`:
```python
from setuptools import setup

package_name = 'pi_bridge'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Your Name',
    maintainer_email='your@email.com',
    description='Pi bridge package',
    license='MIT',
    entry_points={
        'console_scripts': [
            'hardware_interface_node = pi_bridge.hardware_interface_node:main',
            'telemetry_node = pi_bridge.telemetry_node:main',
        ],
    },
)
```

### Create package directory
```bash
mkdir -p ~/pi_bridge/ros2_ws/src/pi_bridge/pi_bridge
touch ~/pi_bridge/ros2_ws/src/pi_bridge/pi_bridge/__init__.py
mkdir -p ~/pi_bridge/ros2_ws/src/pi_bridge/resource
touch ~/pi_bridge/ros2_ws/src/pi_bridge/resource/pi_bridge
```

### Build workspace
```bash
cd ~/pi_bridge/ros2_ws
colcon build --symlink-install
source install/setup.bash
```

### Add to bashrc
```bash
echo "source ~/pi_bridge/ros2_ws/install/setup.bash" >> ~/.bashrc
```

---

## TASK 8: Configure Network

### Set static IP (optional)
```bash
sudo nano /etc/netplan/50-cloud-init.yaml
```

Add:
```yaml
network:
  version: 2
  ethernets:
    eth0:
      dhcp4: no
      addresses:
        - 192.168.1.100/24
      gateway4: 192.168.1.1
      nameservers:
        addresses: [8.8.8.8]
```

Apply:
```bash
sudo netplan apply
```

### Configure firewall
```bash
sudo ufw allow 8000/tcp
sudo ufw allow 8001/tcp
sudo ufw enable
```

---

## TASK 9: Test API Server

### Start server
```bash
cd ~/pi_bridge
python3 api_server.py
```

### Test locally (in another terminal)
```bash
curl http://localhost:8000/health
```

Expected output:
```json
{"status":"healthy","timestamp":"..."}
```

### Test from laptop
From your laptop:
```bash
curl http://192.168.1.100:8000/health
```

---

## TASK 10: Create Startup Script

Create file `~/pi_bridge/start_all.sh`:
```bash
#!/bin/bash
echo "Starting Pi Bridge..."

# Source ROS2
source /opt/ros/jazzy/setup.bash
source ~/pi_bridge/ros2_ws/install/setup.bash

# Start micro-ROS agent (if Teensy connected)
# ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyACM0 &

# Start API server
cd ~/pi_bridge
python3 api_server.py
```

Make executable:
```bash
chmod +x ~/pi_bridge/start_all.sh
```

---

## TASK 11: Create Systemd Service (Optional)

Create file `/etc/systemd/system/pi-bridge.service`:
```bash
sudo nano /etc/systemd/system/pi-bridge.service
```

Add:
```ini
[Unit]
Description=Pipeline Robot Pi Bridge
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/pi_bridge
ExecStart=/home/ubuntu/pi_bridge/start_all.sh
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable pi-bridge.service
sudo systemctl start pi-bridge.service
sudo systemctl status pi-bridge.service
```

---

## VERIFICATION CHECKLIST

After completing all tasks, verify:

- [ ] ROS2 Jazzy installed: `ros2 --version`
- [ ] Python packages installed: `pip3 list | grep fastapi`
- [ ] Camera working: `v4l2-ctl --list-devices`
- [ ] micro-ROS agent built: `ls ~/microros_ws/install`
- [ ] ROS2 workspace built: `ls ~/pi_bridge/ros2_ws/install`
- [ ] API server starts: `python3 ~/pi_bridge/api_server.py`
- [ ] Health check works: `curl http://localhost:8000/health`
- [ ] Laptop can connect: `curl http://<pi-ip>:8000/health`

---

## TROUBLESHOOTING

### ROS2 not found
```bash
source /opt/ros/jazzy/setup.bash
```

### Camera permission denied
```bash
sudo usermod -a -G video $USER
# Logout and login
```

### Port already in use
```bash
sudo lsof -i :8000
sudo kill -9 <PID>
```

### Python module not found
```bash
pip3 install -r requirements.txt
```

---

## NEXT STEPS

After completing this setup:

1. **Test laptop connection**:
   - Open laptop control app
   - Set Pi IP in settings
   - Disable demo mode
   - Connect

2. **Implement ROS2 nodes**:
   - Create hardware_interface_node.py
   - Create telemetry_node.py
   - Create control_node.py
   - Create video_stream_node.py

3. **Connect Teensy**:
   - Flash micro-ROS firmware
   - Connect via USB
   - Test communication

4. **Integrate ML model**:
   - Copy trained model to Pi
   - Update video processing
   - Test inference

---

## ESTIMATED TIME

- ROS2 Installation: 30 minutes
- Python setup: 15 minutes
- micro-ROS: 20 minutes
- Project setup: 20 minutes
- Testing: 15 minutes

**Total: ~1.5-2 hours**

---

## SUCCESS CRITERIA

✅ Setup is complete when:
- API server runs without errors
- Health endpoint returns success
- Laptop can connect to Pi
- Commands are logged on Pi
- No Python import errors
- ROS2 commands work

---

**END OF INSTRUCTIONS**

Copy these commands one section at a time and execute them on your Raspberry Pi. Each task builds on the previous one, so complete them in order.
