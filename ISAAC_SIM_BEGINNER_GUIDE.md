# Isaac Sim 5.1.0 Complete Beginner Setup Guide

Step-by-step guide to connect Isaac Sim 5.1.0 with your pipeline robot GUI.

---

## Step 1: First Launch of Isaac Sim

### Launch Isaac Sim:
1. **Find Isaac Sim** in Start Menu or Desktop
2. **Double-click** to launch (will take 2-3 minutes first time)
3. **Wait for complete startup** - you'll see the main Isaac Sim interface
4. **Don't close it** - keep it running in background

### What You'll See:
- Isaac Sim main window with 3D viewport
- Menu bar at top
- Property panels on sides
- This is normal - Isaac Sim is now ready!

---

## Step 2: Install Python Packages for Integration

### Open Command Prompt as Administrator:
1. **Press Windows + R**
2. **Type**: `cmd`
3. **Press Ctrl + Shift + Enter** (runs as admin)

### Install Required Packages:
```bash
# Navigate to Isaac Sim Python
cd "C:\Users\%USERNAME%\AppData\Local\ov\pkg\isaac-sim-5.1.0"

# Install packages using Isaac Sim's Python
python.bat -m pip install websocket-client
python.bat -m pip install numpy
python.bat -m pip install PySide6
```

**Expected Output:**
```
Successfully installed websocket-client-1.x.x
Successfully installed numpy-1.x.x
Successfully installed PySide6-6.x.x
```

---

## Step 3: Fix Your Robot URDF

Your current URDF has joint limits set to 0, which won't work in Isaac Sim.

### Create Fixed URDF:
```bash
# In your project folder
copy "sony urdf\sony urdf\urdf\sony urdf.urdf" "sony urdf\sony urdf\urdf\sony_robot_fixed.urdf"
```

### Edit the Fixed URDF:
Open `sony_robot_fixed.urdf` in any text editor and replace ALL instances of:
```xml
<limit
  lower="0"
  upper="0"
  effort="0"
  velocity="0" />
```

With:
```xml
<limit
  lower="-1.57"
  upper="1.57"
  effort="100"
  velocity="2.0" />
```

**Save the file** when done.

---

## Step 4: Update Isaac Bridge for Version 5.1.0

The Isaac Sim API changed in version 5.1.0. Let me update the bridge:

### Updated Isaac Bridge Code:
```python
# This will be updated automatically in your isaac_bridge.py
```

---

## Step 5: Test Isaac Sim Connection

### Keep Isaac Sim Running:
- **Don't close Isaac Sim** - it should be running in background
- You should see the Isaac Sim window with 3D viewport

### Test Your GUI:
1. **Open Command Prompt** in your project folder
2. **Run**: `python main.py`
3. **Go to "Isaac Sim" tab**
4. **Click "Connect to Isaac Sim"**

### Expected Results:
- Status changes to "Connected" (green)
- Isaac Sim window shows your robot model
- Joint sliders control the robot in 3D
- Data stream shows live updates

---

## Step 6: Troubleshooting Common Issues

### Issue 1: "Failed to connect to Isaac Sim"
**Solution:**
```bash
# Check if Isaac Sim is running
# Look for "isaac-sim.exe" in Task Manager

# If not running, launch Isaac Sim first
# Wait for complete startup (2-3 minutes)
# Then try connecting from GUI
```

### Issue 2: "Module not found" errors
**Solution:**
```bash
# Use Isaac Sim's Python, not system Python
cd "C:\Users\%USERNAME%\AppData\Local\ov\pkg\isaac-sim-5.1.0"
python.bat -c "import omni.isaac.core; print('Isaac Sim Python OK')"
```

### Issue 3: Robot doesn't appear
**Solution:**
- Check URDF path is correct
- Verify joint limits are fixed (not 0,0)
- Try restarting Isaac Sim

### Issue 4: Performance issues
**Solution:**
- Close other applications
- Lower Isaac Sim quality settings
- Ensure GPU drivers are updated

---

## Step 7: Basic Isaac Sim Navigation

### Camera Controls (in Isaac Sim window):
- **Mouse wheel**: Zoom in/out
- **Middle mouse + drag**: Pan camera
- **Right mouse + drag**: Rotate camera
- **Alt + Left mouse**: Orbit around object

### Useful Isaac Sim Menus:
- **File → New**: Create new scene
- **Create → Shapes**: Add basic objects
- **Window → Extensions**: Install additional features
- **Help → Documentation**: Isaac Sim help

---

## Step 8: Verify Everything Works

### Complete Test Sequence:

1. **Launch Isaac Sim** (if not already running)
   - Wait for complete startup
   - Keep window open

2. **Run your GUI**:
   ```bash
   python main.py
   ```

3. **Go to Isaac Sim tab**

4. **Click "Connect to Isaac Sim"**
   - Should show "Connected" (green)

5. **Test joint controls**:
   - Move sliders
   - Watch robot move in Isaac Sim 3D window
   - Check data stream updates

6. **Test preset positions**:
   - Click "Home Position"
   - Click "Inspection Position"
   - Watch robot assume poses in 3D

7. **Test bidirectional sync**:
   - Change joints in "Joint Control" tab
   - Switch to "Isaac Sim" tab
   - Verify simulation updates

---

## Step 9: What You Should See When Working

### Isaac Sim Window:
- 3D robot model (white/gray)
- Robot moves when you adjust sliders
- Smooth joint animations
- Realistic 3D environment

### GUI Isaac Sim Tab:
- Status: "Connected" (green text)
- Joint sliders control 3D robot
- 2D visualization shows robot state
- Data stream shows live updates
- Preset buttons work instantly

### Performance Indicators:
- Smooth 30-60 FPS in Isaac Sim
- Responsive joint controls
- No lag between slider and 3D movement
- Data updates every second

---

## Step 10: Next Steps After Success

### Create Custom Scene:
1. **In Isaac Sim**: File → New
2. **Add ground plane**: Create → Physics → Ground Plane
3. **Add pipeline**: Create → Shapes → Cylinder (scale to pipe size)
4. **Save scene**: File → Save As → "pipeline_scene.usd"

### Advanced Features:
- Add cameras for robot vision
- Create realistic pipeline environment
- Add physics simulation
- Set up lighting for better visuals

---

## Quick Reference Commands

### Start Isaac Sim:
```bash
# From Start Menu or Desktop
# Or from command line:
cd "C:\Users\%USERNAME%\AppData\Local\ov\pkg\isaac-sim-5.1.0"
isaac-sim.exe
```

### Test Isaac Sim Python:
```bash
cd "C:\Users\%USERNAME%\AppData\Local\ov\pkg\isaac-sim-5.1.0"
python.bat -c "import omni.isaac.core; print('Isaac Sim ready!')"
```

### Run Your GUI:
```bash
# In your project folder
python main.py
```

---

## Success Checklist

- [ ] Isaac Sim 5.1.0 launches successfully
- [ ] Python packages installed in Isaac Sim
- [ ] URDF joint limits fixed
- [ ] GUI connects to Isaac Sim (green status)
- [ ] Joint sliders move 3D robot
- [ ] Preset positions work
- [ ] Data stream shows live updates
- [ ] No error messages in console

**When all items are checked, your Isaac Sim integration is complete! 🚀**

---

## Getting Help

### If Something Goes Wrong:
1. **Check Isaac Sim is running** (Task Manager)
2. **Verify URDF file path** is correct
3. **Try restarting Isaac Sim** 
4. **Check console for error messages**
5. **Ensure GPU drivers are updated**

### Common Error Messages:
- "Connection refused" → Isaac Sim not running
- "Module not found" → Wrong Python environment
- "URDF load failed" → Check file path and joint limits
- "GPU error" → Update graphics drivers

Follow this guide step by step and you'll have a working Isaac Sim integration!