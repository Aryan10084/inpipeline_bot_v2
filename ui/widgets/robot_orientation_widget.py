"""
Custom Robot Orientation Widget
Shows 3D animated model of your Sony pipeline robot
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
from PySide6.QtCore import Qt, QTimer, QPointF
from PySide6.QtGui import QPainter, QColor, QPen, QFont, QBrush, QPolygon, QTransform
import math
import time


class RobotOrientationWidget(QWidget):
    """3D animated Sony robot orientation widget"""
    
    def __init__(self):
        super().__init__()
        self.setMinimumSize(400, 350)
        
        # Robot orientation
        self.roll = 0.0
        self.pitch = 0.0
        self.yaw = 0.0
        
        # Animation targets
        self.target_roll = 0.0
        self.target_pitch = 0.0
        self.target_yaw = 0.0
        
        # Joint positions for robot arms
        self.joint_positions = {
            "pitch1_1": 0.0, "pitch2_1": 0.0, "roll1": 0.0,
            "pitch1_2": 0.0, "pitch2_2": 0.0, "roll2": 0.0, "roll3": 0.0
        }
        
        self.setup_ui()
        self.setup_animation()
    
    def setup_ui(self):
        """Setup UI layout"""
        layout = QVBoxLayout(self)
        
        # Title
        title = QLabel("Sony Robot - Live Orientation")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #2196F3;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Main drawing area
        layout.addStretch()
        
        # Info panel
        info_frame = QFrame()
        info_frame.setFrameStyle(QFrame.Box)
        info_frame.setStyleSheet("background-color: #f5f5f5; border: 1px solid #ddd; border-radius: 5px;")
        info_layout = QHBoxLayout(info_frame)
        
        # Orientation labels
        self.roll_label = QLabel("Roll: 0.0°")
        self.pitch_label = QLabel("Pitch: 0.0°")
        self.yaw_label = QLabel("Yaw: 0.0°")
        
        # Joint status
        self.joint_status = QLabel("Arms: Ready")
        
        font = QFont()
        font.setPointSize(10)
        font.setBold(True)
        
        for label in [self.roll_label, self.pitch_label, self.yaw_label, self.joint_status]:
            label.setFont(font)
            info_layout.addWidget(label)
        
        info_layout.addStretch()
        
        layout.addWidget(info_frame)
    
    def setup_animation(self):
        """Setup smooth animation"""
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.animate_robot)
        self.animation_timer.start(16)  # 60 FPS
    
    def animate_robot(self):
        """Smooth robot animation"""
        lerp_factor = 0.08  # Smooth animation speed
        
        # Interpolate orientation
        self.roll += (self.target_roll - self.roll) * lerp_factor
        self.pitch += (self.target_pitch - self.pitch) * lerp_factor
        self.yaw += (self.target_yaw - self.yaw) * lerp_factor
        
        self.update()
    
    def update_orientation(self, roll, pitch, yaw):
        """Update robot orientation"""
        self.target_roll = roll
        self.target_pitch = pitch
        self.target_yaw = yaw
        
        # Update labels
        self.roll_label.setText(f"Roll: {roll:.1f}°")
        self.pitch_label.setText(f"Pitch: {pitch:.1f}°")
        self.yaw_label.setText(f"Yaw: {yaw:.1f}°")
        
        # Color coding for extreme angles
        if abs(roll) > 45 or abs(pitch) > 45:
            color = "color: red;"
        elif abs(roll) > 30 or abs(pitch) > 30:
            color = "color: orange;"
        else:
            color = "color: green;"
        
        self.roll_label.setStyleSheet(color)
        self.pitch_label.setStyleSheet(color)
    
    def update_joint_positions(self, joint_positions):
        """Update robot joint positions"""
        self.joint_positions.update(joint_positions)
        
        # Update joint status
        active_joints = len([j for j in joint_positions.values() if abs(j) > 0.1])
        self.joint_status.setText(f"Arms: {active_joints} active")
    
    def paintEvent(self, event):
        """Draw the Sony robot in 3D"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Clear background
        painter.fillRect(self.rect(), QColor(240, 240, 240))
        
        # Get drawing area
        width = self.width()
        height = self.height() - 80  # Leave space for info panel
        center_x = width // 2
        center_y = height // 2
        
        # Apply 3D transformation based on orientation
        transform = QTransform()
        transform.translate(center_x, center_y)
        
        # Apply rotations (simplified 3D projection)
        transform.rotate(self.yaw)  # Yaw rotation
        
        painter.setTransform(transform)
        
        # Draw robot components
        self.draw_robot_base(painter)
        self.draw_robot_arms(painter)
        self.draw_robot_wheels(painter)
        self.draw_orientation_indicators(painter)
    
    def draw_robot_base(self, painter):
        """Draw robot main body - cylindrical pipeline robot"""
        # Main cylindrical body (pipeline robot design)
        painter.setPen(QPen(QColor(60, 60, 60), 3))
        painter.setBrush(QBrush(QColor(140, 140, 140)))
        
        # Apply pitch effect for 3D perspective
        pitch_scale = math.cos(math.radians(self.pitch))
        roll_offset = int(self.roll * 0.5)
        
        # Main cylindrical chassis (elongated oval)
        cylinder_width = 120
        cylinder_height = int(30 * pitch_scale)
        
        painter.drawEllipse(-cylinder_width//2, -cylinder_height//2 + roll_offset, 
                          cylinder_width, cylinder_height)
        
        # Internal structure lines (to show it's a pipeline robot)
        painter.setPen(QPen(QColor(100, 100, 100), 1))
        for i in range(-40, 41, 20):
            painter.drawLine(i, -cylinder_height//2 + roll_offset, 
                           i, cylinder_height//2 + roll_offset)
        
        # Robot center marker
        painter.setPen(QPen(QColor(255, 0, 0), 3))
        painter.drawEllipse(-3, -3 + roll_offset, 6, 6)
        
        # Direction indicator (front of robot)
        painter.setPen(QPen(QColor(0, 255, 0), 4))
        front_x = cylinder_width//2 - 10
        painter.drawLine(0, roll_offset, front_x, roll_offset)
        painter.drawLine(front_x - 8, -4 + roll_offset, front_x, roll_offset)
        painter.drawLine(front_x - 8, 4 + roll_offset, front_x, roll_offset)
    
    def draw_robot_arms(self, painter):
        """Draw pipeline inspection arms based on URDF structure"""
        # Based on URDF joint origins:
        # pitch1_1: xyz="-0.10683 0 -0.025587" (left side, back)
        # pitch1_2: xyz="0.11317 0 -0.025587" (right side, front)
        
        roll_offset = int(self.roll * 0.5)
        
        # Left arm assembly (pitch1_1 -> pitch2_1 -> roll1)
        left_base_x = -50  # Back left of robot
        left_base_y = -10 + roll_offset
        self.draw_arm_assembly(painter, left_base_x, left_base_y, "left")
        
        # Right arm assembly (pitch1_2 -> pitch2_2 -> roll2)
        right_base_x = 50   # Front right of robot  
        right_base_y = -10 + roll_offset
        self.draw_arm_assembly(painter, right_base_x, right_base_y, "right")
        
        # Draw connection points to main body
        painter.setPen(QPen(QColor(80, 80, 80), 2))
        painter.drawLine(left_base_x, left_base_y, -20, roll_offset)   # Left connection
        painter.drawLine(right_base_x, right_base_y, 20, roll_offset)  # Right connection
    
    def draw_arm_assembly(self, painter, base_x, base_y, side):
        """Draw pipeline inspection arm assembly"""
        # Get joint angles for this side (based on URDF structure)
        if side == "left":
            pitch1 = self.joint_positions.get("pitch1_1", 0.0)  # midarm1
            pitch2 = self.joint_positions.get("pitch2_1", 0.0)  # sidearm1
            roll = self.joint_positions.get("roll1", 0.0)       # sidewheel1
        else:
            pitch1 = self.joint_positions.get("pitch1_2", 0.0)  # midarm2
            pitch2 = self.joint_positions.get("pitch2_2", 0.0)  # sidearm2
            roll = self.joint_positions.get("roll2", 0.0)       # sidewheel2
        
        # Convert radians to degrees
        pitch1_deg = math.degrees(pitch1)
        pitch2_deg = math.degrees(pitch2)
        roll_deg = math.degrees(roll)
        
        # Arm colors based on activity
        if abs(pitch1) > 0.1 or abs(pitch2) > 0.1:
            arm_color = QColor(255, 180, 100)  # Orange when active
            joint_color = QColor(255, 100, 100)  # Red joints when active
        else:
            arm_color = QColor(120, 160, 200)  # Blue when idle
            joint_color = QColor(80, 80, 80)   # Gray joints when idle
        
        painter.setPen(QPen(QColor(40, 40, 40), 3))
        painter.setBrush(QBrush(arm_color))
        
        # Mid arm segment (thicker, main support)
        mid_arm_length = 35
        mid_end_x = base_x + mid_arm_length * math.cos(math.radians(pitch1_deg))
        mid_end_y = base_y + mid_arm_length * math.sin(math.radians(pitch1_deg))
        
        # Draw thick mid arm
        painter.setPen(QPen(arm_color, 6))
        painter.drawLine(base_x, base_y, int(mid_end_x), int(mid_end_y))
        
        # Mid arm joint
        painter.setPen(QPen(joint_color, 2))
        painter.setBrush(QBrush(joint_color))
        painter.drawEllipse(base_x - 4, base_y - 4, 8, 8)
        
        # Side arm segment (extends from mid arm)
        side_arm_length = 25
        total_angle = pitch1_deg + pitch2_deg
        side_end_x = mid_end_x + side_arm_length * math.cos(math.radians(total_angle))
        side_end_y = mid_end_y + side_arm_length * math.sin(math.radians(total_angle))
        
        # Draw side arm
        painter.setPen(QPen(arm_color, 4))
        painter.drawLine(int(mid_end_x), int(mid_end_y), int(side_end_x), int(side_end_y))
        
        # Side arm joint
        painter.setPen(QPen(joint_color, 2))
        painter.setBrush(QBrush(joint_color))
        painter.drawEllipse(int(mid_end_x) - 3, int(mid_end_y) - 3, 6, 6)
        
        # Side wheel/roller at end (pipeline contact point)
        wheel_color = QColor(100, 255, 100) if abs(roll) > 0.1 else QColor(150, 150, 150)
        painter.setPen(QPen(QColor(40, 40, 40), 2))
        painter.setBrush(QBrush(wheel_color))
        
        # Draw wheel with rotation indicator
        wheel_radius = 6
        painter.drawEllipse(int(side_end_x) - wheel_radius, int(side_end_y) - wheel_radius, 
                          wheel_radius * 2, wheel_radius * 2)
        
        # Rotation indicator line
        if abs(roll) > 0.1:
            painter.setPen(QPen(QColor(255, 255, 255), 2))
            rot_x = side_end_x + (wheel_radius - 2) * math.cos(roll_deg * math.pi / 180)
            rot_y = side_end_y + (wheel_radius - 2) * math.sin(roll_deg * math.pi / 180)
            painter.drawLine(int(side_end_x), int(side_end_y), int(rot_x), int(rot_y))
    
    def draw_robot_wheels(self, painter):
        """Draw pipeline robot wheel system (midhwheels)"""
        # Center wheel system (midhwheels from URDF)
        roll3_angle = self.joint_positions.get("roll3", 0.0)
        
        # Wheel color based on rotation
        if abs(roll3_angle) > 0.1:
            wheel_color = QColor(100, 255, 100)  # Green when rotating
            rim_color = QColor(255, 255, 255)
        else:
            wheel_color = QColor(120, 120, 120)  # Gray when idle
            rim_color = QColor(80, 80, 80)
        
        painter.setPen(QPen(QColor(40, 40, 40), 2))
        painter.setBrush(QBrush(wheel_color))
        
        # Main drive wheels (center of robot)
        wheel_radius = 12
        wheel_y = 25
        
        # Draw multiple wheels for pipeline robot (like tank treads)
        wheel_positions = [-30, 0, 30]  # Three main contact points
        
        for x in wheel_positions:
            painter.drawEllipse(x - wheel_radius, wheel_y - wheel_radius, 
                              wheel_radius * 2, wheel_radius * 2)
            
            # Rotation indicators
            if abs(roll3_angle) > 0.1:
                painter.setPen(QPen(rim_color, 2))
                angle_deg = math.degrees(roll3_angle)
                
                # Draw rotation spokes
                for spoke in range(0, 360, 60):
                    spoke_angle = spoke + angle_deg
                    spoke_x = x + (wheel_radius - 3) * math.cos(math.radians(spoke_angle))
                    spoke_y = wheel_y + (wheel_radius - 3) * math.sin(math.radians(spoke_angle))
                    painter.drawLine(x, wheel_y, int(spoke_x), int(spoke_y))
        
        # Connection between wheels (like a tread system)
        painter.setPen(QPen(QColor(60, 60, 60), 3))
        painter.drawLine(-30, wheel_y + wheel_radius, 30, wheel_y + wheel_radius)
        painter.drawLine(-30, wheel_y - wheel_radius, 30, wheel_y - wheel_radius)
        
        # Pipeline contact indicators (small contact points)
        painter.setPen(QPen(QColor(255, 200, 100), 2))
        painter.setBrush(QBrush(QColor(255, 200, 100)))
        
        contact_points = [-40, -20, 0, 20, 40]
        for x in contact_points:
            painter.drawEllipse(x - 2, wheel_y + wheel_radius - 2, 4, 4)
    
    def draw_orientation_indicators(self, painter):
        """Draw orientation reference indicators"""
        # Reset transform for fixed indicators
        painter.resetTransform()
        
        # Horizon line (pitch reference)
        painter.setPen(QPen(QColor(0, 150, 255), 2))
        horizon_y = self.height() // 2 - int(self.pitch * 2)
        painter.drawLine(20, horizon_y, self.width() - 20, horizon_y)
        
        # Roll indicator
        painter.setPen(QPen(QColor(255, 100, 100), 2))
        center_x = self.width() // 2
        center_y = self.height() // 2 - 40
        
        # Roll arc
        painter.translate(center_x, center_y)
        painter.rotate(self.roll)
        painter.drawLine(-30, 0, 30, 0)
        painter.drawLine(-25, -5, -30, 0)
        painter.drawLine(-25, 5, -30, 0)
        painter.drawLine(25, -5, 30, 0)
        painter.drawLine(25, 5, 30, 0)
        
        painter.resetTransform()
        
        # Compass (yaw indicator)
        compass_x = self.width() - 60
        compass_y = 60
        compass_r = 25
        
        painter.setPen(QPen(QColor(0, 0, 0), 2))
        painter.drawEllipse(compass_x - compass_r, compass_y - compass_r, compass_r * 2, compass_r * 2)
        
        # Yaw needle
        painter.setPen(QPen(QColor(255, 0, 0), 3))
        painter.translate(compass_x, compass_y)
        painter.rotate(self.yaw)
        painter.drawLine(0, 0, 0, -compass_r + 5)
        painter.resetTransform()
        
        # North marker
        painter.setPen(QPen(QColor(0, 0, 0), 1))
        painter.setFont(QFont("Arial", 8, QFont.Bold))
        painter.drawText(compass_x - 4, compass_y - compass_r - 5, "N")


# Alias for backward compatibility
OrientationWidget = RobotOrientationWidget