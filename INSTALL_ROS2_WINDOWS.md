# Install ROS2 on Windows for Pipeline Robot Control

## Option 1: Full ROS2 Installation (Recommended)

### Step 1: Install ROS2 Humble on Windows

1. **Download ROS2 Humble for Windows:**
   - Go to: https://docs.ros.org/en/humble/Installation/Windows-Install-Binary.html
   - Download the latest ROS2 Humble Windows installer

2. **Install ROS2:**
   ```cmd
   # Run the installer as Administrator
   # Choose installation directory (default: C:\dev\ros2_humble)
   ```

3. **Setup Environment:**
   ```cmd
   # Add to your system PATH or run this each time:
   call C:\dev\ros2_humble\local_setup.bat
   ```

### Step 2: Install Python ROS2 Packages

```cmd
# Install required ROS2 Python packages
pip install rclpy
pip install geometry-msgs
pip install std-msgs  
pip install sensor-msgs
```

### Step 3: Test ROS2 Installation

```cmd
# Test ROS2 is working
ros2 --help

# Test Python ROS2
python -c "import rclpy; print('ROS2 Python OK')"
```

### Step 4: Run Your App with ROS2

```cmd
# Now run your app - it will use real ROS2
python main.py
```

**You should see:** `"ROS2 client started successfully"` instead of mock mode.

---

## Option 2: Network ROS2 (No Installation Needed)

If you don't want to install ROS2 on Windows, use network communication:

### Step 1: Use Network Client

The app can send ROS2 commands over network to your robot (Raspberry Pi with ROS2).

### Step 2: Robot Setup (Raspberry Pi)

Your robot needs:
```bash
# On Raspberry Pi - install ROS2 Humble
sudo apt update
sudo apt install ros-humble-desktop
sudo apt install python3-rclpy
sudo apt install ros-humble-geometry-msgs
sudo apt install ros-humble-std-msgs
sudo apt install ros-humble-sensor-msgs
```

### Step 3: Network Bridge

Create a network bridge that receives HTTP/WebSocket commands and converts to ROS2.

---

## Option 3: Keep Mock Mode (Testing Only)

**Current setup works for:**
- Testing the interface
- Developing the GUI
- Configuring PWM values
- Learning the controls

**Mock mode shows:**
```
MOCK ROS2: cmd_vel - linear_x=0.5, angular_z=0.0
MOCK ROS2: motor_pwm - 150
MOCK ROS2: camera_pan - 45.0°
```

---

## Recommendation

**For Development/Testing:** Keep mock mode - it works great!

**For Real Robot Control:** Install ROS2 on Windows (Option 1)

**For Production:** Use network bridge (Option 2) - robot has ROS2, laptop sends network commands

---

## Quick Test

Try the PWM dialog in mock mode:
1. Click "PWM Settings" button
2. Adjust values
3. Click "Test Forward" 
4. Check console for: `MOCK ROS2: cmd_vel - linear_x=0.3, angular_z=0.0`

The interface is fully functional - mock mode just prints instead of sending real ROS2 messages!