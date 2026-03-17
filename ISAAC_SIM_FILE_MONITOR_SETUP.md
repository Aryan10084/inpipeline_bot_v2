# Isaac Sim File Monitor Setup
## The BEST Solution - No Window Capture!

### How It Works
1. **Isaac Sim** saves screenshots to a folder using its built-in API
2. **Your GUI** monitors the folder and displays new screenshots automatically
3. **No window switching, no complex capture, just works!**

### Setup Steps

#### Step 1: Test the GUI File Monitor
```bash
python test_isaac_viewport_capture.py
```
- Go to the "📁 File Monitor" tab
- It will create an `isaac_screenshots` folder
- The GUI is now monitoring this folder

#### Step 2: Run Isaac Sim Screenshot Service
**Option A: Inside Isaac Sim (Recommended)**
1. Copy `isaac_screenshot_service.py` to your Isaac Sim installation
2. In Isaac Sim, go to Window → Script Editor
3. Load and run `isaac_screenshot_service.py`
4. Choose option 1 for continuous 10 FPS screenshots

**Option B: Manual Screenshots**
1. In Isaac Sim, go to Window → Viewport
2. Right-click in viewport → "Save Screenshot"
3. Save to the `isaac_screenshots` folder
4. GUI will automatically display it!

**Option C: Isaac Sim Extension**
Create a simple extension that auto-saves screenshots:
```python
# In Isaac Sim Script Editor
import omni.kit.viewport.utility as viewport_utils
import time
import os

def auto_screenshot():
    viewport = viewport_utils.get_active_viewport_window()
    timestamp = int(time.time() * 1000)
    filepath = f"isaac_screenshots/isaac_{timestamp}.png"
    viewport.capture_viewport_to_file(filepath)
    print(f"Screenshot saved: {filepath}")

# Run this every second
import threading
def screenshot_loop():
    while True:
        auto_screenshot()
        time.sleep(1.0)  # 1 FPS

thread = threading.Thread(target=screenshot_loop, daemon=True)
thread.start()
```

### Benefits of This Approach
✅ **No window switching** - Isaac Sim stays in background  
✅ **No complex capture logic** - uses Isaac Sim's native screenshot API  
✅ **High performance** - direct file monitoring  
✅ **Reliable** - no dependency on window capture libraries  
✅ **Easy to setup** - just run one script in Isaac Sim  
✅ **Works with any Isaac Sim version** - uses standard viewport API  

### Troubleshooting

**GUI shows "No screenshots found":**
- Make sure Isaac Sim is saving screenshots to the correct folder
- Check the folder path in the GUI matches where Isaac Sim saves files

**Screenshots not updating:**
- Make sure "Auto Refresh" is checked in the GUI
- Try clicking "🔄 Refresh" manually
- Check that Isaac Sim is actually saving new files

**Isaac Sim script errors:**
- Make sure you're running the script inside Isaac Sim, not in regular Python
- Check that Isaac Sim viewport is active and visible

### Advanced Options

**Change screenshot folder:**
- In the GUI, change the folder path
- Update the Isaac Sim script to save to the same folder

**Adjust screenshot frequency:**
- In Isaac Sim script, change `time.sleep(0.1)` to control FPS
- 0.1 = 10 FPS, 0.5 = 2 FPS, etc.

**Network setup:**
- Save screenshots to a network shared folder
- GUI on one machine, Isaac Sim on another
- Both monitor the same shared folder

This is the **cleanest, most reliable solution** for getting Isaac Sim visuals into your GUI!