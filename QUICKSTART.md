# Quick Start Guide

## Installation (First Time Only)

1. **Install Python** (if not already installed)
   - Download Python 3.10+ from python.org
   - Make sure to check "Add Python to PATH" during installation

2. **Install Dependencies**
   - Double-click `install.bat`
   - Wait for installation to complete

## Running the Application

### Option 1: Demo Mode (No Hardware)
Perfect for testing the UI without the robot.

1. Double-click `run.bat`
2. Go to **File → Settings**
3. Check "Demo Mode (No Hardware)"
4. Click "Save"
5. Go to **Connection → Connect**

You'll see:
- Animated video feed with moving graphics
- Real-time telemetry graphs updating
- Orientation display changing
- All UI features working

### Option 2: With Real Hardware

1. Connect laptop to Raspberry Pi via Ethernet
2. Double-click `run.bat`
3. Go to **File → Settings**
4. Enter your Pi's IP address (e.g., 192.168.1.100)
5. Uncheck "Demo Mode"
6. Click "Save"
7. Go to **Connection → Connect**

## Using the Application

### Calibration Tab
1. Enter pipeline diameter in mm
2. Click "Set Diameter"
3. Click "Calibrate All" to run full calibration
4. Wait for completion
5. Check results in the status panel

### Dashboard Tab
- **Video Feed**: Live camera view from robot
- **Control Buttons**: 
  - ↑ Forward
  - ↓ Backward
  - ← Rotate Left
  - → Rotate Right
  - STOP (red button for emergency stop)
- **Speed Sliders**: Adjust linear and angular speed
- **Capture Image**: Save current frame
- **Orientation Display**: Shows robot tilt and rotation

### Telemetry Tab
Real-time graphs showing:
- IMU orientation (roll, pitch, yaw)
- Encoder counts (left/right wheels)
- Gas sensor (PPM)
- Temperature (°C)
- Pressure (Pa)
- Battery voltage (V)

## Troubleshooting

### "Cannot connect to robot"
- Check Ethernet cable
- Verify Pi IP address in settings
- Make sure Pi bridge software is running
- Try demo mode to test if UI works

### Application won't start
- Make sure Python is installed
- Run `install.bat` again
- Check if all dependencies installed correctly

### Video not showing
- In demo mode: Should show animated test pattern
- With hardware: Check Pi camera and video stream

## Next Steps

After testing the laptop app:
1. Set up Raspberry Pi with ROS2 Jazzy
2. Install Pi bridge software (to be developed)
3. Configure Teensy 4.1 with micro-ROS
4. Connect all hardware
5. Run full system test

## Tips

- Use demo mode to familiarize yourself with the interface
- Adjust speed sliders before moving the robot
- Always test STOP button before operations
- Monitor battery voltage in telemetry tab
- Capture images during inspection for later review

## Support

For issues or questions, refer to:
- README.md for detailed documentation
- ui_software_spec.md for system architecture
- Check connection status in bottom-right corner
