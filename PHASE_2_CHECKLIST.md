# Phase 2: Raspberry Pi Bridge - Checklist

## 📋 Complete Checklist

### Prerequisites
- [ ] Raspberry Pi 5 (4GB+ RAM)
- [ ] MicroSD card (32GB+)
- [ ] Ethernet cable
- [ ] USB cable for Teensy
- [ ] Camera module
- [ ] Laptop with working control app

---

## Step 1: Hardware Setup (30 minutes)
- [ ] Flash Ubuntu 24.04.3 to SD card
- [ ] Insert SD card into Pi
- [ ] Connect Ethernet cable (Pi to laptop or router)
- [ ] Connect camera module
- [ ] Power on Pi
- [ ] Login (ubuntu/ubuntu, change password)
- [ ] Note Pi's IP address: `ip addr show`

---

## Step 2: System Setup (1 hour)
- [ ] Update system: `sudo apt update && sudo apt upgrade -y`
- [ ] Reboot: `sudo reboot`
- [ ] Set static IP (optional): Edit `/etc/netplan/50-cloud-init.yaml`
- [ ] Test network: `ping 8.8.8.8`
- [ ] Test from laptop: `ping <pi-ip>`

---

## Step 3: Install ROS2 Jazzy (30 minutes)
- [ ] Set locale
- [ ] Add ROS2 repository
- [ ] Install ROS2: `sudo apt install ros-jazzy-desktop -y`
- [ ] Install dev tools: `sudo apt install ros-dev-tools -y`
- [ ] Add to bashrc: `echo "source /opt/ros/jazzy/setup.bash" >> ~/.bashrc`
- [ ] Source: `source ~/.bashrc`
- [ ] Verify: `ros2 --version`

---

## Step 4: Copy Pi Bridge Software (5 minutes)
- [ ] From laptop, copy files:
  ```bash
  scp -r pi_bridge ubuntu@<pi-ip>:~/
  ```
- [ ] Or use USB drive / git clone
- [ ] Verify files copied: `ls ~/pi_bridge`

---

## Step 5: Install Dependencies (15 minutes)
- [ ] Install pip: `sudo apt install python3-pip -y`
- [ ] Install Python packages:
  ```bash
  cd ~/pi_bridge
  pip3 install -r requirements.txt
  ```
- [ ] Install ROS2 Python packages:
  ```bash
  sudo apt install python3-colcon-common-extensions -y
  sudo apt install ros-jazzy-cv-bridge -y
  ```

---

## Step 6: Setup Camera (10 minutes)
- [ ] Install tools: `sudo apt install v4l-utils -y`
- [ ] List cameras: `v4l2-ctl --list-devices`
- [ ] Test camera:
  ```bash
  python3 -c "import cv2; cap = cv2.VideoCapture(0); print('OK' if cap.isOpened() else 'FAIL')"
  ```
- [ ] Add user to video group: `sudo usermod -a -G video $USER`
- [ ] Logout and login again

---

## Step 7: Install micro-ROS Agent (20 minutes)
- [ ] Create workspace: `mkdir -p ~/microros_ws/src`
- [ ] Clone micro-ROS:
  ```bash
  cd ~/microros_ws
  git clone -b jazzy https://github.com/micro-ROS/micro_ros_setup.git src/micro_ros_setup
  ```
- [ ] Build:
  ```bash
  colcon build
  source install/setup.bash
  ```
- [ ] Create agent:
  ```bash
  ros2 run micro_ros_setup create_agent_ws.sh
  ros2 run micro_ros_setup build_agent.sh
  ```

---

## Step 8: Build ROS2 Workspace (10 minutes)
- [ ] Build workspace:
  ```bash
  cd ~/pi_bridge/ros2_ws
  colcon build --symlink-install
  ```
- [ ] Source: `source install/setup.bash`
- [ ] Add to bashrc:
  ```bash
  echo "source ~/pi_bridge/ros2_ws/install/setup.bash" >> ~/.bashrc
  ```

---

## Step 9: Test API Server (5 minutes)
- [ ] Start server:
  ```bash
  cd ~/pi_bridge
  python3 api_server.py
  ```
- [ ] In another terminal, test:
  ```bash
  curl http://localhost:8000/health
  ```
- [ ] From laptop, test:
  ```bash
  curl http://<pi-ip>:8000/health
  ```
- [ ] Should see: `{"status":"healthy",...}`

---

## Step 10: Configure Laptop App (2 minutes)
- [ ] Open laptop app
- [ ] Go to File → Settings
- [ ] Set Pi IP: `<pi-ip>`
- [ ] Uncheck "Demo Mode"
- [ ] Save
- [ ] Click Connection → Connect
- [ ] Should connect successfully!

---

## Step 11: Test Basic Communication (5 minutes)
- [ ] On Pi: API server should be running
- [ ] On laptop: App should be connected
- [ ] Try movement buttons on laptop
- [ ] Check Pi terminal for log messages
- [ ] Try joint control sliders
- [ ] Verify commands are received

---

## Troubleshooting

### Can't Connect from Laptop
- [ ] Check Pi IP: `ip addr show`
- [ ] Ping Pi from laptop: `ping <pi-ip>`
- [ ] Check firewall: `sudo ufw status`
- [ ] Allow ports: `sudo ufw allow 8000/tcp && sudo ufw allow 8001/tcp`

### API Server Won't Start
- [ ] Check Python version: `python3 --version` (should be 3.10+)
- [ ] Install dependencies again: `pip3 install -r requirements.txt`
- [ ] Check port in use: `sudo lsof -i :8000`

### Camera Not Working
- [ ] Check connection: `v4l2-ctl --list-devices`
- [ ] Check permissions: `groups` (should include "video")
- [ ] Reboot Pi: `sudo reboot`

### ROS2 Not Found
- [ ] Source ROS2: `source /opt/ros/jazzy/setup.bash`
- [ ] Check installation: `ros2 --version`

---

## Next Phase: ROS2 Nodes Implementation

After completing this checklist, you'll need to:
1. Implement the 5 ROS2 nodes
2. Connect Teensy 4.1
3. Flash Teensy firmware
4. Integrate ML model
5. Full system test

---

## Time Estimate

- **Hardware Setup**: 30 min
- **System Setup**: 1 hour
- **ROS2 Installation**: 30 min
- **Software Setup**: 1 hour
- **Testing**: 30 min

**Total**: ~3.5 hours

---

## Success Criteria

✅ **Phase 2 Complete When**:
- [ ] Pi is running Ubuntu 24.04.3
- [ ] ROS2 Jazzy is installed
- [ ] API server starts without errors
- [ ] Laptop app can connect to Pi
- [ ] Commands are received on Pi
- [ ] Health check returns success

---

## Resources

- **Installation Guide**: `pi_bridge/INSTALLATION.md`
- **API Documentation**: `pi_bridge/README.md`
- **Summary**: `PI_BRIDGE_SUMMARY.md`
- **ROS2 Docs**: https://docs.ros.org/en/jazzy/

---

**Good luck with Phase 2!** 🚀
