# Quick Reference - New Features

## 🎮 Keyboard Shortcuts

| Key | Action | Tab |
|-----|--------|-----|
| ↑ | Forward | Dashboard, Joint Control |
| ↓ | Backward | Dashboard, Joint Control |
| ← | Turn Left | Dashboard, Joint Control |
| → | Turn Right | Dashboard, Joint Control |
| Space | Emergency Stop | Dashboard, Joint Control |

**Note**: Keys auto-stop robot when released!

---

## 🎛️ Joint Control Quick Guide

### Joint Names
- **J1A** = Arm 1, Joint 1
- **J2A** = Arm 1, Joint 2
- **J1B** = Arm 2, Joint 1
- **J2B** = Arm 2, Joint 2

### Preset Angles
- **Center** = 0°
- **+45°** = 45 degrees positive
- **-45°** = 45 degrees negative

### Mirror Arms Mode
- ☑️ **Enabled**: Both arms move together
- ☐ **Disabled**: Arms move independently

### Auto-Reset
- Sliders automatically return to 0° when you release them
- Prevents accidental sustained positions

---

## 📊 Diagnostics Tab - What to Monitor

### Critical Indicators
| Indicator | Good | Warning | Critical |
|-----------|------|---------|----------|
| Connection | Green | - | Red |
| Main Battery | >23V | 20-23V | <20V |
| System Voltage | 4.8-5.2V | 4.5-4.8V | <4.5V |
| Total Current | <2A | 2-3A | >3A |
| Error Count | 0 | 1-5 | >5 |

### Hardware Status
- **Green ●** = Online and working
- **Gray ●** = Unknown status
- **Red ●** = Offline or error

---

## 🔧 Troubleshooting

### Joint Control Not Working
1. Check connection status (bottom right)
2. Verify "Connected" is green
3. Check command log for errors
4. Try demo mode first

### Keyboard Controls Not Responding
1. Make sure you're on Dashboard or Joint Control tab
2. Click on the window to ensure it has focus
3. Check if another application is capturing keys

### Sliders Not Resetting
1. This is normal - they reset when you **release** the mouse
2. If stuck, click the "Center" button

### Diagnostics Showing All Red
1. Enable demo mode: File → Settings → Demo Mode
2. Click Connection → Connect
3. Should turn green in demo mode

---

## 📈 Telemetry Sensors

### What Each Sensor Means

| Sensor | Unit | Normal Range | Purpose |
|--------|------|--------------|---------|
| Roll | degrees | ±30° | Robot tilt left/right |
| Pitch | degrees | ±30° | Robot tilt forward/back |
| Yaw | degrees | 0-360° | Robot heading/direction |
| Enc L/R | counts | varies | Wheel rotation |
| Gas | PPM | 0-1000 | Gas detection |
| Temperature | °C | 20-35° | Ambient temp |
| Pressure | Pa | ~101325 | Atmospheric pressure |
| Battery | V | 10-12.6 | Battery voltage |
| Humidity | % | 30-70% | Air humidity |
| Current | A | 0-3 | Power consumption |

---

## ⚙️ Settings

### Demo Mode
- **ON**: Simulates robot without hardware
- **OFF**: Connects to real robot

### Pi IP Address
- Default: `192.168.1.100`
- Change to match your Raspberry Pi's IP

---

## 🎯 Common Tasks

### Task: Test UI Without Robot
1. File → Settings
2. Enable "Demo Mode"
3. Save
4. Connection → Connect
5. Explore all tabs!

### Task: Control Individual Joint
1. Go to "Joint Control" tab
2. Move slider for desired joint
3. Or click preset button
4. Watch command log
5. Slider resets when released

### Task: Monitor System Health
1. Go to "Diagnostics" tab
2. Check all indicators are green
3. Monitor voltage progress bars
4. Watch current draw
5. Review system log

### Task: Calibrate Robot
1. Go to "Calibration" tab
2. Set pipeline diameter
3. Click "Calibrate All"
4. Wait for completion
5. Check results

### Task: View Sensor Data
1. Go to "Telemetry" tab
2. Watch real-time graphs
3. Check current values at top
4. Monitor for anomalies

---

## 🚨 Emergency Procedures

### Emergency Stop
1. **Click red STOP button** on Dashboard
2. **Or press Space bar**
3. **Or press any arrow key and release**

### Connection Lost
1. Check Ethernet cable
2. Verify Pi IP in settings
3. Try Connection → Disconnect
4. Then Connection → Connect

### Robot Behaving Strangely
1. Click STOP immediately
2. Go to Diagnostics tab
3. Check error count
4. Review system log
5. Check voltage/current levels

---

## 💡 Pro Tips

1. **Use keyboard controls** for faster driving
2. **Enable Mirror Arms** when you want synchronized movement
3. **Watch the command log** to debug issues
4. **Monitor current draw** to prevent overload
5. **Check diagnostics regularly** for early warning signs
6. **Use demo mode** to learn the interface safely
7. **Preset buttons** are faster than dragging sliders
8. **Auto-reset sliders** prevent accidental sustained positions

---

## 📞 Quick Help

### Can't Connect?
- Check demo mode setting
- Verify Pi IP address
- Check Ethernet connection
- Try demo mode first

### Sliders Not Working?
- Check connection status
- Try clicking preset buttons
- Check command log for errors

### No Video Feed?
- Normal in demo mode (shows animation)
- With hardware: check camera connection
- Check Pi video stream is running

### Graphs Not Updating?
- Check connection status
- Verify WebSocket is connected
- Try reconnecting

---

## 🎓 Learning Path

1. **Start with Demo Mode** - Learn interface safely
2. **Try Dashboard** - Basic movement controls
3. **Explore Joint Control** - Individual joint control
4. **Check Telemetry** - Understand sensor data
5. **Review Diagnostics** - System health monitoring
6. **Run Calibration** - Prepare for real operation
7. **Connect Real Robot** - Disable demo mode
8. **Start Operations** - You're ready!

---

## 📚 More Information

- **README.md** - Complete documentation
- **FEATURES_ADDED.md** - Detailed feature descriptions
- **WEB_GUI_COMPARISON.md** - Comparison with web GUI
- **TESTING_GUIDE.md** - Testing procedures
- **QUICKSTART.md** - Getting started guide

---

**Remember**: When in doubt, enable demo mode and experiment! It's safe and helps you learn the interface.
