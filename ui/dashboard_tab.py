"""
Main dashboard tab with video feed, controls, and orientation display
ROS2 integrated for robot control
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                               QLabel, QGroupBox, QGridLayout, QSlider, QSpinBox,
                               QScrollArea, QSizePolicy, QFrame)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QPixmap, QImage
import numpy as np

from ui.widgets.video_widget import VideoWidget
# Remove Isaac Sim viewer import - not needed for production
from ui.widgets.pwm_control_dialog import PWMControlDialog
from ui.widgets.arm_control_dialog import ArmControlDialog
# Remove camera control dialog import - using direct controls
from networking.production_ros2_client import get_production_ros2_manager


class DashboardTab(QWidget):
    """Main operational dashboard with ROS2 integration"""
    
    def __init__(self, api_client, ws_client):
        super().__init__()
        self.api_client = api_client
        self.ws_client = ws_client
        
        # Production ROS2 integration via WebSocket
        self.ros2_manager = get_production_ros2_manager(ws_client)
        self.ros2_client = None
        
        # Movement state
        self.current_linear = 0.0
        self.current_angular = 0.0
        
        # PWM configuration
        self.pwm_config = {
            'forward': 150,
            'backward': 150,
            'left': 120,
            'right': 120,
            'current_pwm': 150
        }
        
        # Arm configuration
        self.arm_positions = {
            'init_arms': {'J1A': 0, 'J2A': 0, 'J1B': 0, 'J2B': 0},
            'close_arms': {'J1A': -45, 'J2A': 45, 'J1B': -45, 'J2B': 45}
        }
        
        # Camera configuration
        self.camera_settings = {
            'pan_angle': 0.0,
            'tilt_angle': 0.0,
            'recording': False,
            'timelapse': False
        }
        
        # Servo joint configuration (3 servos for camera/sensor positioning)
        self.servo_positions = {
            'servo_1': 90,  # Pan servo (0-180°)
            'servo_2': 90,  # Tilt servo (0-180°) 
            'servo_3': 90   # Roll/Focus servo (0-180°)
        }
        
        self.setup_ui()
        self.setup_connections()
        self.start_ros2()
    
    def setup_ui(self):
        """Setup dashboard UI with 50/50 layout"""
        # Main layout - 50/50 split
        main_layout = QHBoxLayout(self)
        
        # Left side - Video and servos (50% width)
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        
        # Video feed with ML camera stream
        video_group = QGroupBox("Live ML Camera Feed")
        video_layout = QVBoxLayout()
        
        # Video widget with proper size policy
        self.video_widget = VideoWidget()
        self.video_widget.setMinimumSize(400, 300)
        self.video_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        video_layout.addWidget(self.video_widget)
        
        # Capture button
        capture_btn = QPushButton("Capture Image")
        capture_btn.clicked.connect(self.capture_image)
        video_layout.addWidget(capture_btn)
        
        video_group.setLayout(video_layout)
        left_layout.addWidget(video_group, stretch=3)
        
        # Servo Joint Control (below ML camera stream)
        servo_group = QGroupBox("Servo Joint Control")
        servo_layout = QVBoxLayout()
        
        # Servo 1 - Pan Control
        servo1_layout = QHBoxLayout()
        servo1_layout.addWidget(QLabel("Servo 1 (Pan):"))
        
        self.servo1_slider = QSlider(Qt.Horizontal)
        self.servo1_slider.setRange(0, 180)
        self.servo1_slider.setValue(90)
        self.servo1_slider.valueChanged.connect(lambda v: self.update_servo_position('servo_1', v))
        servo1_layout.addWidget(self.servo1_slider)
        
        self.servo1_spinbox = QSpinBox()
        self.servo1_spinbox.setRange(0, 180)
        self.servo1_spinbox.setValue(90)
        self.servo1_spinbox.setSuffix("°")
        self.servo1_spinbox.valueChanged.connect(self.servo1_slider.setValue)
        self.servo1_slider.valueChanged.connect(self.servo1_spinbox.setValue)
        servo1_layout.addWidget(self.servo1_spinbox)
        
        servo_layout.addLayout(servo1_layout)
        
        # Servo 2 - Tilt Control
        servo2_layout = QHBoxLayout()
        servo2_layout.addWidget(QLabel("Servo 2 (Tilt):"))
        
        self.servo2_slider = QSlider(Qt.Horizontal)
        self.servo2_slider.setRange(0, 180)
        self.servo2_slider.setValue(90)
        self.servo2_slider.valueChanged.connect(lambda v: self.update_servo_position('servo_2', v))
        servo2_layout.addWidget(self.servo2_slider)
        
        self.servo2_spinbox = QSpinBox()
        self.servo2_spinbox.setRange(0, 180)
        self.servo2_spinbox.setValue(90)
        self.servo2_spinbox.setSuffix("°")
        self.servo2_spinbox.valueChanged.connect(self.servo2_slider.setValue)
        self.servo2_slider.valueChanged.connect(self.servo2_spinbox.setValue)
        servo2_layout.addWidget(self.servo2_spinbox)
        
        servo_layout.addLayout(servo2_layout)
        
        # Servo 3 - Roll/Focus Control
        servo3_layout = QHBoxLayout()
        servo3_layout.addWidget(QLabel("Servo 3 (Roll):"))
        
        self.servo3_slider = QSlider(Qt.Horizontal)
        self.servo3_slider.setRange(0, 180)
        self.servo3_slider.setValue(90)
        self.servo3_slider.valueChanged.connect(lambda v: self.update_servo_position('servo_3', v))
        servo3_layout.addWidget(self.servo3_slider)
        
        self.servo3_spinbox = QSpinBox()
        self.servo3_spinbox.setRange(0, 180)
        self.servo3_spinbox.setValue(90)
        self.servo3_spinbox.setSuffix("°")
        self.servo3_spinbox.valueChanged.connect(self.servo3_slider.setValue)
        self.servo3_slider.valueChanged.connect(self.servo3_spinbox.setValue)
        servo3_layout.addWidget(self.servo3_spinbox)
        
        servo_layout.addLayout(servo3_layout)
        
        # Servo preset buttons
        preset_layout = QHBoxLayout()
        
        center_btn = QPushButton("Center All")
        center_btn.clicked.connect(self.center_all_servos)
        preset_layout.addWidget(center_btn)
        
        home_btn = QPushButton("Home Position")
        home_btn.clicked.connect(self.home_all_servos)
        preset_layout.addWidget(home_btn)
        
        servo_layout.addLayout(preset_layout)
        
        # Servo status
        self.servo_status_label = QLabel("Servos: Ready")
        self.servo_status_label.setStyleSheet("font-size: 12px; color: #2c3e50;")
        servo_layout.addWidget(self.servo_status_label)
        
        servo_group.setLayout(servo_layout)
        left_layout.addWidget(servo_group, stretch=1)
        
        # Add left widget to main layout (50% width)
        main_layout.addWidget(left_widget, stretch=1)
        
        # Right side - Controls (50% width)
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        
        # Manual control panel
        control_group = QGroupBox("ROS2 Manual Control")
        control_layout = QVBoxLayout()
        
        # PWM Control section
        pwm_section = QHBoxLayout()
        pwm_section.addWidget(QLabel("Current PWM:"))
        
        self.pwm_display = QLabel("150")
        self.pwm_display.setStyleSheet("font-weight: bold; color: #2196F3;")
        pwm_section.addWidget(self.pwm_display)
        
        pwm_config_btn = QPushButton("PWM Settings")
        pwm_config_btn.clicked.connect(self.open_pwm_dialog)
        pwm_section.addWidget(pwm_config_btn)
        
        pwm_section.addStretch()
        control_layout.addLayout(pwm_section)
        
        # Direction buttons with PWM values
        button_grid = QGridLayout()
        
        self.forward_btn = QPushButton("↑\nForward\nPWM: 150")
        self.forward_btn.setMinimumHeight(70)
        self.forward_btn.pressed.connect(lambda: self.move_robot_ros2('forward'))
        self.forward_btn.released.connect(self.stop_robot_ros2)
        button_grid.addWidget(self.forward_btn, 0, 1)
        
        self.left_btn = QPushButton("←\nLeft\nPWM: 120")
        self.left_btn.setMinimumHeight(70)
        self.left_btn.pressed.connect(lambda: self.move_robot_ros2('left'))
        self.left_btn.released.connect(self.stop_robot_ros2)
        button_grid.addWidget(self.left_btn, 1, 0)
        
        self.stop_btn = QPushButton("STOP\nROS2")
        self.stop_btn.setMinimumHeight(70)
        self.stop_btn.setStyleSheet("background-color: #ff4444; color: white; font-weight: bold;")
        self.stop_btn.clicked.connect(self.emergency_stop_ros2)
        button_grid.addWidget(self.stop_btn, 1, 1)
        
        self.right_btn = QPushButton("→\nRight\nPWM: 120")
        self.right_btn.setMinimumHeight(70)
        self.right_btn.pressed.connect(lambda: self.move_robot_ros2('right'))
        self.right_btn.released.connect(self.stop_robot_ros2)
        button_grid.addWidget(self.right_btn, 1, 2)
        
        self.backward_btn = QPushButton("↓\nBackward\nPWM: 150")
        self.backward_btn.setMinimumHeight(70)
        self.backward_btn.pressed.connect(lambda: self.move_robot_ros2('backward'))
        self.backward_btn.released.connect(self.stop_robot_ros2)
        button_grid.addWidget(self.backward_btn, 2, 1)
        
        control_layout.addLayout(button_grid)
        
        # Speed sliders removed - using fixed speed values
        
        control_group.setLayout(control_layout)
        right_layout.addWidget(control_group)
        
        # Arm Control Section
        arm_group = QGroupBox("Arm Control")
        arm_layout = QVBoxLayout()
        
        # Arm control buttons
        arm_btn_layout = QHBoxLayout()
        
        self.init_arms_btn = QPushButton("INIT Arms")
        self.init_arms_btn.setStyleSheet("background-color: #3498db; color: white; font-weight: bold;")
        self.init_arms_btn.clicked.connect(self.open_arm_control_dialog)
        arm_btn_layout.addWidget(self.init_arms_btn)
        
        self.close_arms_btn = QPushButton("CLOSE Arms")
        self.close_arms_btn.setStyleSheet("background-color: #e74c3c; color: white; font-weight: bold;")
        self.close_arms_btn.clicked.connect(self.close_arms_quick)
        arm_btn_layout.addWidget(self.close_arms_btn)
        
        arm_layout.addLayout(arm_btn_layout)
        
        # Joint control button
        joint_control_btn = QPushButton("Joint Control & Settings")
        joint_control_btn.setStyleSheet("background-color: #9b59b6; color: white;")
        joint_control_btn.clicked.connect(self.open_arm_control_dialog)
        arm_layout.addWidget(joint_control_btn)
        
        # Current arm status
        self.arm_status_label = QLabel("Arms Status: Ready")
        self.arm_status_label.setStyleSheet("font-size: 12px; color: #2c3e50;")
        arm_layout.addWidget(self.arm_status_label)
        
        arm_group.setLayout(arm_layout)
        right_layout.addWidget(arm_group)
        
        # Advanced Camera Control
        camera_group = QGroupBox("Advanced Camera Control")
        camera_layout = QVBoxLayout()
        
        # Quick camera buttons
        quick_camera_layout = QHBoxLayout()
        
        self.camera_open_btn = QPushButton("OPEN Camera")
        self.camera_open_btn.setStyleSheet("background-color: #2ecc71; color: white; font-weight: bold;")
        self.camera_open_btn.clicked.connect(lambda: self.camera_command("OPEN"))
        quick_camera_layout.addWidget(self.camera_open_btn)
        
        self.camera_close_btn = QPushButton("CLOSE Camera")
        self.camera_close_btn.setStyleSheet("background-color: #e74c3c; color: white; font-weight: bold;")
        self.camera_close_btn.clicked.connect(lambda: self.camera_command("CLOSE"))
        quick_camera_layout.addWidget(self.camera_close_btn)
        
        camera_layout.addLayout(quick_camera_layout)
        
        # Advanced camera controls
        advanced_camera_layout = QHBoxLayout()
        
        # Remove camera control dialog - use direct controls instead
        
        capture_btn = QPushButton("Quick Capture")
        capture_btn.setStyleSheet("background-color: #f39c12; color: white;")
        capture_btn.clicked.connect(self.quick_capture)
        advanced_camera_layout.addWidget(capture_btn)
        
        camera_layout.addLayout(advanced_camera_layout)
        
        # Quick Pan/Tilt controls removed - use servo sliders instead
        
        # Camera status
        self.camera_status_label = QLabel("Camera Status: Ready")
        self.camera_status_label.setStyleSheet("font-size: 12px; color: #2c3e50;")
        camera_layout.addWidget(self.camera_status_label)
        
        camera_group.setLayout(camera_layout)
        right_layout.addWidget(camera_group)
        
        # Lights Control
        lights_group = QGroupBox("Lighting Control")
        lights_layout = QVBoxLayout()
        
        # Main lights button
        self.lights_btn = QPushButton("Lights: OFF")
        self.lights_btn.setStyleSheet("background-color: #95a5a6;")
        self.lights_btn.clicked.connect(self.toggle_lights)
        self.lights_on = False
        lights_layout.addWidget(self.lights_btn)
        
        # Brightness control
        brightness_layout = QHBoxLayout()
        brightness_layout.addWidget(QLabel("Brightness:"))
        
        self.brightness_slider = QSlider(Qt.Horizontal)
        self.brightness_slider.setRange(0, 100)
        self.brightness_slider.setValue(80)
        self.brightness_slider.valueChanged.connect(self.update_brightness)
        brightness_layout.addWidget(self.brightness_slider)
        
        self.brightness_label = QLabel("80%")
        brightness_layout.addWidget(self.brightness_label)
        
        lights_layout.addLayout(brightness_layout)
        
        lights_group.setLayout(lights_layout)
        right_layout.addWidget(lights_group)
        
        # Mode Control
        mode_group = QGroupBox("Control Mode")
        mode_layout = QVBoxLayout()
        
        mode_btn_layout = QHBoxLayout()
        self.manual_mode_btn = QPushButton("Manual")
        self.manual_mode_btn.setStyleSheet("background-color: #3498db; font-weight: bold;")
        self.manual_mode_btn.clicked.connect(lambda: self.set_mode("manual"))
        mode_btn_layout.addWidget(self.manual_mode_btn)
        
        self.auto_mode_btn = QPushButton("Autonomous")
        self.auto_mode_btn.setStyleSheet("background-color: #95a5a6;")
        self.auto_mode_btn.clicked.connect(lambda: self.set_mode("autonomous"))
        mode_btn_layout.addWidget(self.auto_mode_btn)
        mode_layout.addLayout(mode_btn_layout)
        
        self.mode_label = QLabel("Current Mode: Manual")
        self.mode_label.setAlignment(Qt.AlignCenter)
        mode_layout.addWidget(self.mode_label)
        
        mode_group.setLayout(mode_layout)
        right_layout.addWidget(mode_group)
        
        # Mission status
        status_group = QGroupBox("Mission Status")
        status_layout = QVBoxLayout()
        
        self.mission_status_label = QLabel("Ready")
        self.mission_status_label.setStyleSheet("font-size: 14px;")
        status_layout.addWidget(self.mission_status_label)
        
        self.distance_label = QLabel("Distance: 0.0 m")
        status_layout.addWidget(self.distance_label)
        
        self.runtime_label = QLabel("Runtime: 00:00:00")
        status_layout.addWidget(self.runtime_label)
        
        status_group.setLayout(status_layout)
        right_layout.addWidget(status_group)
        
        # Connection status
        conn_group = QGroupBox("Connection Info")
        conn_layout = QVBoxLayout()
        
        self.video_fps_label = QLabel("Video FPS: 0")
        conn_layout.addWidget(self.video_fps_label)
        
        self.latency_label = QLabel("Latency: 0 ms")
        conn_layout.addWidget(self.latency_label)
        
        conn_group.setLayout(conn_layout)
        right_layout.addWidget(conn_group)
        
        right_layout.addStretch()
        
        # Set layout for right widget
        right_widget.setLayout(right_layout)
        
        # Add scroll area for right panel (50% width)
        scroll_area = QScrollArea()
        scroll_area.setWidget(right_widget)
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        main_layout.addWidget(scroll_area, stretch=1)
    
    def setup_connections(self):
        """Setup signal connections"""
        self.ws_client.video_frame_received.connect(self.update_video)
        self.ws_client.orientation_received.connect(self.update_orientation)
        self.ws_client.simulation_data_received.connect(self.update_simulation)
    
    def move_robot(self, linear, angular):
        """Send movement command to robot"""
        # Use fixed speed values (no speed sliders)
        self.current_linear = linear * 0.5  # 50% speed
        self.current_angular = angular * 0.5  # 50% speed
        
        try:
            self.api_client.move(self.current_linear, self.current_angular)
            self.mission_status_label.setText(f"Moving: L={self.current_linear:.2f} A={self.current_angular:.2f}")
        except Exception as e:
            self.mission_status_label.setText(f"Error: {str(e)}")
    
    def stop_robot(self):
        """Stop robot movement"""
        self.current_linear = 0.0
        self.current_angular = 0.0
        try:
            self.api_client.stop()
            self.mission_status_label.setText("Stopped")
        except Exception as e:
            self.mission_status_label.setText(f"Error: {str(e)}")
    
    def emergency_stop(self):
        """Emergency stop"""
        self.stop_robot()
        self.mission_status_label.setText("EMERGENCY STOP")
        self.mission_status_label.setStyleSheet("color: red; font-weight: bold; font-size: 14px;")
    
    def capture_image(self):
        """Capture current frame"""
        try:
            result = self.api_client.capture_image()
            self.mission_status_label.setText("Image captured")
        except Exception as e:
            self.mission_status_label.setText(f"Capture error: {str(e)}")
    
    def update_video(self, frame):
        """Update video display"""
        try:
            self.video_widget.update_frame(frame)
            # Update status to show video is working
            self.mission_status_label.setText("Video: Live")
            self.mission_status_label.setStyleSheet("color: green;")
        except Exception as e:
            print(f"Video update error: {e}")
            self.mission_status_label.setText(f"Video error: {e}")
            self.mission_status_label.setStyleSheet("color: red;")
    
    def update_orientation(self, orientation):
        """Update orientation display"""
        roll = orientation.get('roll', 0)
        pitch = orientation.get('pitch', 0)
        yaw = orientation.get('yaw', 0)
        self.orientation_widget.update_orientation(roll, pitch, yaw)
    
    def update_simulation(self, sim_data):
        """Update simulation sync data"""
        # Update robot visualization with joint positions
        if 'joint_positions' in sim_data:
            self.orientation_widget.update_joint_positions(sim_data['joint_positions'])
        
        # Update orientation if available
        if 'orientation' in sim_data:
            orientation = sim_data['orientation']
            if isinstance(orientation, (list, tuple)) and len(orientation) >= 3:
                roll, pitch, yaw = orientation[:3]
                self.orientation_widget.update_orientation(roll, pitch, yaw)
    
    def update_robot_joints(self, joint_positions):
        """Update robot joint positions for visualization"""
        self.isaac_viewport.update_joint_positions(joint_positions)
    
    def update_imu_data(self, imu_data):
        """Update robot orientation from IMU data"""
        try:
            if 'orientation' in imu_data:
                orientation = imu_data['orientation']
                
                # Handle different orientation data formats
                if isinstance(orientation, dict):
                    roll = orientation.get('roll', 0.0)
                    pitch = orientation.get('pitch', 0.0) 
                    yaw = orientation.get('yaw', 0.0)
                elif isinstance(orientation, (list, tuple)) and len(orientation) >= 3:
                    roll, pitch, yaw = orientation[:3]
                else:
                    return
                
                # Update Isaac Sim viewport and orientation display
                self.isaac_viewport.update_orientation(roll, pitch, yaw)
                self.update_orientation({'roll': roll, 'pitch': pitch, 'yaw': yaw})
                
        except Exception as e:
            print(f"Error updating IMU data: {e}")
    
    # Speed display method removed - using fixed speeds
    
    def camera_command(self, command):
        """Send camera open/close command"""
        try:
            self.api_client.camera_control(command)
            self.mission_status_label.setText(f"Camera: {command}")
            
            # Disable buttons during sequence (3-4 seconds)
            self.camera_open_btn.setEnabled(False)
            self.camera_close_btn.setEnabled(False)
            
            # Re-enable after sequence completes
            from PySide6.QtCore import QTimer
            QTimer.singleShot(4000, lambda: self.camera_open_btn.setEnabled(True))
            QTimer.singleShot(4000, lambda: self.camera_close_btn.setEnabled(True))
            
        except Exception as e:
            self.mission_status_label.setText(f"Camera error: {str(e)}")
    
    def toggle_lights(self):
        """Toggle lights on/off"""
        try:
            self.lights_on = not self.lights_on
            self.api_client.lights_control(self.lights_on)
            
            if self.lights_on:
                self.lights_btn.setText("Lights: ON")
                self.lights_btn.setStyleSheet("background-color: #f39c12; font-weight: bold;")
            else:
                self.lights_btn.setText("Lights: OFF")
                self.lights_btn.setStyleSheet("background-color: #95a5a6;")
            
            self.mission_status_label.setText(f"Lights: {'ON' if self.lights_on else 'OFF'}")
        except Exception as e:
            self.mission_status_label.setText(f"Lights error: {str(e)}")
    
    def set_mode(self, mode):
        """Set control mode (manual/autonomous)"""
        try:
            # Send to both API client and ROS2
            self.api_client.mode_control(mode)
            
            if self.ros2_client:
                self.ros2_client.send_mode_command(mode)
            
            self.mode_label.setText(f"Current Mode: {mode.capitalize()}")
            
            # Update button styles
            if mode == "manual":
                self.manual_mode_btn.setStyleSheet("background-color: #3498db; font-weight: bold;")
                self.auto_mode_btn.setStyleSheet("background-color: #95a5a6;")
            else:
                self.manual_mode_btn.setStyleSheet("background-color: #95a5a6;")
                self.auto_mode_btn.setStyleSheet("background-color: #3498db; font-weight: bold;")
            
            self.mission_status_label.setText(f"Mode: {mode.capitalize()}")
        except Exception as e:
            self.mission_status_label.setText(f"Mode error: {str(e)}")
    
    def start_ros2(self):
        """Initialize API connection"""
        try:
            if self.api_client.check_connection():
                self.mission_status_label.setText("API Connected")
                self.mission_status_label.setStyleSheet("color: green;")
            else:
                self.mission_status_label.setText("API Disconnected")
                self.mission_status_label.setStyleSheet("color: red;")
        except Exception as e:
            self.mission_status_label.setText(f"API Error: {e}")
            self.mission_status_label.setStyleSheet("color: red;")
    
    def handle_ros2_feedback(self, msg_type: str, data):
        """Handle feedback from ROS2"""
        if msg_type == 'joint_states':
            # Update joint visualization and arm status
            self.update_arm_status(data)
        elif msg_type == 'status':
            self.mission_status_label.setText(f"Robot Status: {data}")
    
    def move_robot_ros2(self, direction: str):
        """Send movement command via API client"""
        if not self.api_client.check_connection():
            self.mission_status_label.setText("Pi5 not connected")
            return
        
        # Get PWM value for direction
        pwm_value = self.pwm_config.get(direction, 150)
        self.pwm_config['current_pwm'] = pwm_value
        self.pwm_display.setText(str(pwm_value))
        
        # Convert direction to velocity commands
        linear_x = 0.0
        angular_z = 0.0
        
        if direction == 'forward':
            linear_x = 0.5  # m/s
        elif direction == 'backward':
            linear_x = -0.5
        elif direction == 'left':
            angular_z = 0.5  # rad/s
        elif direction == 'right':
            angular_z = -0.5
        
        # Apply fixed speed multipliers (50%)
        linear_x *= 0.5
        angular_z *= 0.5
        
        # Send API commands
        try:
            result = self.api_client.move(linear_x, angular_z)
            self.mission_status_label.setText(f"API {direction.title()}: PWM={pwm_value}")
            self.mission_status_label.setStyleSheet("color: blue;")
        except Exception as e:
            self.mission_status_label.setText(f"Movement failed: {e}")
            self.mission_status_label.setStyleSheet("color: red;")
    
    def stop_robot_ros2(self):
        """Stop robot via API"""
        try:
            result = self.api_client.stop()
            self.mission_status_label.setText("API Stopped")
            self.mission_status_label.setStyleSheet("color: orange;")
        except Exception as e:
            self.mission_status_label.setText(f"Stop failed: {e}")
            self.mission_status_label.setStyleSheet("color: red;")
    
    def emergency_stop_ros2(self):
        """Emergency stop via API"""
        try:
            result = self.api_client.stop()
            self.mission_status_label.setText("API EMERGENCY STOP")
            self.mission_status_label.setStyleSheet("color: red; font-weight: bold;")
        except Exception as e:
            self.mission_status_label.setText(f"Emergency stop failed: {e}")
            self.mission_status_label.setStyleSheet("color: red;")
    
    def open_pwm_dialog(self):
        """Open PWM configuration dialog"""
        dialog = PWMControlDialog(self)
        dialog.pwm_values_changed.connect(self.update_pwm_config)
        
        # Set current values
        dialog.pwm_config.update(self.pwm_config)
        
        dialog.exec()
    
    def update_pwm_config(self, new_config: dict):
        """Update PWM configuration"""
        self.pwm_config.update(new_config)
        
        # Update button labels
        self.forward_btn.setText(f"↑\nForward\nPWM: {self.pwm_config['forward']}")
        self.backward_btn.setText(f"↓\nBackward\nPWM: {self.pwm_config['backward']}")
        self.left_btn.setText(f"←\nLeft\nPWM: {self.pwm_config['left']}")
        self.right_btn.setText(f"→\nRight\nPWM: {self.pwm_config['right']}")
        
        # Handle test commands
        if 'test_direction' in new_config:
            direction = new_config['test_direction']
            pwm = new_config['test_pwm']
            
            if self.ros2_client:
                # Send test command
                if direction == 'forward':
                    self.ros2_client.send_velocity_command(0.3, 0.0)
                elif direction == 'backward':
                    self.ros2_client.send_velocity_command(-0.3, 0.0)
                elif direction == 'left':
                    self.ros2_client.send_velocity_command(0.0, 0.5)
                elif direction == 'right':
                    self.ros2_client.send_velocity_command(0.0, -0.5)
                
                self.ros2_client.send_pwm_command(pwm)
                
                # Stop after 1 second
                QTimer.singleShot(1000, self.stop_robot_ros2)
                
                self.mission_status_label.setText(f"Testing {direction}: PWM={pwm}")
        
        self.mission_status_label.setText("PWM Config Updated")
    
    def open_arm_control_dialog(self):
        """Open arm control and joint configuration dialog"""
        dialog = ArmControlDialog(self)
        dialog.arm_command_sent.connect(self.handle_arm_command)
        dialog.joint_command_sent.connect(self.handle_joint_command)
        
        # Set current arm positions
        dialog.arm_positions.update(self.arm_positions)
        
        dialog.exec()
    
    def close_arms_quick(self):
        """Quick close arms using current close configuration"""
        self.handle_arm_command('close_arms', self.arm_positions['close_arms'])
    
    def handle_arm_command(self, command_type: str, positions: dict):
        """Handle arm command from dialog"""
        try:
            if command_type == 'init_arms':
                # Send INIT arms command
                self.send_arm_positions(positions)
                self.arm_status_label.setText("Arms Status: INIT Position")
                self.mission_status_label.setText("INIT Arms Command Sent")
                
            elif command_type == 'close_arms':
                # Send CLOSE arms command
                self.send_arm_positions(positions)
                self.arm_status_label.setText("Arms Status: CLOSED Position")
                self.mission_status_label.setText("CLOSE Arms Command Sent")
                
            elif command_type == 'test_init':
                # Test INIT position
                self.send_arm_positions(positions)
                self.arm_status_label.setText("Arms Status: Testing INIT")
                self.mission_status_label.setText("Testing INIT Position")
                
                # Return to previous position after 2 seconds
                QTimer.singleShot(2000, lambda: self.mission_status_label.setText("Test Complete"))
                
            elif command_type == 'test_close':
                # Test CLOSE position
                self.send_arm_positions(positions)
                self.arm_status_label.setText("Arms Status: Testing CLOSE")
                self.mission_status_label.setText("Testing CLOSE Position")
                
                # Return to previous position after 2 seconds
                QTimer.singleShot(2000, lambda: self.mission_status_label.setText("Test Complete"))
            
            # Update stored positions
            if command_type in ['init_arms', 'close_arms']:
                self.arm_positions[command_type] = positions.copy()
                
        except Exception as e:
            self.mission_status_label.setText(f"Arm Command Error: {str(e)}")
            self.arm_status_label.setText("Arms Status: Error")
    
    def handle_joint_command(self, joint: str, angle: float):
        """Handle real-time joint command from dialog"""
        try:
            if self.ros2_client:
                # Send individual joint command via ROS2
                joint_positions = {joint: angle}
                self.ros2_client.send_joint_command(joint_positions)
                
                # Update status
                self.arm_status_label.setText(f"Joint {joint}: {angle:.1f}°")
                
            else:
                # Send via API client
                self.api_client.send_joint_command(joint, int(angle))
                self.arm_status_label.setText(f"Joint {joint}: {angle:.1f}°")
                
        except Exception as e:
            self.mission_status_label.setText(f"Joint Command Error: {str(e)}")
    
    def send_arm_positions(self, positions: dict):
        """Send arm positions to robot"""
        try:
            if self.ros2_client:
                # Send all joint positions via ROS2
                self.ros2_client.send_joint_command(positions)
                
                # Also send individual commands for immediate response
                for joint, angle in positions.items():
                    joint_pos = {joint: float(angle)}
                    self.ros2_client.send_joint_command(joint_pos)
                
            else:
                # Send via API client
                for joint, angle in positions.items():
                    self.api_client.send_joint_command(joint, angle)
            
            # Log the command
            joint_str = ", ".join([f"{j}:{a}°" for j, a in positions.items()])
            print(f"Arm positions sent: {joint_str}")
            
        except Exception as e:
            raise Exception(f"Failed to send arm positions: {str(e)}")
    
    def update_arm_status(self, joint_states: dict):
        """Update arm status from joint state feedback"""
        if joint_states:
            # Update arm status display with current joint positions
            status_parts = []
            for joint in ['J1A', 'J2A', 'J1B', 'J2B']:
                if joint in joint_states:
                    angle = joint_states[joint]
                    status_parts.append(f"{joint}:{angle:.0f}°")
            
            if status_parts:
                self.arm_status_label.setText(f"Arms: {', '.join(status_parts[:2])}")  # Show first 2 joints
    
    def open_camera_control_dialog(self):
        """Open advanced camera control dialog"""
        dialog = CameraControlDialog(self)
        dialog.camera_command_sent.connect(self.handle_camera_command)
        dialog.pan_tilt_command_sent.connect(self.handle_pan_tilt_command)
        dialog.capture_command_sent.connect(self.handle_capture_command)
        
        # Set current camera settings
        dialog.camera_settings.update(self.camera_settings)
        
        dialog.exec()
    
    def handle_camera_command(self, command_type: str, parameters: dict):
        """Handle camera command from dialog"""
        try:
            if command_type == 'apply_settings':
                # Apply camera settings
                self.camera_settings.update(parameters)
                self.camera_status_label.setText("Camera: Settings Applied")
                self.mission_status_label.setText("Camera settings updated")
                
            elif command_type == 'open_sequence':
                # Execute camera open sequence
                self.camera_command("OPEN")
                self.camera_status_label.setText("Camera: Opening...")
                
            elif command_type == 'close_sequence':
                # Execute camera close sequence
                self.camera_command("CLOSE")
                self.camera_status_label.setText("Camera: Closing...")
                
            elif command_type == 'custom_sequence':
                # Execute custom sequence
                sequence = parameters.get('sequence', [])
                self.execute_camera_sequence(sequence)
                self.camera_status_label.setText(f"Camera: Custom Sequence ({len(sequence)} steps)")
                
            elif command_type == 'emergency_stop':
                # Emergency stop camera operations
                self.emergency_stop_camera()
                
        except Exception as e:
            self.mission_status_label.setText(f"Camera Command Error: {str(e)}")
            self.camera_status_label.setText("Camera: Error")
    
    def handle_pan_tilt_command(self, pan: float, tilt: float):
        """Handle pan/tilt command from dialog"""
        try:
            self.camera_settings['pan_angle'] = pan
            self.camera_settings['tilt_angle'] = tilt
            
            if self.ros2_client:
                # Send pan/tilt commands via ROS2
                self.ros2_client.send_camera_pan(pan)
                self.ros2_client.send_camera_tilt(tilt)
            else:
                # Send via API client (if available)
                pass
            
            self.camera_status_label.setText(f"Camera: Pan {pan:.0f}°, Tilt {tilt:.0f}°")
            
        except Exception as e:
            self.mission_status_label.setText(f"Pan/Tilt Error: {str(e)}")
    
    def handle_capture_command(self, capture_type: str, settings: dict):
        """Handle capture command from dialog"""
        try:
            if capture_type == 'single':
                # Single image capture
                self.capture_image()
                self.camera_status_label.setText("Camera: Image Captured")
                
            elif capture_type == 'timestamped':
                # Timestamped capture
                self.capture_image_with_timestamp()
                self.camera_status_label.setText("Camera: Timestamped Capture")
                
            elif capture_type == 'burst':
                # Burst capture
                count = settings.get('count', 5)
                self.start_burst_capture(count)
                self.camera_status_label.setText(f"Camera: Burst Capture ({count} images)")
                
            elif capture_type == 'timelapse_start':
                # Start time-lapse
                interval = settings.get('interval', 5)
                self.start_timelapse(interval)
                self.camera_settings['timelapse'] = True
                self.camera_status_label.setText(f"Camera: Time-lapse ({interval}s)")
                
            elif capture_type == 'timelapse_stop':
                # Stop time-lapse
                self.stop_timelapse()
                self.camera_settings['timelapse'] = False
                self.camera_status_label.setText("Camera: Time-lapse Stopped")
                
            elif capture_type == 'record_start':
                # Start recording
                duration = settings.get('duration', 30)
                self.start_recording(duration)
                self.camera_settings['recording'] = True
                self.camera_status_label.setText(f"Camera: Recording ({duration}s)")
                
            elif capture_type == 'record_stop':
                # Stop recording
                self.stop_recording()
                self.camera_settings['recording'] = False
                self.camera_status_label.setText("Camera: Recording Stopped")
                
        except Exception as e:
            self.mission_status_label.setText(f"Capture Error: {str(e)}")
    
    def quick_capture(self):
        """Quick image capture"""
        try:
            result = self.api_client.capture_image()
            self.camera_status_label.setText("Camera: Quick Capture Done")
            self.mission_status_label.setText("Image captured")
        except Exception as e:
            self.mission_status_label.setText(f"Capture error: {str(e)}")
    
    # Quick pan/tilt method removed - use servo sliders instead
    
    def update_brightness(self, value: int):
        """Update light brightness"""
        self.brightness_label.setText(f"{value}%")
        
        try:
            if self.ros2_client:
                self.ros2_client.send_lights_command(value)
            else:
                # Send via API if available
                pass
            
            # Update lights button if brightness changes
            if value > 0 and not self.lights_on:
                self.lights_on = True
                self.lights_btn.setText("Lights: ON")
                self.lights_btn.setStyleSheet("background-color: #f39c12; font-weight: bold;")
            elif value == 0 and self.lights_on:
                self.lights_on = False
                self.lights_btn.setText("Lights: OFF")
                self.lights_btn.setStyleSheet("background-color: #95a5a6;")
                
        except Exception as e:
            self.mission_status_label.setText(f"Brightness error: {str(e)}")
    
    def execute_camera_sequence(self, sequence: list):
        """Execute custom camera sequence"""
        # This would send the sequence to the robot
        # For now, just log it
        print(f"Executing camera sequence: {len(sequence)} steps")
        for i, step in enumerate(sequence):
            print(f"Step {i+1}: {step}")
    
    def capture_image_with_timestamp(self):
        """Capture image with timestamp overlay"""
        try:
            # Enhanced capture with timestamp
            result = self.api_client.capture_image()
            self.mission_status_label.setText("Timestamped image captured")
        except Exception as e:
            self.mission_status_label.setText(f"Capture error: {str(e)}")
    
    def start_burst_capture(self, count: int):
        """Start burst capture"""
        try:
            # Implement burst capture logic
            self.mission_status_label.setText(f"Burst capture started: {count} images")
        except Exception as e:
            self.mission_status_label.setText(f"Burst capture error: {str(e)}")
    
    def start_timelapse(self, interval: int):
        """Start time-lapse capture"""
        try:
            # Implement time-lapse logic
            self.mission_status_label.setText(f"Time-lapse started: {interval}s interval")
        except Exception as e:
            self.mission_status_label.setText(f"Time-lapse error: {str(e)}")
    
    def stop_timelapse(self):
        """Stop time-lapse capture"""
        try:
            self.mission_status_label.setText("Time-lapse stopped")
        except Exception as e:
            self.mission_status_label.setText(f"Time-lapse stop error: {str(e)}")
    
    def start_recording(self, duration: int):
        """Start video recording"""
        try:
            # Implement recording logic
            self.mission_status_label.setText(f"Recording started: {duration}s")
        except Exception as e:
            self.mission_status_label.setText(f"Recording error: {str(e)}")
    
    def stop_recording(self):
        """Stop video recording"""
        try:
            self.mission_status_label.setText("Recording stopped")
        except Exception as e:
            self.mission_status_label.setText(f"Recording stop error: {str(e)}")
    
    def emergency_stop_camera(self):
        """Emergency stop all camera operations"""
        try:
            # Stop all camera operations
            self.camera_settings['recording'] = False
            self.camera_settings['timelapse'] = False
            
            self.camera_status_label.setText("Camera: EMERGENCY STOP")
            self.mission_status_label.setText("Camera operations stopped")
            
        except Exception as e:
            self.mission_status_label.setText(f"Emergency stop error: {str(e)}")
    
    # Servo Control Methods
    def update_servo_position(self, servo_name: str, angle: int):
        """Update servo position and send command"""
        try:
            self.servo_positions[servo_name] = angle
            
            # Send servo command via ROS2 or API
            if self.ros2_client:
                self.ros2_client.send_servo_command(servo_name, angle)
            else:
                # Send via API client if available
                self.api_client.send_servo_command(servo_name, angle)
            
            # Update status
            servo_display = servo_name.replace('_', ' ').title()
            self.servo_status_label.setText(f"{servo_display}: {angle}°")
            
            # Log the command
            print(f"Servo {servo_name} set to {angle}°")
            
        except Exception as e:
            self.mission_status_label.setText(f"Servo Error: {str(e)}")
            print(f"Error controlling servo {servo_name}: {e}")
    
    def center_all_servos(self):
        """Center all servos to 90 degrees"""
        try:
            for servo_name in self.servo_positions.keys():
                self.servo_positions[servo_name] = 90
            
            # Update sliders
            self.servo1_slider.setValue(90)
            self.servo2_slider.setValue(90)
            self.servo3_slider.setValue(90)
            
            # Send commands
            if self.ros2_client:
                for servo_name in self.servo_positions.keys():
                    self.ros2_client.send_servo_command(servo_name, 90)
            else:
                for servo_name in self.servo_positions.keys():
                    self.api_client.send_servo_command(servo_name, 90)
            
            self.servo_status_label.setText("All Servos: Centered (90°)")
            self.mission_status_label.setText("All servos centered")
            
        except Exception as e:
            self.mission_status_label.setText(f"Center Servos Error: {str(e)}")
    
    def home_all_servos(self):
        """Move all servos to home position (0 degrees)"""
        try:
            for servo_name in self.servo_positions.keys():
                self.servo_positions[servo_name] = 0
            
            # Update sliders
            self.servo1_slider.setValue(0)
            self.servo2_slider.setValue(0)
            self.servo3_slider.setValue(0)
            
            # Send commands
            if self.ros2_client:
                for servo_name in self.servo_positions.keys():
                    self.ros2_client.send_servo_command(servo_name, 0)
            else:
                for servo_name in self.servo_positions.keys():
                    self.api_client.send_servo_command(servo_name, 0)
            
            self.servo_status_label.setText("All Servos: Home Position (0°)")
            self.mission_status_label.setText("All servos moved to home")
            
        except Exception as e:
            self.mission_status_label.setText(f"Home Servos Error: {str(e)}")
    
    def get_servo_positions(self):
        """Get current servo positions"""
        return self.servo_positions.copy()