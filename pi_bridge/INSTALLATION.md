# Raspberry Pi Bridge - Installation Guide

Complete step-by-step installation guide for setting up the Pi bridge software.

## Prerequisites

### Hardware
- Raspberry Pi 5 (4GB+ RAM recommended)
- MicroSD card (32GB+ recommended)
- Ethernet cable
- USB cable for Teensy 4.1
- Camera module

### Software
- Ubuntu 24.04.3 LTS for Raspberry Pi
- ROS2 Jazzy
- Python 3.10+

## Step 1: Install Ubuntu on Raspberry Pi

### Download Ubuntu
```bash
# Download from: https://ubuntu.com/download/raspberry-pi
# Use Raspberry Pi Imager or dd command
```

### Flash to SD Card
```bash
# Using Raspberry Pi Imager (recommended)
# Or using dd:
sudo dd if=ubuntu-24.04.3-preinstalled-server-arm64+raspi.img of=/dev/sdX bs=4M status=progress
```

### First Boot
```bash
# Default credentials:
# Username: ubuntu
# Password: ubuntu
# You'll be prompted to change password on first login
```

### Update System
```bash
sudo apt update
sudo apt upgrade -y
sudo reboot
```

## Step 2: Install ROS2 Jazzy

### Set Locale
```bash
sudo apt install locales
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
export LANG=en_US.UTF-8
```

### Setup Sources
```bash
sudo apt install software-properties-common
sudo add-apt-repository universe

sudo apt update && sudo apt install curl -y
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg

echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null
```

### Install ROS2
```bash
sudo apt update
sudo apt install ros-jazzy-desktop -y
sudo apt install ros-dev-tools -y
```

### Setup Environment
```bash
echo "source /opt/ros/jazzy/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

### Verify Installation
```bash
ros2 --version
# Should show: ros2 cli version jazzy
```

## Step 3: Install Python Dependencies

### Install pip
```bash
sudo apt install python3-pip -y
```

### Install Project Dependencies
```bash
cd ~/pi_bridge
pip3 install -r requirements.txt
```

### Install Additional ROS2 Python Packages
```bash
sudo apt install python3-colcon-common-extensions -y
sudo apt install ros-jazzy-cv-bridge -y
sudo apt install ros-jazzy-image-transport -y
```

## Step 4: Setup Camera

### Install Camera Tools
```bash
sudo apt install v4l-utils -y
```

### Test Camera
```bash
# List cameras
v4l2-ctl --list-devices

# Test camera (if using libcamera)
libcamera-hello

# Or test with OpenCV
python3 -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Camera FAIL')"
```

### Configure Camera Permissions
```bash
sudo usermod -a -G video $USER
# Logout and login again
```

## Step 5: Setup micro-ROS Agent

### Install micro-ROS
```bash
# Create workspace
mkdir -p ~/microros_ws/src
cd ~/microros_ws

# Clone micro-ROS
git clone -b jazzy https://github.com/micro-ROS/micro_ros_setup.git src/micro_ros_setup

# Build
colcon build
source install/setup.bash

# Create agent
ros2 run micro_ros_setup create_agent_ws.sh
ros2 run micro_ros_setup build_agent.sh
```

### Test micro-ROS Agent
```bash
# Run agent (will wait for Teensy connection)
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyACM0
```

## Step 6: Build ROS2 Workspace

### Create and Build Workspace
```bash
cd ~/pi_bridge/ros2_ws
colcon build --symlink-install
source install/setup.bash
```

### Add to bashrc
```bash
echo "source ~/pi_bridge/ros2_ws/install/setup.bash" >> ~/.bashrc
```

## Step 7: Configure Network

### Set Static IP (Optional but Recommended)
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
        addresses: [8.8.8.8, 8.8.4.4]
```

Apply:
```bash
sudo netplan apply
```

### Configure Firewall
```bash
# Allow ports 8000 and 8001
sudo ufw allow 8000/tcp
sudo ufw allow 8001/tcp
sudo ufw enable
```

## Step 8: Test Installation

### Test API Server
```bash
cd ~/pi_bridge
python3 api_server.py
```

In another terminal:
```bash
curl http://localhost:8000/health
# Should return: {"status":"healthy",...}
```

### Test ROS2 Nodes
```bash
# Terminal 1
ros2 run pi_bridge hardware_interface_node

# Terminal 2
ros2 topic list
# Should see topics like /cmd_vel, /imu/data, etc.
```

## Step 9: Setup Autostart (Optional)

### Create systemd Service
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
ExecStart=/usr/bin/python3 /home/ubuntu/pi_bridge/start_all.sh
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable:
```bash
sudo systemctl enable pi-bridge.service
sudo systemctl start pi-bridge.service
sudo systemctl status pi-bridge.service
```

## Step 10: Verify Complete Setup

### Checklist
- [ ] Ubuntu 24.04.3 installed and updated
- [ ] ROS2 Jazzy installed
- [ ] Python dependencies installed
- [ ] Camera working
- [ ] micro-ROS agent installed
- [ ] ROS2 workspace built
- [ ] Network configured
- [ ] API server starts without errors
- [ ] ROS2 nodes can be launched

### Test End-to-End
```bash
# Start everything
cd ~/pi_bridge
./start_all.sh

# From laptop, test connection
curl http://192.168.1.100:8000/health
```

## Troubleshooting

### ROS2 Not Found
```bash
source /opt/ros/jazzy/setup.bash
```

### Camera Permission Denied
```bash
sudo usermod -a -G video $USER
# Logout and login
```

### Port Already in Use
```bash
# Find process using port
sudo lsof -i :8000
# Kill it
sudo kill -9 <PID>
```

### micro-ROS Agent Not Connecting
```bash
# Check Teensy connection
ls /dev/ttyACM*
# Try different port
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyACM1
```

### High CPU Usage
- Reduce camera FPS in config.yaml
- Lower telemetry update rate
- Disable ML processing if not needed

## Next Steps

1. Connect Teensy 4.1 via USB
2. Flash Teensy with micro-ROS firmware
3. Test laptop-to-Pi communication
4. Integrate ML model
5. Full system test

## Support

For issues, check:
- ROS2 logs: `ros2 topic echo /rosout`
- API logs: Check terminal output
- System logs: `journalctl -u pi-bridge.service`

---

**Installation complete!** Your Raspberry Pi is now ready to bridge the laptop app with the robot hardware.
