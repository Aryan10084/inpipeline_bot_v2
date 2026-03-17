# Isaac Sim 5.1.0 ZIP Installation Setup Guide

Guide for Isaac Sim installed from ZIP file extracted to C drive.

---

## Step 1: Locate Your Isaac Sim Installation

Since you extracted the ZIP to C drive, your Isaac Sim is likely in one of these locations:

### Common ZIP Installation Paths:
```
C:\isaac-sim-5.1.0\
C:\isaac_sim_5.1.0\
C:\IsaacSim-5.1.0\
C:\NVIDIA\isaac-sim-5.1.0\
```

### Find Your Exact Path:
1. **Open File Explorer**
2. **Go to C:\ drive**
3. **Look for folder containing Isaac Sim**
4. **Note the exact path** - you'll need it

**Example:** If you see `C:\isaac-sim-5.1.0\`, that's your Isaac Sim path.

---

## Step 2: Launch Isaac Sim from ZIP Installation

### Method 1: Direct Launch
1. **Navigate to your Isaac Sim folder** (e.g., `C:\isaac-sim-5.1.0\`)
2. **Look for executable file**:
   - `isaac-sim.exe` or
   - `isaac_sim.exe` or
   - `IsaacSim.exe`
3. **Double-click to launch**
4. **Wait 2-3 minutes** for complete startup

### Method 2: Command Line Launch
```bash
# Replace with your actual path
cd "C:\isaac-sim-5.1.0"
isaac-sim.exe
```

---

## Step 3: Install Python Packages (ZIP Installation)

### Find Isaac Sim's Python:
In your Isaac Sim folder, look for:
- `python.exe` or `python.bat`
- `kit\python\python.exe`
- `_build\windows-x86_64\release\python.exe`

### Install Packages:
```bash
# Replace with your actual Isaac Sim path
cd "C:\isaac-sim-5.1.0"

# Try these commands (use the one that works):
python.exe -m pip install websocket-client numpy PySide6
# OR
python.bat -m pip install websocket-client numpy PySide6
# OR
kit\python\python.exe -m pip install websocket-client numpy PySide6
```

---

## Step 4: Update Test Script for Your Installation

Let me create a custom test script that finds your Isaac Sim installation:

```python
# This will be in updated test_isaac_sim.py
```

---

## Step 5: Test Your Installation

### Run Detection Script:
```bash
python test_isaac_sim_zip.py
```

This will:
- 🔍 **Auto-detect** your Isaac Sim installation path
- ✅ **Test** Python packages
- ✅ **Verify** URDF file
- ✅ **Test** connection capability

---

## Step 6: Update Isaac Bridge for Your Path

I'll update the Isaac bridge to automatically detect your ZIP installation.

---

## Common ZIP Installation Issues & Solutions

### Issue 1: "isaac-sim.exe not found"
**Solution:**
```bash
# Look for these files in your Isaac Sim folder:
dir C:\isaac-sim-5.1.0\*.exe
# Use whatever executable you find
```

### Issue 2: "Python not found"
**Solution:**
```bash
# Find Python in Isaac Sim folder:
dir C:\isaac-sim-5.1.0\python* /s
# Use the path you find
```

### Issue 3: "Permission denied"
**Solution:**
- **Right-click** isaac-sim.exe
- **Run as Administrator**
- **Allow** through Windows Firewall

### Issue 4: "Missing DLL files"
**Solution:**
- Install **Visual C++ Redistributable 2019**
- Install **DirectX Runtime**
- Update **GPU drivers**

---

## Step 7: Verify Everything Works

### Complete Test Sequence:

1. **Launch Isaac Sim**:
   ```bash
   cd "C:\isaac-sim-5.1.0"  # Your actual path
   isaac-sim.exe
   ```

2. **Wait for startup** (2-3 minutes)

3. **Test integration**:
   ```bash
   python test_isaac_sim_zip.py
   ```

4. **Run your GUI**:
   ```bash
   python main.py
   ```

5. **Connect in GUI**:
   - Go to "Isaac Sim" tab
   - Click "Connect to Isaac Sim"

---

## Expected File Structure (ZIP Installation)

Your Isaac Sim folder should contain:
```
C:\isaac-sim-5.1.0\          # Your installation folder
├── isaac-sim.exe            # Main executable
├── python.exe or python.bat # Python interpreter
├── kit\                     # Isaac Sim components
├── exts\                    # Extensions
├── apps\                    # Applications
└── _build\                  # Build files
```

---

## Next Steps After Successful Setup

### When Isaac Sim Launches Successfully:
- ✅ You see Isaac Sim main window
- ✅ 3D viewport is visible
- ✅ No error messages in console
- ✅ Interface is responsive

### When Python Packages Install Successfully:
- ✅ No error messages during pip install
- ✅ `import omni.isaac.core` works
- ✅ Test script passes all checks

### When GUI Integration Works:
- ✅ Status shows "Connected" (green)
- ✅ 3D robot appears in Isaac Sim
- ✅ Joint sliders move robot
- ✅ Data stream shows updates

---

## Quick Commands for Your Setup

### Launch Isaac Sim:
```bash
# Replace with your actual path
cd "C:\isaac-sim-5.1.0"
isaac-sim.exe
```

### Install Packages:
```bash
# Replace with your actual path
cd "C:\isaac-sim-5.1.0"
python.exe -m pip install websocket-client numpy PySide6
```

### Test Integration:
```bash
python test_isaac_sim_zip.py
```

### Run GUI:
```bash
python main.py
```

Let me know your exact Isaac Sim folder path and I'll create a customized setup script for your installation!