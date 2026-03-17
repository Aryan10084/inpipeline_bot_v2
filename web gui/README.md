# Sony SSUP Bot - Web GUI

A simplified, responsive robot control dashboard built with HTML, CSS (Tailwind), and Vanilla JavaScript.

## 📁 File Structure

```
web gui/
├── index.html          # Main HTML file (simplified structure)
├── js/
│   └── app.js          # Modular JavaScript (well-commented)
├── css/
│   └── custom.css      # Minimal custom CSS
└── README.md           # This file
```

## 🚀 Quick Start

1. **Start the Flask backend:**
   ```bash
   cd backend
   python app.py
   ```

2. **Open the web GUI:**
   - Navigate to `http://localhost:5000` in your browser
   - The dashboard will load automatically

## 🎯 Key Features

### 1. **Dashboard Page**
- Camera feed display (placeholder)
- Motion control buttons (FWD, BWD, LEFT, RIGHT, STOP)
- Speed control input
- Basic telemetry display

### 2. **Joint States Page (Raw Bot Controls)**
- **Servo Controls:** J1A, J2A, J1B, J2B (±55° range)
- **Preset Buttons:** Center (0°), +45°, -45° for each joint
- **Auto-reset:** Sliders reset to 0° when released
- **Motion Controls:** Forward/Backward, Left/Right sliders
- **Arm Buttons:** Init, Reset, Open, Close arms

### 3. **Camera Page**
- Full-screen camera feed
- On-screen motion controls
- Compass display
- Status indicators (battery, distance, connection)

### 4. **Telemetry Page**
- Real-time sensor data display
- Voltage readings
- Servo positions
- System status

## 🔧 Backend Integration

### API Endpoints Used:
- `GET /api/status` - Connection status
- `GET /api/telemetry` - Robot sensor data
- `POST /api/command` - Send commands to robot

### Command Format:
```javascript
// Servo commands
"J1A 45"    // Set Joint 1A to 45 degrees
"J2A -30"   // Set Joint 2A to -30 degrees

// Motion commands  
"FWD 100"   // Forward at speed 100
"BWD 50"    // Backward at speed 50
"LEFT 75"   // Left turn at speed 75
"RIGHT 75"  // Right turn at speed 75

// Arm commands
"INIT_ARMS"     // Initialize arms
"RESET_ARMS"    // Reset arms to default position
"OPEN_ARMS"     // Open arms
"CLOSE_ARMS"    // Close arms

// Camera commands
"OPEN_CAMERA"   // Open camera feed
"CLOSE_CAMERA"  // Close camera feed
```

## 📝 JavaScript Structure

The `app.js` file is organized into clear sections:

### 1. **Global State**
```javascript
let isConnected = false;           // Backend connection status
let currentPage = 'dashboard';     // Current active page
let servoPositions = {...};        // Current servo angles
let motionValues = {...};          // Current motion values
```

### 2. **Initialization Functions**
- `initPageSwitching()` - Handle page navigation
- `initSidebarToggle()` - Collapsible sidebar
- `initDashboardControls()` - Dashboard button handlers
- `initJointControls()` - Servo and motion sliders
- `initCameraControls()` - Camera page controls
- `initTelemetry()` - Real-time data updates

### 3. **Core Functions**
- `sendCommand(command)` - Send commands to backend
- `updateTelemetryDisplay(data)` - Update UI with sensor data
- `setSliderValue(sliderId, value)` - Set slider values programmatically

## 🎨 Styling

- **Primary Framework:** Tailwind CSS (CDN)
- **Custom CSS:** Minimal additions in `custom.css`
- **Color Scheme:** Navy/dark blue theme
- **Font:** Inter (Google Fonts)
- **Responsive:** Mobile-friendly design

## 🔍 Key Features for Backend Developers

### 1. **Simple Command System**
All robot commands are sent via `sendCommand(command)` function:
```javascript
sendCommand("J1A 45");  // Move joint 1A to 45 degrees
sendCommand("FWD 100"); // Move forward at speed 100
```

### 2. **Real-time Updates**
Telemetry data is fetched every second and automatically updates the UI:
```javascript
setInterval(fetchTelemetry, 1000);
```

### 3. **Error Handling**
All API calls include proper error handling and user feedback.

### 4. **Modular Design**
Each page and feature is handled by separate functions, making it easy to modify or extend.

## 🐛 Debugging

### Console Logs
The JavaScript includes comprehensive logging:
- `🤖` - Initialization messages
- `📄` - Page switching
- `🎮` - Motion commands
- `🔧` - Joint commands
- `📹` - Camera commands
- `✅` - Successful operations
- `❌` - Errors

### Testing Functions
Global functions available for testing:
```javascript
RobotDashboard.sendCommand("TEST");
RobotDashboard.updateTelemetryDisplay(data);
RobotDashboard.setSliderValue("sliderJ1A", 45);
```

## 📱 Responsive Design

- **Desktop:** Full sidebar + main content
- **Mobile:** Collapsible sidebar
- **Touch-friendly:** Large buttons and sliders
- **Keyboard support:** Arrow keys for motion control

## 🔄 Data Flow

1. **User Input** → Button click or slider change
2. **Command Generation** → `sendCommand()` function
3. **API Call** → POST to `/api/command`
4. **Backend Processing** → Robot command execution
5. **Telemetry Update** → GET from `/api/telemetry`
6. **UI Update** → Display new sensor data

## 🚨 Important Notes

- **Auto-reset:** Servo sliders automatically reset to 0° when released
- **Range Limits:** Servo angles are clamped to ±55° range
- **Connection Status:** UI shows connection status with colored indicators
- **Error Handling:** Failed commands are logged and displayed to user

## 🛠️ Customization

### Adding New Commands
1. Add button to HTML with `data-command` attribute
2. Add event listener in appropriate init function
3. Command will be sent via `sendCommand()`

### Adding New Telemetry Data
1. Add display element to HTML with unique ID
2. Add update logic in `updateTelemetryDisplay()`
3. Data will be fetched from backend JSON

### Styling Changes
- Use Tailwind classes in HTML for most styling
- Add custom CSS in `custom.css` for special cases
- Maintain the navy/dark blue color scheme

---

**For backend developers:** This GUI is designed to be simple, well-commented, and easy to understand. Each function has a clear purpose and the code is organized logically. Feel free to modify or extend as needed!
