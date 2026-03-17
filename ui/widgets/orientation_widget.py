"""
Enhanced 3D Animated Orientation Widget for Robot Dashboard
Shows real-time robot orientation with 3D cube visualization
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, pyqtProperty
from PySide6.QtGui import QPainter, QColor, QPen, QFont, QBrush, QPolygon, QLinearGradient
import math
import time


class AnimatedOrientationWidget(QWidget):
    """Enhanced 3D animated orientation visualization widget"""
    
    def __init__(self):
        super().__init__()
        self.setMinimumSize(400, 350)
        
        # Current orientation values
        self.roll = 0.0
        self.pitch = 0.0
        self.yaw = 0.0
        
        # Target orientation for smooth animation
        self.target_roll = 0.0
        self.target_pitch = 0.0
        self.target_yaw = 0.0
        
        # Animation properties
        self.animation_progress = 1.0
        
        # Status indicators
        self.is_connected = False
        self.last_update = 0
        
        self.setup_ui()
        self.setup_animation()
    
    def setup_ui(self):
        """Setup the UI layout"""
        layout = QVBoxLayout(self)
        
        # Title
        title = QLabel("Robot Orientation")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #2196F3;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Main visualization area (this widget will handle painting)
        layout.addStretch()
        
        # Bottom info panel
        info_frame = QFrame()
        info_frame.setFrameStyle(QFrame.Box)
        info_frame.setStyleSheet("background-color: #f0f0f0; border: 1px solid #ccc;")
        info_layout = QHBoxLayout(info_frame)
        
        # Numeric displays
        self.roll_label = QLabel("Roll: 0.0°")
        self.pitch_label = QLabel("Pitch: 0.0°")
        self.yaw_label = QLabel("Yaw: 0.0°")
        
        # Status indicator
        self.status_label = QLabel("●")
        self.status_label.setStyleSheet("color: red; font-size: 20px;")
        
        font = QFont()
        font.setPointSize(11)
        font.setBold(True)
        
        for label in [self.roll_label, self.pitch_label, self.yaw_label]:
            label.setFont(font)
            info_layout.addWidget(label)
        
        info_layout.addStretch()
        info_layout.addWidget(QLabel("Status:"))
        info_layout.addWidget(self.status_label)
        
        layout.addWidget(info_frame)
    
    def setup_animation(self):
        """Setup smooth animation timer"""
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.animate_orientation)
        self.animation_timer.start(16)  # ~60 FPS
    
    def animate_orientation(self):
        """Smooth animation between orientation values"""
        # Interpolation factor (adjust for animation speed)
        lerp_factor = 0.1
        
        # Smooth interpolation
        self.roll += (self.target_roll - self.roll) * lerp_factor
        self.pitch += (self.target_pitch - self.pitch) * lerp_factor
        self.yaw += (self.target_yaw - self.yaw) * lerp_factor
        
        # Update display
        self.update()
    
    def set_connection_status(self, connected: bool):
        """Set connection status"""
        self.is_connected = connected
        if connected:
            self.status_label.setStyleSheet("color: green; font-size: 20px;")
            self.last_update = time.time()
        else:
            self.status_label.setStyleSheet("color: red; font-size: 20px;")
    
    def update_orientation(self, roll, pitch, yaw):
        """Update orientation values with smooth animation
        
        Args:
            roll: Roll angle in degrees
            pitch: Pitch angle in degrees  
            yaw: Yaw angle in degrees
        """
        # Set target values for smooth animation
        self.target_roll = roll
        self.target_pitch = pitch
        self.target_yaw = yaw
        
        # Update labels
        self.roll_label.setText(f"Roll: {roll:.1f}°")
        self.pitch_label.setText(f"Pitch: {pitch:.1f}°")
        self.yaw_label.setText(f"Yaw: {yaw:.1f}°")
        
        # Color coding for warnings
        if abs(roll) > 45 or abs(pitch) > 45:
            self.roll_label.setStyleSheet("color: red; font-weight: bold;")
            self.pitch_label.setStyleSheet("color: red; font-weight: bold;")
        elif abs(roll) > 30 or abs(pitch) > 30:
            self.roll_label.setStyleSheet("color: orange; font-weight: bold;")
            self.pitch_label.setStyleSheet("color: orange; font-weight: bold;")
        else:
            self.roll_label.setStyleSheet("color: green; font-weight: bold;")
            self.pitch_label.setStyleSheet("color: green; font-weight: bold;")
        
        # Update connection status
        self.set_connection_status(True)
    
    def update_from_imu_data(self, imu_data):
        """Update from IMU sensor data"""
        try:
            # Extract orientation from IMU data
            if 'orientation' in imu_data:
                orientation = imu_data['orientation']
                if isinstance(orientation, dict):
                    roll = orientation.get('roll', 0.0)
                    pitch = orientation.get('pitch', 0.0)
                    yaw = orientation.get('yaw', 0.0)
                elif isinstance(orientation, (list, tuple)) and len(orientation) >= 3:
                    roll, pitch, yaw = orientation[:3]
                else:
                    return
                
                self.update_orientation(roll, pitch, yaw)
                
        except Exception as e:
            print(f"Error updating from IMU data: {e}")
    
    def paintEvent(self, event):
        """Draw orientation visualization"""
        super().paintEvent(event)
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Get widget dimensions
        width = self.width()
        height = self.height()
        center_x = width // 2
        center_y = height // 2 + 50
        
        # Draw horizon line (pitch indicator)
        painter.setPen(QPen(QColor(100, 100, 255), 3))
        
        # Calculate horizon offset based on pitch
        pitch_offset = int(self.pitch * 2)
        horizon_y = center_y - pitch_offset
        
        # Draw horizon
        painter.drawLine(50, horizon_y, width - 50, horizon_y)
        
        # Draw roll indicator (aircraft symbol)
        painter.setPen(QPen(QColor(255, 100, 100), 3))
        
        # Rotate around center based on roll
        painter.translate(center_x, center_y)
        painter.rotate(self.roll)
        
        # Draw aircraft wings
        painter.drawLine(-60, 0, -20, 0)
        painter.drawLine(20, 0, 60, 0)
        painter.drawLine(0, 0, 0, -15)
        
        painter.resetTransform()
        
        # Draw compass for yaw
        compass_x = width - 80
        compass_y = 80
        compass_radius = 50
        
        painter.setPen(QPen(QColor(0, 0, 0), 2))
        painter.drawEllipse(compass_x - compass_radius, compass_y - compass_radius,
                          compass_radius * 2, compass_radius * 2)
        
        # Draw yaw needle
        painter.setPen(QPen(QColor(255, 0, 0), 3))
        painter.translate(compass_x, compass_y)
        painter.rotate(self.yaw)
        painter.drawLine(0, 0, 0, -compass_radius + 10)
        painter.resetTransform()
        
        # Draw N marker
        painter.setPen(QPen(QColor(0, 0, 0), 2))
        painter.setFont(QFont("Arial", 10, QFont.Bold))
        painter.drawText(compass_x - 5, compass_y - compass_radius - 5, "N")
