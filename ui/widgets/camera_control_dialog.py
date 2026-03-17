"""
Camera Control Dialog - Simplified version
"""

from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QPushButton, QGroupBox, QGridLayout, QSlider, 
                               QSpinBox, QTabWidget, QWidget, QComboBox)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
import time


class CameraControlDialog(QDialog):
    """Advanced camera control dialog"""
    
    camera_command_sent = Signal(str, dict)
    pan_tilt_command_sent = Signal(float, float)
    capture_command_sent = Signal(str, dict)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Camera Control")
        self.setModal(True)
        self.resize(500, 600)
        
        self.camera_settings = {
            'pan_angle': 0.0,
            'tilt_angle': 0.0,
            'resolution': '1080p',
            'framerate': 30,
            'quality': 80
        }
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the dialog UI"""
        layout = QVBoxLayout(self)
        
        # Title
        title = QLabel("Camera Control System")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Pan/Tilt Control
        control_group = QGroupBox("Pan/Tilt Control")
        control_layout = QGridLayout(control_group)
        
        # Pan control
        control_layout.addWidget(QLabel("Pan:"), 0, 0)
        self.pan_slider = QSlider(Qt.Horizontal)
        self.pan_slider.setRange(-180, 180)
        self.pan_slider.setValue(0)
        self.pan_slider.valueChanged.connect(self.update_pan_angle)
        control_layout.addWidget(self.pan_slider, 0, 1)
        
        self.pan_spinbox = QSpinBox()
        self.pan_spinbox.setRange(-180, 180)
        self.pan_spinbox.setSuffix("°")
        self.pan_spinbox.valueChanged.connect(self.pan_slider.setValue)
        self.pan_slider.valueChanged.connect(self.pan_spinbox.setValue)
        control_layout.addWidget(self.pan_spinbox, 0, 2)
        
        # Tilt control
        control_layout.addWidget(QLabel("Tilt:"), 1, 0)
        self.tilt_slider = QSlider(Qt.Horizontal)
        self.tilt_slider.setRange(-90, 90)
        self.tilt_slider.setValue(0)
        self.tilt_slider.valueChanged.connect(self.update_tilt_angle)
        control_layout.addWidget(self.tilt_slider, 1, 1)
        
        self.tilt_spinbox = QSpinBox()
        self.tilt_spinbox.setRange(-90, 90)
        self.tilt_spinbox.setSuffix("°")
        self.tilt_spinbox.valueChanged.connect(self.tilt_slider.setValue)
        self.tilt_slider.valueChanged.connect(self.tilt_spinbox.setValue)
        control_layout.addWidget(self.tilt_spinbox, 1, 2)
        
        layout.addWidget(control_group)
        
        # Quick positions
        preset_group = QGroupBox("Quick Positions")
        preset_layout = QGridLayout(preset_group)
        
        positions = [("Center", 0, 0), ("Up", 0, 45), ("Down", 0, -45), 
                    ("Left", -90, 0), ("Right", 90, 0)]
        
        for i, (name, pan, tilt) in enumerate(positions):
            btn = QPushButton(name)
            btn.clicked.connect(lambda checked, p=pan, t=tilt: self.set_position(p, t))
            preset_layout.addWidget(btn, i // 3, i % 3)
        
        layout.addWidget(preset_group)
        
        # Capture controls
        capture_group = QGroupBox("Capture Controls")
        capture_layout = QVBoxLayout(capture_group)
        
        capture_btn = QPushButton("Capture Image")
        capture_btn.setStyleSheet("background-color: #2ecc71; color: white; font-weight: bold;")
        capture_btn.clicked.connect(self.capture_single_image)
        capture_layout.addWidget(capture_btn)
        
        layout.addWidget(capture_group)
        
        # Status
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("font-weight: bold; color: #2ecc71;")
        layout.addWidget(self.status_label)
        
        # Bottom buttons
        button_layout = QHBoxLayout()
        
        emergency_btn = QPushButton("EMERGENCY STOP")
        emergency_btn.setStyleSheet("background-color: #e74c3c; color: white; font-weight: bold;")
        emergency_btn.clicked.connect(self.emergency_stop)
        button_layout.addWidget(emergency_btn)
        
        button_layout.addStretch()
        
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
    
    def update_pan_angle(self, angle):
        """Update pan angle"""
        self.camera_settings['pan_angle'] = float(angle)
        self.pan_tilt_command_sent.emit(float(angle), self.camera_settings['tilt_angle'])
    
    def update_tilt_angle(self, angle):
        """Update tilt angle"""
        self.camera_settings['tilt_angle'] = float(angle)
        self.pan_tilt_command_sent.emit(self.camera_settings['pan_angle'], float(angle))
    
    def set_position(self, pan, tilt):
        """Set camera to specific position"""
        self.pan_slider.setValue(pan)
        self.tilt_slider.setValue(tilt)
    
    def capture_single_image(self):
        """Capture single image"""
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"capture_{timestamp}.jpg"
        
        capture_settings = {
            'filename': filename,
            'quality': self.camera_settings['quality'],
            'timestamp': True
        }
        
        self.capture_command_sent.emit('single', capture_settings)
        self.status_label.setText("Image Captured")
    
    def emergency_stop(self):
        """Emergency stop all camera operations"""
        self.camera_command_sent.emit('emergency_stop', {})
        self.status_label.setText("EMERGENCY STOP")
        self.status_label.setStyleSheet("font-weight: bold; color: #e74c3c;")
    
    def get_camera_settings(self):
        """Get current camera settings"""
        return self.camera_settings.copy()