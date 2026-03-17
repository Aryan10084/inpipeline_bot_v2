"""
Test Robot Visualization Widget
Shows your Sony robot with animated orientation and joint movements
"""

import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton, QHBoxLayout, QSlider, QLabel
from PySide6.QtCore import QTimer, Qt
import math
import time

from ui.widgets.robot_orientation_widget import RobotOrientationWidget

class RobotVisualizationTest(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sony Robot Visualization Test")
        self.setGeometry(100, 100, 800, 600)
        
        # Create main widget
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)
        
        # Robot visualization
        self.robot_widget = RobotOrientationWidget()
        layout.addWidget(self.robot_widget)
        
        # Control panel
        controls = self.create_controls()
        layout.addWidget(controls)
        
        # Animation timer
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.animate_robot)
        
        # Animation state
        self.animation_time = 0.0
        self.auto_animate = False
    
    def create_controls(self):
        """Create control panel"""
        controls_widget = QWidget()
        layout = QVBoxLayout(controls_widget)
        
        # Orientation controls
        orientation_layout = QHBoxLayout()
        
        # Roll slider
        roll_layout = QVBoxLayout()
        roll_layout.addWidget(QLabel("Roll"))
        self.roll_slider = QSlider(Qt.Horizontal)
        self.roll_slider.setRange(-90, 90)
        self.roll_slider.setValue(0)
        self.roll_slider.valueChanged.connect(self.update_orientation)
        roll_layout.addWidget(self.roll_slider)
        orientation_layout.addLayout(roll_layout)
        
        # Pitch slider
        pitch_layout = QVBoxLayout()
        pitch_layout.addWidget(QLabel("Pitch"))
        self.pitch_slider = QSlider(Qt.Horizontal)
        self.pitch_slider.setRange(-90, 90)
        self.pitch_slider.setValue(0)
        self.pitch_slider.valueChanged.connect(self.update_orientation)
        pitch_layout.addWidget(self.pitch_slider)
        orientation_layout.addLayout(pitch_layout)
        
        # Yaw slider
        yaw_layout = QVBoxLayout()
        yaw_layout.addWidget(QLabel("Yaw"))
        self.yaw_slider = QSlider(Qt.Horizontal)
        self.yaw_slider.setRange(-180, 180)
        self.yaw_slider.setValue(0)
        self.yaw_slider.valueChanged.connect(self.update_orientation)
        yaw_layout.addWidget(self.yaw_slider)
        orientation_layout.addLayout(yaw_layout)
        
        layout.addLayout(orientation_layout)
        
        # Joint controls
        joint_layout = QHBoxLayout()
        
        # Arm joint sliders
        for joint_name in ["pitch1_1", "pitch2_1", "roll1", "pitch1_2"]:
            joint_col = QVBoxLayout()
            joint_col.addWidget(QLabel(joint_name))
            
            slider = QSlider(Qt.Horizontal)
            slider.setRange(-90, 90)
            slider.setValue(0)
            slider.valueChanged.connect(self.update_joints)
            setattr(self, f"{joint_name}_slider", slider)
            
            joint_col.addWidget(slider)
            joint_layout.addLayout(joint_col)
        
        layout.addLayout(joint_layout)
        
        # Animation buttons
        button_layout = QHBoxLayout()
        
        auto_btn = QPushButton("Auto Animation")
        auto_btn.clicked.connect(self.toggle_auto_animation)
        button_layout.addWidget(auto_btn)
        
        demo_btn = QPushButton("Demo Sequence")
        demo_btn.clicked.connect(self.run_demo_sequence)
        button_layout.addWidget(demo_btn)
        
        reset_btn = QPushButton("Reset")
        reset_btn.clicked.connect(self.reset_robot)
        button_layout.addWidget(reset_btn)
        
        layout.addLayout(button_layout)
        
        return controls_widget
    
    def update_orientation(self):
        """Update robot orientation from sliders"""
        roll = self.roll_slider.value()
        pitch = self.pitch_slider.value()
        yaw = self.yaw_slider.value()
        
        self.robot_widget.update_orientation(roll, pitch, yaw)
    
    def update_joints(self):
        """Update robot joints from sliders"""
        joint_positions = {}
        
        for joint_name in ["pitch1_1", "pitch2_1", "roll1", "pitch1_2"]:
            slider = getattr(self, f"{joint_name}_slider")
            # Convert degrees to radians
            joint_positions[joint_name] = math.radians(slider.value())
        
        self.robot_widget.update_joint_positions(joint_positions)
    
    def toggle_auto_animation(self):
        """Toggle automatic animation"""
        self.auto_animate = not self.auto_animate
        
        if self.auto_animate:
            self.animation_timer.start(50)  # 20 FPS
        else:
            self.animation_timer.stop()
    
    def animate_robot(self):
        """Automatic robot animation"""
        self.animation_time += 0.05
        
        # Animated orientation
        roll = 20 * math.sin(self.animation_time * 0.5)
        pitch = 15 * math.cos(self.animation_time * 0.3)
        yaw = 30 * math.sin(self.animation_time * 0.2)
        
        # Animated joints
        joint_positions = {
            "pitch1_1": 0.5 * math.sin(self.animation_time),
            "pitch2_1": 0.3 * math.cos(self.animation_time * 1.2),
            "roll1": 0.8 * math.sin(self.animation_time * 0.8),
            "pitch1_2": 0.4 * math.cos(self.animation_time * 0.6),
            "pitch2_2": 0.6 * math.sin(self.animation_time * 1.5),
            "roll2": 0.7 * math.cos(self.animation_time * 0.9),
            "roll3": 0.5 * math.sin(self.animation_time * 1.1)
        }
        
        # Update visualization
        self.robot_widget.update_orientation(roll, pitch, yaw)
        self.robot_widget.update_joint_positions(joint_positions)
        
        # Update sliders to match
        self.roll_slider.setValue(int(roll))
        self.pitch_slider.setValue(int(pitch))
        self.yaw_slider.setValue(int(yaw))
    
    def run_demo_sequence(self):
        """Run demonstration sequence"""
        print("Running demo sequence...")
        
        # Demo positions
        demo_steps = [
            {"orientation": (0, 0, 0), "joints": {"pitch1_1": 0, "pitch2_1": 0}},
            {"orientation": (15, 10, 45), "joints": {"pitch1_1": 45, "pitch2_1": -30}},
            {"orientation": (-15, -10, -45), "joints": {"pitch1_1": -45, "pitch2_1": 30}},
            {"orientation": (0, 20, 90), "joints": {"roll1": 60, "roll2": -60}},
            {"orientation": (0, 0, 0), "joints": {"pitch1_1": 0, "pitch2_1": 0, "roll1": 0, "roll2": 0}}
        ]
        
        # This would need a proper sequence timer for smooth transitions
        # For now, just show the final position
        final_step = demo_steps[-1]
        roll, pitch, yaw = final_step["orientation"]
        
        self.robot_widget.update_orientation(roll, pitch, yaw)
        
        joint_positions = {k: math.radians(v) for k, v in final_step["joints"].items()}
        self.robot_widget.update_joint_positions(joint_positions)
    
    def reset_robot(self):
        """Reset robot to neutral position"""
        # Reset sliders
        self.roll_slider.setValue(0)
        self.pitch_slider.setValue(0)
        self.yaw_slider.setValue(0)
        
        for joint_name in ["pitch1_1", "pitch2_1", "roll1", "pitch1_2"]:
            slider = getattr(self, f"{joint_name}_slider")
            slider.setValue(0)
        
        # Reset robot
        self.robot_widget.update_orientation(0, 0, 0)
        self.robot_widget.update_joint_positions({})
        
        # Stop animation
        self.auto_animate = False
        self.animation_timer.stop()

def main():
    app = QApplication(sys.argv)
    
    window = RobotVisualizationTest()
    window.show()
    
    print("🚀 Sony Robot Visualization Test")
    print("Controls:")
    print("- Use sliders to control orientation and joints")
    print("- Click 'Auto Animation' for automatic movement")
    print("- Click 'Demo Sequence' for preset movements")
    print("- Click 'Reset' to return to neutral position")
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()