"""
Arm Control Dialog
Configure arm positions for INIT and CLOSE operations
"""

from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QSpinBox, QPushButton, QGroupBox, QGridLayout,
                               QSlider, QCheckBox, QTabWidget, QWidget)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont


class ArmControlDialog(QDialog):
    """Dialog for configuring arm positions and joint states"""
    
    arm_command_sent = Signal(str, dict)  # Emits command type and positions
    joint_command_sent = Signal(str, float)  # Emits joint name and angle
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Arm & Joint Control")
        self.setModal(True)
        self.resize(500, 600)
        
        # Arm positions for different commands
        self.arm_positions = {
            'init_arms': {
                'J1A': 0,    # Joint 1 Arm A
                'J2A': 0,    # Joint 2 Arm A  
                'J1B': 0,    # Joint 1 Arm B
                'J2B': 0     # Joint 2 Arm B
            },
            'close_arms': {
                'J1A': -45,
                'J2A': 45,
                'J1B': -45,
                'J2B': 45
            }
        }
        
        # Current joint positions (for real-time control)
        self.current_positions = {
            'J1A': 0, 'J2A': 0, 'J1B': 0, 'J2B': 0
        }
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the dialog UI with tabs"""
        layout = QVBoxLayout(self)
        
        # Title
        title = QLabel("Arm & Joint Control System")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Arm Presets (single tab interface)
        preset_widget = self.create_preset_tab()
        layout.addWidget(preset_widget)
        
        # Bottom buttons
        button_layout = QHBoxLayout()
        
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
    
    def create_preset_tab(self):
        """Create the arm preset configuration widget"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # INIT Arms Configuration
        init_group = QGroupBox("INIT Arms Position")
        init_layout = QGridLayout(init_group)
        
        init_layout.addWidget(QLabel("Configure initial arm positions:"), 0, 0, 1, 3)
        
        self.init_spinboxes = {}
        row = 1
        for joint in ['J1A', 'J2A', 'J1B', 'J2B']:
            # Joint label
            label = QLabel(f"{joint}:")
            init_layout.addWidget(label, row, 0)
            
            # Spinbox
            spinbox = QSpinBox()
            spinbox.setRange(-55, 55)
            spinbox.setValue(self.arm_positions['init_arms'][joint])
            spinbox.setSuffix("°")
            spinbox.valueChanged.connect(lambda v, j=joint: self.update_init_position(j, v))
            init_layout.addWidget(spinbox, row, 1)
            
            # Slider
            slider = QSlider(Qt.Horizontal)
            slider.setRange(-55, 55)
            slider.setValue(self.arm_positions['init_arms'][joint])
            slider.valueChanged.connect(spinbox.setValue)
            spinbox.valueChanged.connect(slider.setValue)
            init_layout.addWidget(slider, row, 2)
            
            self.init_spinboxes[joint] = spinbox
            row += 1
        
        # INIT Arms buttons
        init_btn_layout = QHBoxLayout()
        
        test_init_btn = QPushButton("Test INIT Position")
        test_init_btn.setStyleSheet("background-color: #3498db; color: white;")
        test_init_btn.clicked.connect(self.test_init_arms)
        init_btn_layout.addWidget(test_init_btn)
        
        send_init_btn = QPushButton("Send INIT Command")
        send_init_btn.setStyleSheet("background-color: #2ecc71; color: white; font-weight: bold;")
        send_init_btn.clicked.connect(self.send_init_arms)
        init_btn_layout.addWidget(send_init_btn)
        
        init_layout.addLayout(init_btn_layout, row, 0, 1, 3)
        
        layout.addWidget(init_group)
        
        # CLOSE Arms Configuration
        close_group = QGroupBox("CLOSE Arms Position")
        close_layout = QGridLayout(close_group)
        
        close_layout.addWidget(QLabel("Configure close arm positions:"), 0, 0, 1, 3)
        
        self.close_spinboxes = {}
        row = 1
        for joint in ['J1A', 'J2A', 'J1B', 'J2B']:
            # Joint label
            label = QLabel(f"{joint}:")
            close_layout.addWidget(label, row, 0)
            
            # Spinbox
            spinbox = QSpinBox()
            spinbox.setRange(-55, 55)
            spinbox.setValue(self.arm_positions['close_arms'][joint])
            spinbox.setSuffix("°")
            spinbox.valueChanged.connect(lambda v, j=joint: self.update_close_position(j, v))
            close_layout.addWidget(spinbox, row, 1)
            
            # Slider
            slider = QSlider(Qt.Horizontal)
            slider.setRange(-55, 55)
            slider.setValue(self.arm_positions['close_arms'][joint])
            slider.valueChanged.connect(spinbox.setValue)
            spinbox.valueChanged.connect(slider.setValue)
            close_layout.addWidget(slider, row, 2)
            
            self.close_spinboxes[joint] = spinbox
            row += 1
        
        # CLOSE Arms buttons
        close_btn_layout = QHBoxLayout()
        
        test_close_btn = QPushButton("Test CLOSE Position")
        test_close_btn.setStyleSheet("background-color: #e67e22; color: white;")
        test_close_btn.clicked.connect(self.test_close_arms)
        close_btn_layout.addWidget(test_close_btn)
        
        send_close_btn = QPushButton("Send CLOSE Command")
        send_close_btn.setStyleSheet("background-color: #e74c3c; color: white; font-weight: bold;")
        send_close_btn.clicked.connect(self.send_close_arms)
        close_btn_layout.addWidget(send_close_btn)
        
        close_layout.addLayout(close_btn_layout, row, 0, 1, 3)
        
        layout.addWidget(close_group)
        
        # Preset buttons
        preset_group = QGroupBox("Quick Presets")
        preset_layout = QHBoxLayout(preset_group)
        
        reset_btn = QPushButton("Reset All to 0°")
        reset_btn.clicked.connect(self.reset_all_positions)
        preset_layout.addWidget(reset_btn)
        
        mirror_btn = QPushButton("Mirror A to B")
        mirror_btn.clicked.connect(self.mirror_arms)
        preset_layout.addWidget(mirror_btn)
        
        layout.addWidget(preset_group)
        
        return widget
    

    
    def update_init_position(self, joint: str, angle: int):
        """Update INIT position for a joint"""
        self.arm_positions['init_arms'][joint] = angle
    
    def update_close_position(self, joint: str, angle: int):
        """Update CLOSE position for a joint"""
        self.arm_positions['close_arms'][joint] = angle
    
    def test_init_arms(self):
        """Test INIT arm positions"""
        self.arm_command_sent.emit('test_init', self.arm_positions['init_arms'].copy())
    
    def send_init_arms(self):
        """Send INIT arms command"""
        self.arm_command_sent.emit('init_arms', self.arm_positions['init_arms'].copy())
    
    def test_close_arms(self):
        """Test CLOSE arm positions"""
        self.arm_command_sent.emit('test_close', self.arm_positions['close_arms'].copy())
    
    def send_close_arms(self):
        """Send CLOSE arms command"""
        self.arm_command_sent.emit('close_arms', self.arm_positions['close_arms'].copy())
    
    def reset_all_positions(self):
        """Reset all positions to 0°"""
        for joint in ['J1A', 'J2A', 'J1B', 'J2B']:
            self.init_spinboxes[joint].setValue(0)
            self.close_spinboxes[joint].setValue(0)
    
    def mirror_arms(self):
        """Mirror Arm A positions to Arm B"""
        # Mirror INIT positions
        self.init_spinboxes['J1B'].setValue(self.init_spinboxes['J1A'].value())
        self.init_spinboxes['J2B'].setValue(self.init_spinboxes['J2A'].value())
        
        # Mirror CLOSE positions
        self.close_spinboxes['J1B'].setValue(self.close_spinboxes['J1A'].value())
        self.close_spinboxes['J2B'].setValue(self.close_spinboxes['J2A'].value())
    

    
    def get_arm_positions(self):
        """Get current arm position configurations"""
        return self.arm_positions.copy()
    
    def get_current_joint_positions(self):
        """Get current real-time joint positions"""
        return self.current_positions.copy()