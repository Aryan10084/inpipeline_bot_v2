# Performance Optimization Tips

## Current Optimizations Applied

### 1. **Reduced Update Rates**
- Video: 10 FPS (was 30 FPS)
- Telemetry: 5 Hz (was 20 Hz)
- Orientation: 5 Hz (was 20 Hz)

### 2. **Reduced Graph History**
- Telemetry graphs: 50 points (was 100)
- Less data to render = faster updates

### 3. **Removed Noise Generation**
- Demo video no longer adds random noise
- Simpler frame generation

## If Still Laggy

### Quick Fixes

1. **Close Unused Tabs**
   - Stay on one tab at a time
   - Telemetry tab is most resource-intensive

2. **Reduce Window Size**
   - Smaller window = less pixels to render
   - Resize the application window

3. **Disable Demo Mode Features**
   - Only connect when you need to test
   - Disconnect when not actively using

### Advanced Optimizations

If you need better performance, edit these files:

#### `networking/ws_client.py`
```python
# Line ~80: Reduce update rates further
self.demo_video_timer.start(200)  # 5 FPS
self.demo_telemetry_timer.start(500)  # 2 Hz
self.demo_orientation_timer.start(500)  # 2 Hz
```

#### `ui/telemetry_tab.py`
```python
# Line ~30: Reduce graph points
self.max_points = 25  # Even fewer points
```

#### Disable Specific Graphs
Comment out graphs you don't need in `telemetry_tab.py`:
```python
# Comment out humidity graph if not needed
# humidity_group = QGroupBox("Humidity")
# ...
```

## Hardware Considerations

### Your System
- **CPU**: Older/slower CPU will struggle with real-time graphs
- **RAM**: Should be fine (app uses ~100-200 MB)
- **GPU**: Qt uses CPU rendering, not GPU

### Recommendations
1. **Close other applications** while running
2. **Use Task Manager** to check CPU usage
3. **Consider running on a more powerful machine** for development

## Real Hardware Performance

When connected to real hardware (not demo mode):
- **Much better performance** - real data comes at natural rates
- **No artificial generation** - Pi sends data as available
- **Optimized for real use** - demo mode is just for testing

## Next Steps

### For Development
1. Use demo mode sparingly
2. Test specific features, then disconnect
3. Focus on one tab at a time

### For Production
1. Connect to real hardware
2. Performance will be much better
3. Adjust Pi data rates if needed

## Monitoring Performance

### Check CPU Usage
```powershell
# Windows Task Manager
Ctrl + Shift + Esc
# Look for "python.exe" process
```

### Expected Usage
- **Idle**: 2-5% CPU
- **Demo Mode**: 10-20% CPU
- **Real Hardware**: 5-10% CPU

## Alternative: Reduce Features

If performance is critical, you can:

1. **Remove Diagnostics Tab** (less monitoring)
2. **Simplify Telemetry** (fewer graphs)
3. **Disable Video Feed** (biggest performance hit)

## Contact

If performance is still an issue after these optimizations, consider:
1. Running on a different machine
2. Using the web GUI instead (browser-based)
3. Reducing the number of sensors monitored

---

**Note**: The lag is primarily from demo mode generating artificial data. Real hardware will perform much better!
