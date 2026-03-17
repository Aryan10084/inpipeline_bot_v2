# Isaac Sim Integration Setup Guide

Complete guide to integrate Isaac Sim with your pipeline robot GUI for live simulation.

---

## Step 1: Install Isaac Sim

### Download Isaac Sim:
1. **Go to**: https://developer.nvidia.com/isaac-sim
2. **Create NVIDIA Developer Account** (free)
3. **Download Isaac Sim 2023.1.1** or later
4. **Install** following NVIDIA's instructions

### System Requirements:
- **GPU**: RTX 2070 or better (RTX 4080+ recommended)
- **RAM**: 16GB minimum (32GB recommended)
- **Storage**: 50GB free space
- **OS**: Windows 10/11 or Ubuntu 20.04+

---

## Step 2: Setup Isaac Sim Python Environment

### Option A: Use Isaac Sim's Built-in Python
```bash
# Navigate to Isaac Sim installation
cd "C:\Users\%USERNAME%\AppData\Local\ov\pkg\isaac_sim-2023.1.1"

# Use Isaac Sim's Python
python.bat -m pip install websocket-client numpy
```

### Option B: Use Your Existing Python Environment
```bash
# Install Isaac Sim Python packages
pip install isaacsim
pip install omni-isaac-core
```

---

## Step 3: Prepare Robot URDF

### Fix URDF Joint Limits:
Your current URDF has all joint limits set to 0. Let's fix this:

```xml
<!-- Replace all joint limit sections with: -->
<limit
  lower="-1.57"
  upper="1.57"
  effort="100"
  velocity="1.0" />
```

### Create Fixed URDF:
```bash
# Copy and fix the URDF
cp "sony urdf/sony urdf/urdf/sony urdf.urdf" "sony urdf/sony urdf/urdf/sony_robot_fixed.urdf"
```

Edit the file and replace all `<limit>` sections with proper values.

---

## Step 4: Test Isaac Sim Integration

### Launch Isaac Sim:
1. **Start Isaac Sim** from desktop or start menu
2. **Wait for full startup** (can take 2-3 minutes first time)
3. **Keep Isaac Sim running** in background

### Test in GUI:
1. **Run your control application**:
   ```bash
   python main.py
   ```

2. **Go to "Isaac Sim" tab**

3. **Click "Connect to Isaac Sim"**

4. **Expected Results**:
   - Status shows "Connected" (green)
   - 3D visualization shows robot
   - Joint sliders control robot in real-time
   - Simulation data stream shows live updates

---

## Step 5: Advanced Isaac Sim Setup

### Create Custom Scene:
```python
# In Isaac Sim Script Editor
from omni.isaac.core import World
from omni.isaac.core.utils.stage import add_reference_to_stage

# Create pipeline environment
world = World()

# Add ground plane
world.scene.add_default_ground_plane()

# Add pipeline (cylinder)
add_reference_to_stage(
    usd_path="omniverse://localhost/NVIDIA/Assets/Isaac/Props/Cylinder/cylinder.usd",
    prim_path="/World/Pipeline"
)

# Save scene
world.save("pipeline_inspection_scene.usd")
```

### Load Robot in Scene:
```python
# Add robot to custom scene
robot_prim_path = "/World/SonyRobot"
urdf_path = "file://path/to/sony_robot_fixed.urdf"

add_reference_to_stage(usd_path=urdf_path, prim_path=robot_prim_path)
```

---

## Step 6: Real-Time Synchronization

### Bidirectional Control:
- **GUI → Isaac Sim**: Joint sliders update simulation
- **Isaac Sim → Real Robot**: "Send Pose to Real Robot" button
- **Real Robot → Isaac Sim**: Telemetry updates simulation

### Test Workflow:
1. **Move joints in GUI** → See robot move in Isaac Sim
2. **Set preset positions** → Robot assumes pose in simulation
3. **Click "Send to Real Robot"** → Commands sent to Pi/ESP32
4. **Real robot moves** → Telemetry updates simulation

---

## Step 7: Troubleshooting

### Isaac Sim Won't Connect:
```bash
# Check Isaac Sim is running
# Look for "Isaac Sim" in Task Manager (Windows) or ps aux (Linux)

# Check Python environment
python -c "import omni.isaac.core; print('Isaac Sim available')"
```

### URDF Loading Fails:
- **Check file paths** are absolute
- **Verify mesh files** exist in `meshes/` folder
- **Fix joint limits** (not 0,0)
- **Check URDF syntax** with online validator

### Performance Issues:
- **Lower Isaac Sim quality** settings
- **Close other applications**
- **Use RTX 3080+ GPU** for best performance
- **Increase system RAM** to 32GB

### Connection Errors:
```bash
# Check firewall settings
# Allow Isaac Sim through Windows Firewall

# Check Python packages
pip list | grep isaac
pip list | grep omni
```

---

## Step 8: Production Setup

### Automated Startup:
Create batch file to start Isaac Sim automatically:

```batch
@echo off
echo Starting Isaac Sim for Pipeline Robot...
cd "C:\Users\%USERNAME%\AppData\Local\ov\pkg\isaac_sim-2023.1.1"
start isaac-sim.exe --no-window
timeout /t 30
echo Isaac Sim started, launching robot GUI...
cd "C:\path\to\your\robot\project"
python main.py
```

### Scene Presets:
- **Indoor Pipeline**: Straight pipe sections
- **Outdoor Pipeline**: Curved sections with terrain
- **Inspection Chamber**: Confined space simulation
- **Emergency Scenarios**: Obstacle avoidance testing

---

## Expected Results

### When Working Correctly:
✅ **Isaac Sim tab shows**: "Connected" status (green)
✅ **3D visualization**: Live robot model with moving joints
✅ **Joint controls**: Sliders move robot in real-time
✅ **Data stream**: Live position/orientation updates
✅ **Preset positions**: Home, Inspection, Retracted poses work
✅ **Bidirectional sync**: GUI ↔ Isaac Sim ↔ Real Robot

### Performance Metrics:
- **Update rate**: 20-60 FPS in Isaac Sim
- **Latency**: <100ms GUI to simulation
- **Memory usage**: <8GB for basic scene
- **GPU usage**: 60-80% during active simulation

---

## Benefits of Isaac Sim Integration

### Development:
- **Test robot movements** without hardware
- **Validate joint limits** and collision detection
- **Prototype new behaviors** safely
- **Train operators** on virtual robot

### Operations:
- **Digital twin** of real robot state
- **Mission planning** and rehearsal
- **Fault simulation** and recovery testing
- **Performance optimization**

### Debugging:
- **Visualize sensor data** in 3D context
- **Compare real vs simulated** behavior
- **Identify mechanical issues** early
- **Validate control algorithms**

---

## Next Steps

1. **Install Isaac Sim** and test basic functionality
2. **Fix URDF joint limits** for proper simulation
3. **Test GUI integration** with mock simulation first
4. **Connect to real Isaac Sim** instance
5. **Create custom pipeline scenes** for specific missions
6. **Integrate with real robot** for full digital twin

**Your pipeline inspection robot now has a complete digital twin! 🚀**