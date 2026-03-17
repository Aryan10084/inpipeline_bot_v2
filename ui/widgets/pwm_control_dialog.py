"""
PWM Control Dialog
Configure PWM values for robot movement
"""

from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QSpinBox, QPushButton, QGroupBox, QGridLayout,
                               QSlider, QCheckBox)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont


class PWMControlDialog(QDialog):
    """Dialog for configuring PWM values"""
    
    pwm_values_changed = Signal(dict)  # Emits PWM configuration
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("PWM Motor Control Settings")
        self.setModal(True)
        self.resize(400, 500)
        
        # PWM values for different movements
        self.pwm_config = {
            'forward': 150,
            'backward': 150,
            'left': 120,
            'right': 120,
            'slow_speed': 80,
            'normal_speed': 150,
            'fast_speed': 200,
            'max_pwm': 255
        }
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the dialog UI"""
        layout = QVBoxLayout(self)
        
        # Title
        title = QLabel("Motor PWM Configuration")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Movement PWM settings
        movement_group = QGroupBox("Movement PWM Values")
        movement_layout = QGridLayout(movement_group)
        
        self.pwm_spinboxes = {}
        
        # Forward/Backward PWM
        row = 0
        for direction in ['forward', 'backward']:
            label = QLabel(f"{direction.title()} PWM:")
            movement_layout.addWidget(label, row, 0)
            
            spinbox = QSpinBox()
            spinbox.setRange(0, 255)
            spinbox.setValue(self.pwm_config[direction])
            spinbox.setSuffix(" PWM")
            spinbox.valueChanged.connect(lambda v, d=direction: self.update_pwm_value(d, v))
            movement_layout.addWidget(spinbox, row, 1)
            
            # Slider for visual feedback
            slider = QSlider(Qt.Horizontal)
            slider.setRange(0, 255)
            slider.setValue(self.pwm_config[direction])
            slider.valueChanged.connect(spinbox.setValue)
            spinbox.valueChanged.connect(slider.setValue)
            movement_layout.addWidget(slider, row, 2)
            
            self.pwm_spinboxes[direction] = spinbox
            row += 1
        
        # Left/Right PWM
        for direction in ['left', 'right']:
            label = QLabel(f"{direction.title()} Turn PWM:")
            movement_layout.addWidget(label, row, 0)
            
            spinbox = QSpinBox()
            spinbox.setRange(0, 255)
            spinbox.setValue(self.pwm_config[direction])
            spinbox.setSuffix(" PWM")
            spinbox.valueChanged.connect(lambda v, d=direction: self.update_pwm_value(d, v))
            movement_layout.addWidget(spinbox, row, 1)
            
            # Slider for visual feedback
            slider = QSlider(Qt.Horizontal)
            slider.setRange(0, 255)
            slider.setValue(self.pwm_config[direction])
            slider.valueChanged.connect(spinbox.setValue)
            spinbox.valueChanged.connect(slider.setValue)
            movement_layout.addWidget(slider, row, 2)
            
            self.pwm_spinboxes[direction] = spinbox
            row += 1
        
        layout.addWidget(movement_group)
        
        # Speed presets
        speed_group = QGroupBox("Speed Presets")
        speed_layout = QGridLayout(speed_group)
        
        row = 0
        for speed in ['slow_speed', 'normal_speed', 'fast_speed']:
            display_name = speed.replace('_', ' ').title()
            label = QLabel(f"{display_name}:")
            speed_layout.addWidget(label, row, 0)
            
            spinbox = QSpinBox()
            spinbox.setRange(0, 255)
            spinbox.setValue(self.pwm_config[speed])
            spinbox.setSuffix(" PWM")
            spinbox.valueChanged.connect(lambda v, s=speed: self.update_pwm_value(s, v))
            speed_layout.addWidget(spinbox, row, 1)
            
            # Apply button
            apply_btn = QPushButton("Apply to All")
            apply_btn.clicked.connect(lambda checked, s=speed: self.apply_speed_preset(s))
            speed_layout.addWidget(apply_btn, row, 2)
            
            self.pwm_spinboxes[speed] = spinbox
            row += 1
        
        layout.addWidget(speed_group)
        
        # Safety settings
        safety_group = QGroupBox("Safety Settings")
        safety_layout = QVBoxLayout(safety_group)
        
        # Max PWM limit
        max_layout = QHBoxLayout()
        max_layout.addWidget(QLabel("Maximum PWM Limit:"))
        
        self.max_pwm_spinbox = QSpinBox()
        self.max_pwm_spinbox.setRange(50, 255)
        self.max_pwm_spinbox.setValue(self.pwm_config['max_pwm'])
        self.max_pwm_spinbox.setSuffix(" PWM")
        self.max_pwm_spinbox.valueChanged.connect(lambda v: self.update_pwm_value('max_pwm', v))
        max_layout.addWidget(self.max_pwm_spinbox)
        
        safety_layout.addLayout(max_layout)
        
        # Safety checkbox
        self.safety_enabled = QCheckBox("Enable PWM Safety Limits")
        self.safety_enabled.setChecked(True)
        safety_layout.addWidget(self.safety_enabled)
        
        layout.addWidget(safety_group)
        
        # Current values display
        current_group = QGroupBox("Current Configuration")
        current_layout = QVBoxLayout(current_group)
        
        self.config_display = QLabel()
        self.config_display.setStyleSheet("font-family: monospace; background-color: #f0f0f0; padding: 10px;")
        self.update_config_display()
        current_layout.addWidget(self.config_display)
        
        layout.addWidget(current_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        # Test buttons
        test_btn = QPushButton("Test Forward")
        test_btn.clicked.connect(lambda: self.test_movement('forward'))
        button_layout.addWidget(test_btn)
        
        # Reset button
        reset_btn = QPushButton("Reset to Defaults")
        reset_btn.clicked.connect(self.reset_to_defaults)
        button_layout.addWidget(reset_btn)
        
        button_layout.addStretch()
        
        # Apply and Close buttons
        apply_btn = QPushButton("Apply")
        apply_btn.clicked.connect(self.apply_settings)
        button_layout.addWidget(apply_btn)
        
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
    
    def update_pwm_value(self, key: str, value: int):
        """Update PWM value"""
        # Apply safety limits
        if self.safety_enabled.isChecked() and key != 'max_pwm':
            max_pwm = self.pwm_config.get('max_pwm', 255)
            value = min(value, max_pwm)
        
        self.pwm_config[key] = value
        self.update_config_display()
    
    def apply_speed_preset(self, speed_key: str):
        """Apply speed preset to all movement PWM values"""
        preset_value = self.pwm_config[speed_key]
        
        for direction in ['forward', 'backward', 'left', 'right']:
            self.pwm_config[direction] = preset_value
            if direction in self.pwm_spinboxes:
                self.pwm_spinboxes[direction].setValue(preset_value)
        
        self.update_config_display()
    
    def reset_to_defaults(self):
        """Reset all values to defaults"""
        defaults = {
            'forward': 150,
            'backward': 150,
            'left': 120,
            'right': 120,
            'slow_speed': 80,
            'normal_speed': 150,
            'fast_speed': 200,
            'max_pwm': 255
        }
        
        self.pwm_config.update(defaults)
        
        # Update all spinboxes
        for key, spinbox in self.pwm_spinboxes.items():
            spinbox.setValue(defaults[key])
        
        self.max_pwm_spinbox.setValue(defaults['max_pwm'])
        self.update_config_display()
    
    def update_config_display(self):
        """Update the configuration display"""
        config_text = "PWM Configuration:\n"
        config_text += f"Forward:  {self.pwm_config['forward']:3d} PWM\n"
        config_text += f"Backward: {self.pwm_config['backward']:3d} PWM\n"
        config_text += f"Left:     {self.pwm_config['left']:3d} PWM\n"
        config_text += f"Right:    {self.pwm_config['right']:3d} PWM\n"
        config_text += f"Max PWM:  {self.pwm_config['max_pwm']:3d} PWM\n"
        
        self.config_display.setText(config_text)
    
    def test_movement(self, direction: str):
        """Test movement with current PWM values"""
        pwm_value = self.pwm_config.get(direction, 150)
        
        # Emit test signal
        test_config = {'test_direction': direction, 'test_pwm': pwm_value}
        test_config.update(self.pwm_config)
        self.pwm_values_changed.emit(test_config)
    
    def apply_settings(self):
        """Apply current settings"""
        self.pwm_values_changed.emit(self.pwm_config.copy())
    
    def get_pwm_config(self) -> dict:
        """Get current PWM configuration"""
        return self.pwm_config.copy()