"""
Joint Control tab for individual servo/joint control
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                               QLabel, QGroupBox, QSlider, QCheckBox, QTextEdit,
                               QGridLayout, QScrollArea)
from PySide6.QtCore import Qt, Signal


class JointControlTab(QWidget):
    """Individual joint/servo control interface"""
    
    joint_command_sent = Signal(str, int)  # joint_name, angle
    joint_positions_changed = Signal(dict)  # All joint positions
    
    def __init__(self, api_client):
        super().__init__()
        self.api_client = api_client
        self.mirror_arms = False
        
        # Joint positions
        self.joint_positions = {
            'J1A': 0, 'J2A': 0,
            'J1B': 0, 'J2B': 0
        }
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup joint control UI"""
        main_layout = QVBoxLayout()
        
        # Header with controls
        header_layout = QHBoxLayout()
        
        title = QLabel("Raw Bot Controls - Joint/Servo Control")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Mirror arms checkbox
        self.mirror_checkbox = QCheckBox("Mirror Arms")
        self.mirror_checkbox.stateChanged.connect(self.toggle_mirror_arms)
        header_layout.addWidget(self.mirror_checkbox)
        
        main_layout.addLayout(header_layout)
        
        # Arm control buttons
        button_group = QGroupBox("Arm Control")
        button_layout = QHBoxLayout()
        
        init_btn = QPushButton("Init Arms")
        init_btn.clicked.connect(lambda: self.send_arm_command("INIT_ARMS"))
        button_layout.addWidget(init_btn)
        
        reset_btn = QPushButton("Reset Arms")
        reset_btn.setStyleSheet("background-color: #f39c12;")
        reset_btn.clicked.connect(lambda: self.send_arm_command("RESET_ARMS"))
        button_layout.addWidget(reset_btn)
        
        open_btn = QPushButton("Open Arms")
        open_btn.setStyleSheet("background-color: #2ecc71;")
        open_btn.clicked.connect(lambda: self.send_arm_command("OPEN_ARMS"))
        button_layout.addWidget(open_btn)
        
        close_btn = QPushButton("Close Arms")
        close_btn.setStyleSheet("background-color: #e74c3c;")
        close_btn.clicked.connect(lambda: self.send_arm_command("CLOSE_ARMS"))
        button_layout.addWidget(close_btn)
        
        button_group.setLayout(button_layout)
        main_layout.addWidget(button_group)
        
        # Scroll area for joint controls
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout()
        
        # Dual arm servo controls
        arms_layout = QHBoxLayout()
        
        # Arm 1 controls
        arm1_group = self.create_arm_controls("Arm 1", ['J1A', 'J2A'])
        arms_layout.addWidget(arm1_group)
        
        # Arm 2 controls
        arm2_group = self.create_arm_controls("Arm 2", ['J1B', 'J2B'])
        arms_layout.addWidget(arm2_group)
        
        scroll_layout.addLayout(arms_layout)
        
        scroll_widget.setLayout(scroll_layout)
        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll, stretch=3)
        
        # Command log
        log_group = QGroupBox("Command Log")
        log_layout = QVBoxLayout()
        
        self.command_log = QTextEdit()
        self.command_log.setReadOnly(True)
        self.command_log.setMaximumHeight(150)
        self.command_log.setStyleSheet("background-color: #1a1a1a; color: #00ff00; font-family: 'Courier New';")
        log_layout.addWidget(self.command_log)
        
        clear_log_btn = QPushButton("Clear Log")
        clear_log_btn.clicked.connect(self.command_log.clear)
        log_layout.addWidget(clear_log_btn)
        
        log_group.setLayout(log_layout)
        main_layout.addWidget(log_group, stretch=1)
        
        self.setLayout(main_layout)
    
    def create_arm_controls(self, arm_name, joints):
        """Create control panel for one arm"""
        group = QGroupBox(arm_name)
        layout = QVBoxLayout()
        
        for joint in joints:
            joint_widget = self.create_joint_control(joint)
            layout.addWidget(joint_widget)
        
        group.setLayout(layout)
        return group
    
    def create_joint_control(self, joint_name):
        """Create individual joint control widget"""
        widget = QGroupBox(f"Joint {joint_name} (2 Servos - Opposite)")
        widget.setStyleSheet("QGroupBox { border: 2px solid #4a90e2; border-radius: 8px; padding: 10px; }")
        layout = QVBoxLayout()
        
        # Info label
        info_label = QLabel("Controls 2 servos in opposite directions")
        info_label.setStyleSheet("color: #7f8c8d; font-size: 10px; font-style: italic;")
        layout.addWidget(info_label)
        
        # Slider
        slider_layout = QHBoxLayout()
        slider_layout.addWidget(QLabel("-55°"))
        
        slider = QSlider(Qt.Horizontal)
        slider.setRange(-55, 55)
        slider.setValue(0)
        slider.setTickPosition(QSlider.TicksBelow)
        slider.setTickInterval(10)
        slider_layout.addWidget(slider)
        
        slider_layout.addWidget(QLabel("55°"))
        layout.addLayout(slider_layout)
        
        # Value display
        value_label = QLabel("0°")
        value_label.setAlignment(Qt.AlignCenter)
        value_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(value_label)
        
        # Preset buttons
        preset_layout = QHBoxLayout()
        
        center_btn = QPushButton("Center (0°)")
        center_btn.clicked.connect(lambda: self.set_joint_value(joint_name, 0))
        preset_layout.addWidget(center_btn)
        
        plus_45_btn = QPushButton("+45°")
        plus_45_btn.setStyleSheet("background-color: #f39c12;")
        plus_45_btn.clicked.connect(lambda: self.set_joint_value(joint_name, 45))
        preset_layout.addWidget(plus_45_btn)
        
        minus_45_btn = QPushButton("-45°")
        minus_45_btn.setStyleSheet("background-color: #f39c12;")
        minus_45_btn.clicked.connect(lambda: self.set_joint_value(joint_name, -45))
        preset_layout.addWidget(minus_45_btn)
        
        layout.addLayout(preset_layout)
        
        # Connect slider
        slider.valueChanged.connect(lambda v: self.on_slider_changed(joint_name, v, value_label))
        slider.sliderReleased.connect(lambda: self.on_slider_released(joint_name, slider, value_label))
        
        # Store references
        setattr(self, f'slider_{joint_name}', slider)
        setattr(self, f'label_{joint_name}', value_label)
        
        widget.setLayout(layout)
        return widget
    
    def on_slider_changed(self, joint_name, value, label):
        """Handle slider value change"""
        label.setText(f"{value}°")
        self.joint_positions[joint_name] = value
    
    def on_slider_released(self, joint_name, slider, label):
        """Handle slider release - send command and auto-reset"""
        value = slider.value()
        
        # Send command
        self.send_joint_command(joint_name, value)
        
        # Auto-reset to 0
        slider.setValue(0)
        label.setText("0°")
        self.joint_positions[joint_name] = 0
        
        # If mirror mode, also reset mirrored joint
        if self.mirror_arms:
            mirror_joint = self.get_mirror_joint(joint_name)
            if mirror_joint:
                mirror_slider = getattr(self, f'slider_{mirror_joint}', None)
                mirror_label = getattr(self, f'label_{mirror_joint}', None)
                if mirror_slider and mirror_label:
                    mirror_slider.setValue(0)
                    mirror_label.setText("0°")
                    self.joint_positions[mirror_joint] = 0
    
    def set_joint_value(self, joint_name, value):
        """Set joint to specific value"""
        slider = getattr(self, f'slider_{joint_name}', None)
        label = getattr(self, f'label_{joint_name}', None)
        
        if slider and label:
            slider.setValue(value)
            label.setText(f"{value}°")
            self.joint_positions[joint_name] = value
            self.send_joint_command(joint_name, value)
            
            # If mirror mode, set mirrored joint
            if self.mirror_arms:
                mirror_joint = self.get_mirror_joint(joint_name)
                if mirror_joint:
                    self.set_joint_value(mirror_joint, value)
    
    def send_joint_command(self, joint_name, angle):
        """Send joint command to robot"""
        try:
            command = f"{joint_name} {angle}"
            self.api_client.send_joint_command(joint_name, angle)
            self.log_command(f"Joint: {command}")
            self.joint_command_sent.emit(joint_name, angle)
            
            # Emit all joint positions for simulation sync
            self.joint_positions_changed.emit(self.joint_positions.copy())
        except Exception as e:
            self.log_command(f"Error: {joint_name} - {str(e)}")
    
    def send_arm_command(self, command):
        """Send arm control command"""
        try:
            self.api_client.send_arm_command(command)
            self.log_command(f"Arm: {command}")
        except Exception as e:
            self.log_command(f"Error: {command} - {str(e)}")
    
    def toggle_mirror_arms(self, state):
        """Toggle mirror arms mode"""
        self.mirror_arms = (state == Qt.Checked)
        status = "enabled" if self.mirror_arms else "disabled"
        self.log_command(f"Mirror Arms: {status}")
    
    def get_mirror_joint(self, joint_name):
        """Get the mirrored joint name"""
        mirror_map = {
            'J1A': 'J1B',
            'J2A': 'J2B',
            'J1B': 'J1A',
            'J2B': 'J2A'
        }
        return mirror_map.get(joint_name)
    
    def log_command(self, message):
        """Add command to log"""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.command_log.append(f"[{timestamp}] {message}")
