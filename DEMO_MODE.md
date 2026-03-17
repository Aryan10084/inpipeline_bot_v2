# 🎭 Demo/Mock Mode

## Quick Start

Run the GUI in demo mode without any hardware:

```bash
# Windows
run_demo.bat

# Or manually
python main.py --demo
# or
python main.py --mock
```

## What It Does

Mock mode simulates a fully functional robot for demonstrations and showcasing:

### Simulated Data
- ✅ **Battery telemetry** - Voltage, current, percentage with realistic drain
- ✅ **Motor data** - Speed, temperature with noise
- ✅ **IMU data** - Orientation (roll/pitch/yaw) with gentle rocking motion
- ✅ **Joint states** - 8 servo positions with smooth movement
- ✅ **Environmental sensors** - Gas, temperature, humidity, pressure
- ✅ **Status updates** - Mode switching, operational status

### Update Rates
- Telemetry: 10 Hz
- IMU: 10 Hz
- Joint states: 20 Hz

### Features
- 🎭 Orange "DEMO MODE" indicator in status bar
- 🟠 "Connected (Mock)" status
- 📊 All tabs fully functional
- 🎮 Realistic sensor noise and drift
- 🔋 Battery drain simulation (auto-recharges at 10.5V)
- 🤖 Smooth servo motion patterns

## Use Cases

1. **Trade shows** - Demonstrate GUI without robot
2. **Development** - Test UI changes without hardware
3. **Training** - Show operators the interface
4. **Screenshots** - Generate marketing materials
5. **Presentations** - Live demo without setup

## Limitations

- No actual hardware control
- No video feed (can be added if needed)
- Motor commands don't affect mock data (yet)
- Servo commands don't affect mock data (yet)

## Extending Mock Mode

To make controls affect mock data, edit `networking/mock_data_generator.py`:

```python
# Already included:
mock_generator.set_motor_speed(0.5)  # Updates telemetry
mock_generator.set_servo_angle(0, 45)  # Updates joint state
```

Wire these up in the tabs to make controls interactive!

## Production Mode

To run in normal production mode (real hardware):

```bash
python main.py
# or
run.bat
```

No `--demo` or `--mock` flag = production mode.
