// ========================================
// Sony SSUP Bot - Control Dashboard
// ========================================
// Simplified and modular JavaScript for backend developers
// Each section is clearly commented and focused on specific functionality

// ========================================
// GLOBAL STATE
// ========================================
let isConnected = false;
let currentPage = 'dashboard';
let servoPositions = { J1A: 0, J2A: 0, J1B: 0, J2B: 0 };
let motionValues = { FB: 0, LR: 0 };

// ROS 2 variables
let ros = null;
let isRosConnected = false;
let jointControlPublisher = null;
let botMovePublisher = null;

// ========================================
// INITIALIZATION
// ========================================
document.addEventListener("DOMContentLoaded", () => {
  console.log("🤖 Sony SSUP Bot Dashboard initialized");
  
  // Initialize all components
  initPageSwitching();
  initSidebarToggle();
  initDashboardControls();
  initJointControls();
  initCameraControls();
  initTelemetry();
  initBackendConnection();
  initROS2(); // Initialize ROS 2 connection
  
  console.log("✅ All components initialized successfully");
});

// ========================================
// PAGE SWITCHING SYSTEM
// ========================================
function initPageSwitching() {
  const navButtons = document.querySelectorAll('.nav-btn');
  const pages = document.querySelectorAll('.page');
  
  navButtons.forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      const targetPage = btn.dataset.page;
      
      // Hide all pages
      pages.forEach(page => page.classList.add('hidden'));
      
      // Show target page
      const targetElement = document.getElementById(targetPage);
      if (targetElement) {
        targetElement.classList.remove('hidden');
        currentPage = targetPage;
        console.log(`📄 Switched to ${targetPage} page`);
      }
      
      // Update button states
      navButtons.forEach(b => b.classList.remove('bg-accent', 'text-white'));
      navButtons.forEach(b => b.classList.add('hover:bg-hover', 'text-text'));
      btn.classList.remove('hover:bg-hover', 'text-text');
      btn.classList.add('bg-accent', 'text-white');
    });
  });
}

// ========================================
// SIDEBAR TOGGLE
// ========================================
function initSidebarToggle() {
  const toggleBtn = document.getElementById('sidebarToggle');
  const sidebar = document.getElementById('sidebar');
  
  toggleBtn.addEventListener('click', () => {
    sidebar.classList.toggle('-translate-x-full');
    console.log('📱 Sidebar toggled');
  });
}

// ========================================
// DASHBOARD CONTROLS
// ========================================
function initDashboardControls() {
  // Motion control buttons
  const motionButtons = document.querySelectorAll('[data-command]');
  motionButtons.forEach(btn => {
    btn.addEventListener('click', () => {
      const command = btn.dataset.command;
      sendCommand(command);
      console.log(`🎮 Motion command: ${command}`);
    });
  });

  // Speed control
  const speedInput = document.querySelector('input[type="number"]');
  const speedSetBtn = speedInput.nextElementSibling;
  
    speedSetBtn.addEventListener('click', () => {
    const speed = speedInput.value;
      sendCommand(`SPEED ${speed}`);
    console.log(`⚡ Speed set to: ${speed}`);
    });
}

// ========================================
// JOINT CONTROLS (Raw Bot Controls)
// ========================================
function initJointControls() {
  // Initialize servo sliders
  const servoSliders = ['sliderJ1A', 'sliderJ2A', 'sliderJ1B', 'sliderJ2B'];
  servoSliders.forEach(sliderId => {
    const slider = document.getElementById(sliderId);
    const valueDisplay = document.getElementById(sliderId.replace('slider', 'val'));
    
    if (slider && valueDisplay) {
      // Update display on input
    slider.addEventListener('input', () => {
        const value = slider.value;
        valueDisplay.textContent = value + '°';
        servoPositions[sliderId.replace('slider', '')] = parseInt(value);
    });
    
      // Send command on change
    slider.addEventListener('change', () => {
        const joint = sliderId.replace('slider', '');
        const angle = slider.value;
        sendCommandWithROS2(`${joint} ${angle}`);
        console.log(`🔧 Joint command: ${joint} ${angle}°`);
      });
      
      // Auto-reset to 0 on release
    slider.addEventListener('mouseup', () => {
      slider.value = 0;
        valueDisplay.textContent = '0°';
        sendCommand(`${sliderId.replace('slider', '')} 0`);
    });

    slider.addEventListener('touchend', () => {
      slider.value = 0;
        valueDisplay.textContent = '0°';
        sendCommand(`${sliderId.replace('slider', '')} 0`);
      });
    }
  });
  
  // Initialize motion sliders
  const motionSliders = ['sliderFB', 'sliderLR'];
  motionSliders.forEach(sliderId => {
    const slider = document.getElementById(sliderId);
    const valueDisplay = document.getElementById(sliderId.replace('slider', 'val'));
    
    if (slider && valueDisplay) {
    slider.addEventListener('input', () => {
        const value = slider.value;
        valueDisplay.textContent = value;
        motionValues[sliderId.replace('slider', '')] = parseInt(value);
      });
      
      slider.addEventListener('change', () => {
        const command = sliderId === 'sliderFB' ? 'FWD' : 'LR';
        const value = slider.value;
        sendCommandWithROS2(`${command} ${value}`);
        console.log(`🚗 Motion command: ${command} ${value}`);
      });
      
      // Auto-reset to 0 on release
      slider.addEventListener('mouseup', () => {
      slider.value = 0; 
        valueDisplay.textContent = '0';
        sendCommand(sliderId === 'sliderFB' ? 'FWD 0' : 'LR 0');
      });
    }
  });
  
  // Initialize preset buttons
  initPresetButtons();
  
  // Initialize arm control buttons
  initArmButtons();
}

// ========================================
// PRESET BUTTONS
// ========================================
function initPresetButtons() {
  // Make setSliderValue globally accessible
  window.setSliderValue = setSliderValue;
  
  // Preset buttons are handled by onclick attributes in HTML
  // This function is called when preset buttons are clicked
}

function setSliderValue(sliderId, value) {
  const slider = document.getElementById(sliderId);
  const valueDisplay = document.getElementById(sliderId.replace('slider', 'val'));
      
      if (slider && valueDisplay) {
        slider.value = value;
    valueDisplay.textContent = value + (sliderId.includes('J') ? '°' : '');
        
        // Send command
    const joint = sliderId.replace('slider', '');
    sendCommandWithROS2(`${joint} ${value}`);
    console.log(`🎯 Preset command: ${joint} ${value}`);
  }
}

// ========================================
// ARM CONTROL BUTTONS
// ========================================
function initArmButtons() {
  const armButtons = {
    'initArmsBtn': 'INIT_ARMS',
    'resetArmsBtn': 'RESET_ARMS', 
    'openArmsBtn': 'OPEN_ARMS',
    'closeArmsBtn': 'CLOSE_ARMS'
  };
  
  Object.entries(armButtons).forEach(([buttonId, command]) => {
    const btn = document.getElementById(buttonId);
    if (btn) {
      btn.addEventListener('click', () => {
        sendCommand(command);
        console.log(`🦾 Arm command: ${command}`);
      });
    }
  });
}

// ========================================
// CAMERA CONTROLS
// ========================================
function initCameraControls() {
  // Camera sliders
  const cameraSliders = ['cameraSliderFB', 'cameraSliderLR'];
  cameraSliders.forEach(sliderId => {
    const slider = document.getElementById(sliderId);
    const valueDisplay = document.getElementById(sliderId.replace('cameraSlider', 'cameraVal'));
    
    if (slider && valueDisplay) {
      slider.addEventListener('input', () => {
        const value = slider.value;
        valueDisplay.textContent = value;
      });
      
      slider.addEventListener('change', () => {
        const command = sliderId === 'cameraSliderFB' ? 'FWD' : 'LR';
        const value = slider.value;
        sendCommandWithROS2(`${command} ${value}`);
        console.log(`📹 Camera command: ${command} ${value}`);
      });
    }
  });
  
  // Camera action buttons
  const cameraButtons = {
    'initArmsBtn': 'INIT_ARMS',
    'openCameraBtn': 'OPEN_CAMERA',
    'closeCameraBtn': 'CLOSE_CAMERA',
    'stopBtn': 'STOP'
  };
  
  Object.entries(cameraButtons).forEach(([buttonId, command]) => {
    const btn = document.getElementById(buttonId);
    if (btn) {
      btn.addEventListener('click', () => {
        sendCommand(command);
        console.log(`📹 Camera command: ${command}`);
      });
    }
  });
}

// ========================================
// TELEMETRY SYSTEM
// ========================================
function initTelemetry() {
  // Start polling for telemetry data
  setInterval(fetchTelemetry, 1000); // Update every second
  console.log('📊 Telemetry polling started');
}

function fetchTelemetry() {
  fetch('/api/telemetry')
    .then(response => response.json())
    .then(data => {
      updateTelemetryDisplay(data);
    })
    .catch(error => {
      console.error('❌ Telemetry fetch error:', error);
    });
}

function updateTelemetryDisplay(data) {
  // Update bot status
  updateElement('currentSpeed', data.bot_status?.current_speed || '0', ' m/s');
  updateElement('distanceTravelled', data.bot_status?.distance_travelled || '0.0', ' m');
  updateElement('batteryLevel', data.bot_status?.battery_level || '0', '%');
  updateElement('compassHeading', data.bot_status?.compass_heading || '0', '°');

  // Update voltage readings
  updateElement('armAVoltage', data.voltage?.arm_a || '0.0', 'V');
  updateElement('armBVoltage', data.voltage?.arm_b || '0.0', 'V');
  updateElement('mainBatteryVoltage', data.voltage?.main_battery || '0.0', 'V');
  updateElement('systemVoltage', data.voltage?.system || '0.0', 'V');

  // Update servo positions
  if (data.servo_positions) {
    updateElement('j1aServo1Pos', data.servo_positions.j1a_servo1 || '0', '°');
    updateElement('j1aServo2Pos', data.servo_positions.j1a_servo2 || '0', '°');
    updateElement('j2aServo1Pos', data.servo_positions.j2a_servo1 || '0', '°');
    updateElement('j2aServo2Pos', data.servo_positions.j2a_servo2 || '0', '°');
    updateElement('j1bServo1Pos', data.servo_positions.j1b_servo1 || '0', '°');
    updateElement('j1bServo2Pos', data.servo_positions.j1b_servo2 || '0', '°');
    updateElement('j2bServo1Pos', data.servo_positions.j2b_servo1 || '0', '°');
    updateElement('j2bServo2Pos', data.servo_positions.j2b_servo2 || '0', '°');
  }
}

function updateElement(elementId, value, suffix = '') {
  const element = document.getElementById(elementId);
  if (element) {
    element.textContent = value + suffix;
  }
}

// ========================================
// BACKEND COMMUNICATION
// ========================================
function initBackendConnection() {
  // Test connection on startup
  fetch('/api/status')
    .then(response => response.json())
    .then(data => {
      isConnected = data.connected;
      updateConnectionStatus();
      console.log('🔗 Backend connection status:', data);
    })
    .catch(error => {
      console.error('❌ Backend connection failed:', error);
      isConnected = false;
      updateConnectionStatus();
    });
}

function updateConnectionStatus() {
  const statusDot = document.getElementById('statusDot');
  const statusText = document.getElementById('statusText');
  
  if (statusDot && statusText) {
    if (isConnected) {
      statusDot.className = 'w-3 h-3 bg-accent2 rounded-full';
      statusText.textContent = 'Connected';
    } else {
      statusDot.className = 'w-3 h-3 bg-danger rounded-full';
      statusText.textContent = 'Disconnected';
    }
  }
}

function sendCommand(command) {
  if (!isConnected) {
    console.warn('⚠️ Not connected to backend');
    return;
  }
  
  fetch('/api/command', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ command: command })
  })
    .then(response => response.json())
    .then(data => {
    console.log('✅ Command sent:', command, 'Response:', data);
    addLogEntry(`Command: ${command}`);
    })
    .catch(error => {
    console.error('❌ Command failed:', error);
    addLogEntry(`Error: ${command} - ${error.message}`);
  });
}

function addLogEntry(message) {
  const log = document.getElementById('log');
  if (log) {
    const timestamp = new Date().toLocaleTimeString();
    const entry = document.createElement('div');
    entry.textContent = `[${timestamp}] ${message}`;
    log.appendChild(entry);
    log.scrollTop = log.scrollHeight;
  }
}

// ========================================
// ROS 2 INTEGRATION
// ========================================
function initROS2() {
  // Initialize ROS connection
  ros = new ROSLIB.Ros({
    url: 'ws://localhost:9090' // ROSBridge WebSocket server
  });

  ros.on('connection', () => {
    console.log('🔗 Connected to ROS 2 via ROSBridge');
    isRosConnected = true;
    addLogEntry('ROS2 Connected to ROSBridge');
    
    // Initialize publishers
    initializeROS2Publishers();
  });

  ros.on('error', (error) => {
    console.error('❌ Error connecting to ROS 2:', error);
    isRosConnected = false;
    addLogEntry(`ROS2 Connection error: ${error}`);
  });

  ros.on('close', () => {
    console.log('🔌 Disconnected from ROS 2');
    isRosConnected = false;
    addLogEntry('ROS2 Disconnected from ROSBridge');
  });
}

function initializeROS2Publishers() {
  // Joint Control Publisher
  jointControlPublisher = new ROSLIB.Topic({
    ros: ros,
    name: '/joint_control',
    messageType: 'std_msgs/String' // Can be changed to custom message type
  });

  // Bot Movement Publisher
  botMovePublisher = new ROSLIB.Topic({
    ros: ros,
    name: '/bot_move',
    messageType: 'geometry_msgs/Twist'
  });

  console.log('📡 ROS 2 Publishers initialized');
  addLogEntry('ROS2 Publishers initialized');
}

function publishJointControl(jointPositions) {
  if (!isRosConnected || !jointControlPublisher) {
    console.warn('⚠️ ROS 2 not connected');
    return;
  }

  // Create joint control message
  const jointMessage = new ROSLIB.Message({
    data: JSON.stringify(jointPositions)
  });

  jointControlPublisher.publish(jointMessage);
  console.log('📡 Joint control published:', jointPositions);
}

function publishBotMovement(movementCommand) {
  if (!isRosConnected || !botMovePublisher) {
    console.warn('⚠️ ROS 2 not connected');
    return;
  }

  // Create Twist message for bot movement
  const twistMessage = new ROSLIB.Message({
    linear: {
      x: movementCommand.linear_x || 0,
      y: movementCommand.linear_y || 0,
      z: 0
    },
    angular: {
      x: 0,
      y: 0,
      z: movementCommand.angular_z || 0
    }
  });

  botMovePublisher.publish(twistMessage);
  console.log('📡 Bot movement published:', movementCommand);
}

function convertCommandToMovement(command, value) {
  const speed = parseFloat(value) / 255.0; // Normalize speed to 0-1 range
  
  switch (command) {
    case "FWD":
      return { linear_x: speed, linear_y: 0, angular_z: 0 };
    case "BWD":
      return { linear_x: -speed, linear_y: 0, angular_z: 0 };
    case "LEFT":
      return { linear_x: 0, linear_y: 0, angular_z: speed };
    case "RIGHT":
      return { linear_x: 0, linear_y: 0, angular_z: -speed };
    case "LR":
      // Handle LR slider - positive for right, negative for left
      return { linear_x: 0, linear_y: 0, angular_z: -speed };
    case "STOP":
    case "STP":
      return { linear_x: 0, linear_y: 0, angular_z: 0 };
    default:
      return { linear_x: 0, linear_y: 0, angular_z: 0 };
  }
}

// Enhanced sendCommand function with ROS 2 integration
function sendCommandWithROS2(cmd) {
  // Parse the command
  const parts = cmd.split(' ');
  const command = parts[0];
  const value = parts[1] ? parseFloat(parts[1]) : 0;

  // Check if it's a joint command
  if (['J1A', 'J2A', 'J1B', 'J2B'].includes(command)) {
    // Update current positions
    servoPositions[command] = value;
    
    // Publish to ROS 2
    publishJointControl({ [command]: value });
  }
  // Check if it's a movement command
  else if (['FWD', 'BWD', 'LEFT', 'RIGHT', 'LR', 'STOP', 'STP'].includes(command)) {
    const movement = convertCommandToMovement(command, value);
    
    // Publish to ROS 2
    publishBotMovement(movement);
  }

  // Also send via original HTTP API
  sendCommand(cmd);
}

// ========================================
// KEYBOARD CONTROLS
// ========================================
document.addEventListener('keydown', (e) => {
  // Only handle arrow keys when on dashboard or joint-states page
  if (currentPage !== 'dashboard' && currentPage !== 'joint-states') return;
  
  const commands = {
    'ArrowUp': 'FWD',
    'ArrowDown': 'BWD', 
    'ArrowLeft': 'LEFT',
    'ArrowRight': 'RIGHT'
  };
  
  const command = commands[e.key];
  if (command) {
    e.preventDefault();
    sendCommandWithROS2(command);
    console.log(`⌨️ Keyboard command: ${command}`);
  }
});

// ========================================
// UTILITY FUNCTIONS
// ========================================
function clamp(value, min, max) {
  return Math.max(min, Math.min(max, value));
}

function debounce(func, wait) {
  let timeout;
  return function executedFunction(...args) {
    const later = () => {
      clearTimeout(timeout);
      func(...args);
    };
    clearTimeout(timeout);
    timeout = setTimeout(later, wait);
  };
}

// ========================================
// ERROR HANDLING
// ========================================
window.addEventListener('error', (e) => {
  console.error('❌ Global error:', e.error);
  addLogEntry(`Error: ${e.error.message}`);
});

// ========================================
// EXPORT FOR TESTING
// ========================================
// Make functions available for testing
window.RobotDashboard = {
  sendCommand,
  updateTelemetryDisplay,
  setSliderValue,
  isConnected: () => isConnected
};