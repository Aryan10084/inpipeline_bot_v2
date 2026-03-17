# Manual Robot Import in Isaac Sim

If the script fails, use this manual method (much more reliable):

## Method 1: File Import (Recommended)

### Step 1: Use Isaac Sim's Import Feature
1. **In Isaac Sim**: File → Import
2. **Browse to**: `C:\Users\gamer\Documents\Projects\inpipeline_bot\sony urdf\sony urdf\urdf\sony_robot_fixed.urdf`
3. **Click Import**
4. **Wait 1-2 minutes** for processing
5. **Robot appears** in 3D viewport!

### Step 2: Verify Robot Loaded
- ✅ **3D viewport** shows robot model
- ✅ **Stage panel** shows `/World/sony_robot_fixed` or similar
- ✅ **Robot has multiple parts** (base, arms, wheels)

---

## Method 2: Drag and Drop

### Alternative Method:
1. **Open File Explorer**
2. **Navigate to**: `sony urdf\sony urdf\urdf\sony_robot_fixed.urdf`
3. **Drag the URDF file** into Isaac Sim 3D viewport
4. **Drop it** - Isaac Sim will import automatically

---

## Method 3: Script (If Manual Fails)

### Copy this into Isaac Sim Script Editor:
```python
# Simple URDF loader
import os
from omni.isaac.urdf import _urdf

urdf_path = r"C:\Users\gamer\Documents\Projects\inpipeline_bot\sony urdf\sony urdf\urdf\sony_robot_fixed.urdf"

if os.path.exists(urdf_path):
    print("Loading robot...")
    urdf_interface = _urdf.acquire_urdf_interface()
    
    config = _urdf.ImportConfig()
    config.fix_base = True
    config.create_physics_scene = True
    
    result = urdf_interface.parse_urdf(
        urdf_path=urdf_path,
        import_config=config,
        prim_path="/World/Robot"
    )
    
    if result:
        print("✅ Robot loaded!")
    else:
        print("❌ Loading failed")
else:
    print("❌ URDF file not found")
```

---

## Troubleshooting

### Issue 1: "File not found"
**Solution**: Check the exact path
```
C:\Users\gamer\Documents\Projects\inpipeline_bot\sony urdf\sony urdf\urdf\sony_robot_fixed.urdf
```

### Issue 2: "Import failed"
**Solution**: 
- Try **File → Import** instead of script
- Check URDF file is valid (open in text editor)
- Restart Isaac Sim if needed

### Issue 3: "Robot appears but no joints"
**Solution**:
- URDF joint limits were fixed ✅
- Robot should have movable joints
- Check Stage panel for joint hierarchy

### Issue 4: "Script errors"
**Solution**:
- Use **File → Import** (most reliable)
- Manual import always works
- Scripts can be finicky

---

## Success Indicators

### When Robot is Loaded Successfully:
- ✅ **3D model visible** in viewport
- ✅ **Multiple components** (base, arms, wheels)
- ✅ **Stage panel** shows robot hierarchy
- ✅ **No error messages** in console

### Robot Should Look Like:
- **Base platform** (main body)
- **Two arm assemblies** (left and right)
- **Wheels/rollers** for movement
- **Multiple joints** for articulation

---

## Next Steps After Loading

### Once Robot is Visible:
1. **Verify joints work** (try moving them manually in Isaac Sim)
2. **Run ROS2 bridge script**
3. **Test GUI connection**
4. **Move sliders** → Watch robot move!

**File → Import is the most reliable method! Use that first.** 🚀