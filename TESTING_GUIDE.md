# Testing Guide - Pipeline Inspector Control Software

## Prerequisites

- Windows PC
- Python 3.10 or higher installed
- No robot hardware needed for initial testing

## Installation Test

### Step 1: Install Dependencies
```
1. Open folder in File Explorer
2. Double-click install.bat
3. Wait for completion (should see "Installation complete!")
```

**Expected Output**:
- Python version displayed
- All packages installed successfully
- No error messages

**If errors occur**:
- Check Python is in PATH
- Try: `pip install --upgrade pip`
- Manually run: `pip install -r requirements.txt`

## Application Launch Test

### Step 2: Start Application
```
1. Double-click run.bat
2. Application window should open
```

**Expected Result**:
- Window opens with title "Pipeline Inspector Control Station"
- Three tabs visible: Calibration, Dashboard, Telemetry
- Status bar shows "Disconnected" in red
- No error messages

## Demo Mode Test

### Step 3: Enable Demo Mode
```
1. Click "File" menu
2. Click "Settings"
3. Check "Demo Mode (No Hardware)"
4. Click "Save"
```

**Expected Result**:
- Settings dialog closes
- Status bar shows "DEMO MODE" in orange
- Message "Settings saved" appears briefly

### Step 4: Connect in Demo Mode
```
1. Click "Connection" menu
2. Click "Connect"
```

**Expected Result**:
- Status changes to "Connected" (green)
- Message "Demo mode started" appears

## Feature Testing

### Test 5: Dashboard Tab - Video Feed
```
1. Click "Dashboard" tab
2. Observe video feed area
```

**Expected Result**:
- Animated video with moving green circle
- "DEMO MODE - Pipeline View" text
- Crosshair in center
- Time counter updating
- Smooth animation (~30 FPS)

### Test 6: Dashboard Tab - Controls
```
1. Click and hold "↑ Forward" button
2. Release button
3. Try other direction buttons
4. Click red "STOP" button
```

**Expected Result**:
- Mission status updates when buttons pressed
- Shows "Moving: L=0.XX A=0.XX" when moving
- Shows "Stopped" when released
- Shows "EMERGENCY STOP" when STOP clicked
- No crashes or errors

### Test 7: Dashboard Tab - Speed Sliders
```
1. Move "Linear" slider
2. Move "Angular" slider
3. Observe percentage labels
```

**Expected Result**:
- Percentage labels update (0-100%)
- Sliders move smoothly
- Values affect movement commands

### Test 8: Dashboard Tab - Orientation
```
1. Observe orientation display
2. Watch for 10-20 seconds
```

**Expected Result**:
- Roll, Pitch, Yaw values changing
- Numbers updating smoothly
- Visual orientation indicator moving
- Compass needle rotating

### Test 9: Dashboard Tab - Capture Image
```
1. Click "Capture Image" button
```

**Expected Result**:
- Mission status shows "Image captured"
- No error messages

### Test 10: Telemetry Tab
```
1. Click "Telemetry" tab
2. Wait 5-10 seconds
3. Observe all graphs
```

**Expected Result**:
- All graphs updating in real-time
- IMU graph shows 3 colored lines (roll, pitch, yaw)
- Encoder counts increasing
- Gas sensor showing varying values
- Temperature oscillating around 25°C
- Pressure varying
- Battery voltage slowly decreasing
- Current values displayed above graphs
- Smooth graph updates, no freezing

### Test 11: Calibration Tab
```
1. Click "Calibration" tab
2. Enter "300" in Pipeline Diameter field
3. Click "Set Diameter"
4. Click "Calibrate IMU"
5. Wait for completion
```

**Expected Result**:
- Diameter set message appears
- Progress bar starts at 0%
- Progress increases to 100%
- Status shows "Calibrating IMU..."
- Completion message appears
- Results shown in status panel
- Buttons re-enabled after completion

### Test 12: Calibration Tab - Full Calibration
```
1. Click "Calibrate All" button
2. Wait for completion
```

**Expected Result**:
- Progress bar animates
- Status updates
- Completes successfully
- Results displayed

## Menu Testing

### Test 13: File Menu
```
1. Click "File" → "Settings"
2. Change Pi IP to "192.168.1.200"
3. Click "Save"
4. Open settings again
```

**Expected Result**:
- Settings persist
- IP address saved correctly

### Test 14: Connection Menu
```
1. Click "Connection" → "Disconnect"
2. Observe status
3. Click "Connection" → "Connect"
```

**Expected Result**:
- Disconnects (status red)
- Graphs stop updating
- Video freezes
- Reconnects successfully
- Everything resumes

### Test 15: Help Menu
```
1. Click "Help" → "About"
```

**Expected Result**:
- About dialog appears
- Shows version and description
- Can close dialog

## Stress Testing

### Test 16: Long Running Test
```
1. Leave application running for 5 minutes
2. Switch between tabs
3. Observe performance
```

**Expected Result**:
- No memory leaks
- Graphs continue updating smoothly
- No slowdown over time
- Application remains responsive

### Test 17: Rapid Button Clicking
```
1. Rapidly click control buttons
2. Quickly switch between tabs
3. Open/close settings multiple times
```

**Expected Result**:
- No crashes
- No error messages
- Application remains stable

## Error Handling Testing

### Test 18: Invalid Input
```
1. Go to Calibration tab
2. Enter "abc" in diameter field
3. Click "Set Diameter"
```

**Expected Result**:
- Error message displayed
- Application doesn't crash
- Can continue using app

### Test 19: Disconnect During Operation
```
1. Start calibration
2. Click Connection → Disconnect
3. Observe behavior
```

**Expected Result**:
- Calibration stops gracefully
- No crash
- Can reconnect

## Visual Quality Testing

### Test 20: UI Appearance
```
1. Check all tabs
2. Verify text is readable
3. Check button alignment
4. Verify colors are appropriate
```

**Expected Result**:
- Professional appearance
- No overlapping elements
- Consistent styling
- Good contrast
- Readable fonts

## Performance Benchmarks

### Expected Performance
- **Video FPS**: ~30 FPS in demo mode
- **Telemetry Update**: 20 Hz (50ms intervals)
- **UI Responsiveness**: < 100ms button response
- **Memory Usage**: < 200 MB
- **CPU Usage**: < 10% on modern PC

## Test Results Checklist

Mark each test as you complete it:

- [ ] Test 1: Installation
- [ ] Test 2: Application Launch
- [ ] Test 3: Enable Demo Mode
- [ ] Test 4: Connect
- [ ] Test 5: Video Feed
- [ ] Test 6: Controls
- [ ] Test 7: Speed Sliders
- [ ] Test 8: Orientation
- [ ] Test 9: Capture Image
- [ ] Test 10: Telemetry Tab
- [ ] Test 11: Calibration
- [ ] Test 12: Full Calibration
- [ ] Test 13: File Menu
- [ ] Test 14: Connection Menu
- [ ] Test 15: Help Menu
- [ ] Test 16: Long Running
- [ ] Test 17: Stress Test
- [ ] Test 18: Invalid Input
- [ ] Test 19: Disconnect Test
- [ ] Test 20: Visual Quality

## Known Limitations (Demo Mode)

1. **WebSocket**: Uses timers instead of actual WebSocket
2. **Video**: Generated frames, not real camera
3. **Telemetry**: Simulated sensor data
4. **Isaac Sim**: Stub only, not connected

These will work with real hardware once Pi bridge is developed.

## Troubleshooting

### Application won't start
- Check Python installation
- Run install.bat again
- Check for error messages in console

### Video not showing
- Should work in demo mode
- Check if demo mode is enabled
- Try reconnecting

### Graphs not updating
- Check connection status
- Disconnect and reconnect
- Restart application

### Buttons not responding
- Check if connected
- Try clicking STOP first
- Restart application

## Success Criteria

✅ **All tests pass** = Software is ready for hardware integration

The application should:
- Start without errors
- Display all UI elements correctly
- Update graphs and video smoothly
- Respond to all button clicks
- Handle errors gracefully
- Run stably for extended periods

## Next Steps After Testing

Once all tests pass:
1. ✅ Laptop software is complete
2. 🔄 Develop Raspberry Pi bridge software
3. 🔄 Develop Teensy firmware
4. 🔄 Integrate ML model on Pi
5. 🔄 Test with real hardware
6. 🔄 Add Isaac Sim when installed

## Reporting Issues

If you find any issues during testing:
1. Note which test failed
2. Describe what happened vs. what was expected
3. Check console for error messages
4. Try to reproduce the issue
5. Document steps to reproduce
