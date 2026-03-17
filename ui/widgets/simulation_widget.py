"""
Isaac Sim visualization widget for the GUI
Shows live 3D simulation of the robot
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                              QLabel, QSlider, QGroupBox, QGridLayout, QFrame)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QPainter, QPen, QBrush, QColor, QFont
import numpy as np
import math
from typing import Dict, Optional


class SimulationWidget(QWidget):
    """3D simulation visualization widget"""
    
    joint_changed = Signal(str, float)  # joint_name, position
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.robot_state = {}
        self.joint_limits = {}
        self.isaac_bridge = None
        
        self.setup_ui()
        self.setup_timer()
    
    def setup_ui(self):
        """Setup the simulation UI"""
        layout = QVBoxLayout(self)
        
        # Title
        title = QLabel("Isaac Sim - Live Robot Simulation")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #2196F3;")
        layout.addWidget(title)
        
        # Main content area
        content_layout = QHBoxLayout()
        
        # Left side - 3D visualization
        self.setup_3d_view(content_layout)
        
        # Right side - joint controls
        self.setup_joint_controls(content_layout)
        
        layout.addLayout(content_layout)
        
        # Bottom - simulation controls
        self.setup_simulation_controls(layout)
    
    def setup_3d_view(self, parent_layout):
        """Setup 3D visualization area"""
        view_group = QGroupBox("3D Visualization")
        view_layout = QVBoxLayout(view_group)
        
        # 3D render area (placeholder)
        self.render_area = SimulationRenderArea()
        self.render_area.setMinimumSize(400, 300)
        view_layout.addWidget(self.render_area)
        
        # Status info
        status_layout = QHBoxLayout()
        
        self.position_label = QLabel("Position: (0.0, 0.0, 0.0)")
        self.orientation_label = QLabel("Orientation: (0.0, 0.0, 0.0)")
        
        status_layout.addWidget(self.position_label)
        status_layout.addWidget(self.orientation_label)
        
        view_layout.addLayout(status_layout)
        
        parent_layout.addWidget(view_group, 2)  # 2/3 of width
    
    def setup_joint_controls(self, parent_layout):
        """Setup joint control sliders"""
        controls_group = QGroupBox("Joint Controls")
        controls_layout = QVBoxLayout(controls_group)
        
        # Joint sliders
        self.joint_sliders = {}
        self.joint_labels = {}
        
        joint_names = [
            ("pitch1_1", "Pitch 1-1"),
            ("pitch2_1", "Pitch 2-1"), 
            ("roll1", "Roll 1"),
            ("pitch1_2", "Pitch 1-2"),
            ("pitch2_2", "Pitch 2-2"),
            ("roll2", "Roll 2"),
            ("roll3", "Roll 3")
        ]
        
        for joint_id, joint_name in joint_names:
            joint_layout = QHBoxLayout()
            
            # Label
            label = QLabel(f"{joint_name}:")
            label.setMinimumWidth(80)
            joint_layout.addWidget(label)
            
            # Slider
            slider = QSlider(Qt.Horizontal)
            slider.setRange(-180, 180)  # Degrees
            slider.setValue(0)
            slider.valueChanged.connect(lambda v, jid=joint_id: self.on_joint_changed(jid, v))
            joint_layout.addWidget(slider)
            
            # Value label
            value_label = QLabel("0°")
            value_label.setMinimumWidth(40)
            joint_layout.addWidget(value_label)
            
            controls_layout.addLayout(joint_layout)
            
            self.joint_sliders[joint_id] = slider
            self.joint_labels[joint_id] = value_label
        
        parent_layout.addWidget(controls_group, 1)  # 1/3 of width
    
    def setup_simulation_controls(self, parent_layout):
        """Setup simulation control buttons"""
        controls_frame = QFrame()
        controls_layout = QHBoxLayout(controls_frame)
        
        # Connect button
        self.connect_btn = QPushButton("Connect to Isaac Sim")
        self.connect_btn.clicked.connect(self.connect_isaac_sim)
        controls_layout.addWidget(self.connect_btn)
        
        # Reset button
        reset_btn = QPushButton("Reset Simulation")
        reset_btn.clicked.connect(self.reset_simulation)
        controls_layout.addWidget(reset_btn)
        
        # Status indicator
        self.status_label = QLabel("Disconnected")
        self.status_label.setStyleSheet("color: red; font-weight: bold;")
        controls_layout.addWidget(self.status_label)
        
        controls_layout.addStretch()
        
        parent_layout.addWidget(controls_frame)
    
    def setup_timer(self):
        """Setup update timer"""
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_display)
        self.update_timer.start(50)  # 20 FPS
    
    def connect_isaac_sim(self):
        """Connect to Isaac Sim via ROS2 or direct"""
        try:
            # Try ROS2 connection first
            success = self.connect_via_ros2()
            
            if success:
                self.status_label.setText("Connected (ROS2)")
                self.status_label.setStyleSheet("color: green; font-weight: bold;")
                self.connect_btn.setText("Disconnect")
                self.connect_btn.clicked.disconnect()
                self.connect_btn.clicked.connect(self.disconnect_isaac_sim)
                
                # Get joint limits
                self.joint_limits = self.get_default_joint_limits()
                self.update_joint_sliders()
                
            else:
                # Fallback to direct Isaac Sim connection
                from simulation.isaac_bridge import get_isaac_bridge
                
                self.isaac_bridge = get_isaac_bridge()
                
                # Connect with URDF path (use fixed version)
                urdf_path = "sony urdf/sony urdf/urdf/sony_robot_fixed.urdf"
                success = self.isaac_bridge.connect(urdf_path)
                
                if success:
                    self.status_label.setText("Connected (Mock)")
                    self.status_label.setStyleSheet("color: orange; font-weight: bold;")
                    self.connect_btn.setText("Disconnect")
                    self.connect_btn.clicked.disconnect()
                    self.connect_btn.clicked.connect(self.disconnect_isaac_sim)
                    
                    # Add GUI callback
                    self.isaac_bridge.add_gui_callback(self.on_simulation_update)
                    
                    # Get joint limits
                    self.joint_limits = self.isaac_bridge.get_joint_limits()
                    self.update_joint_sliders()
                    
                else:
                    self.status_label.setText("Connection Failed")
                    self.status_label.setStyleSheet("color: red; font-weight: bold;")
                
        except Exception as e:
            print(f"Error connecting to Isaac Sim: {e}")
            self.status_label.setText("Error")
            self.status_label.setStyleSheet("color: red; font-weight: bold;")
    
    def connect_via_ros2(self):
        """Connect to Isaac Sim via ROS2"""
        try:
            from gui_ros2_bridge import get_ros2_bridge
            
            # Get ROS2 bridge
            self.ros2_bridge = get_ros2_bridge()
            
            if self.ros2_bridge is None:
                return False
            
            # Register GUI update callback
            self.ros2_bridge.add_gui_callback(self.on_ros2_joint_update)
            
            print("Connected to Isaac Sim via ROS2")
            return True
            
        except Exception as e:
            print(f"ROS2 connection failed: {e}")
            return False
    
    def get_default_joint_limits(self):
        """Get default joint limits"""
        return {
            "pitch1_1": (-1.57, 1.57),
            "pitch2_1": (-1.57, 1.57),
            "roll1": (-3.14, 3.14),
            "pitch1_2": (-1.57, 1.57),
            "pitch2_2": (-1.57, 1.57),
            "roll2": (-3.14, 3.14),
            "roll3": (-3.14, 3.14)
        }
    
    def on_ros2_joint_update(self, joint_positions):
        """Handle joint updates from ROS2"""
        import time
        
        # Update GUI sliders to match Isaac Sim
        for joint_id, position in joint_positions.items():
            if joint_id in self.joint_sliders:
                degrees = int(math.degrees(position))
                self.joint_sliders[joint_id].blockSignals(True)
                self.joint_sliders[joint_id].setValue(degrees)
                self.joint_sliders[joint_id].blockSignals(False)
                self.joint_labels[joint_id].setText(f"{degrees}°")
        
        # Update render area
        state = {
            "joint_positions": joint_positions,
            "position": (0, 0, 0),
            "orientation": (0, 0, 0),
            "timestamp": time.time()
        }
        self.render_area.update_robot_state(state)
    
    def disconnect_isaac_sim(self):
        """Disconnect from Isaac Sim"""
        if self.isaac_bridge:
            self.isaac_bridge.disconnect()
            self.isaac_bridge = None
        
        self.status_label.setText("Disconnected")
        self.status_label.setStyleSheet("color: red; font-weight: bold;")
        self.connect_btn.setText("Connect to Isaac Sim")
        self.connect_btn.clicked.disconnect()
        self.connect_btn.clicked.connect(self.connect_isaac_sim)
    
    def reset_simulation(self):
        """Reset simulation to initial state"""
        if self.isaac_bridge:
            self.isaac_bridge.reset_simulation()
        
        # Reset sliders
        for slider in self.joint_sliders.values():
            slider.setValue(0)
    
    def update_joint_sliders(self):
        """Update joint slider ranges based on limits"""
        for joint_id, (min_val, max_val) in self.joint_limits.items():
            if joint_id in self.joint_sliders:
                slider = self.joint_sliders[joint_id]
                slider.setRange(int(math.degrees(min_val)), int(math.degrees(max_val)))
    
    def on_joint_changed(self, joint_id: str, value: int):
        """Handle joint slider change"""
        # Convert degrees to radians
        radians = math.radians(value)
        
        # Update label
        if joint_id in self.joint_labels:
            self.joint_labels[joint_id].setText(f"{value}°")
        
        # Send to Isaac Sim via direct connection
        self.send_to_isaac_sim(joint_id, radians)
        
        # Send to Isaac Sim via ROS2 first, then fallback to direct
        if hasattr(self, 'ros2_bridge') and self.ros2_bridge:
            try:
                self.ros2_bridge.send_single_joint_command(joint_id, radians)
            except Exception as e:
                print(f"ROS2 command failed: {e}")
        elif self.isaac_bridge:
            self.isaac_bridge.update_joint_states({joint_id: radians})
        
        # Emit signal for other components
        self.joint_changed.emit(joint_id, radians)
    
    def send_to_isaac_sim(self, joint_name: str, position_radians: float):
        """Send joint command directly to Isaac Sim"""
        try:
            import socket
            import json
            
            # Create socket connection
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1.0)  # 1 second timeout
            sock.connect(('localhost', 8765))
            
            # Send command
            command = {
                'type': 'joint_position',
                'joint': joint_name,
                'position': position_radians
            }
            
            sock.send(json.dumps(command).encode())
            sock.close()
            
            return True
            
        except Exception as e:
            # Silently fail - Isaac Sim might not be listening
            return False
    
    def on_simulation_update(self, state: Dict):
        """Handle simulation state update"""
        self.robot_state = state
        
        # Update render area
        self.render_area.update_robot_state(state)
        
        # Update position/orientation labels
        if "position" in state:
            pos = state["position"]
            self.position_label.setText(f"Position: ({pos[0]:.2f}, {pos[1]:.2f}, {pos[2]:.2f})")
        
        if "orientation" in state:
            ori = state["orientation"]
            self.orientation_label.setText(f"Orientation: ({ori[0]:.1f}°, {ori[1]:.1f}°, {ori[2]:.1f}°)")
    
    def update_display(self):
        """Update display elements"""
        self.render_area.update()
    
    def set_joint_positions(self, joint_positions: Dict[str, float]):
        """Set joint positions from external source"""
        for joint_id, position in joint_positions.items():
            if joint_id in self.joint_sliders:
                degrees = int(math.degrees(position))
                self.joint_sliders[joint_id].blockSignals(True)
                self.joint_sliders[joint_id].setValue(degrees)
                self.joint_sliders[joint_id].blockSignals(False)
                self.joint_labels[joint_id].setText(f"{degrees}°")
        
        # Send to Isaac Sim
        if self.isaac_bridge:
            self.isaac_bridge.update_joint_states(joint_positions)


class SimulationRenderArea(QWidget):
    """3D render area for robot visualization"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.robot_state = {}
        self.setStyleSheet("background-color: #1e1e1e; border: 1px solid #555;")
    
    def update_robot_state(self, state: Dict):
        """Update robot state for rendering"""
        self.robot_state = state
        self.update()
    
    def paintEvent(self, event):
        """Paint the 3D visualization"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Background
        painter.fillRect(self.rect(), QColor(30, 30, 30))
        
        # Draw coordinate system
        self.draw_coordinate_system(painter)
        
        # Draw robot (simplified 2D representation)
        self.draw_robot(painter)
        
        # Draw info text
        self.draw_info_text(painter)
    
    def draw_coordinate_system(self, painter):
        """Draw coordinate system axes"""
        center_x = self.width() // 2
        center_y = self.height() // 2
        
        # X axis (red)
        painter.setPen(QPen(QColor(255, 0, 0), 2))
        painter.drawLine(center_x, center_y, center_x + 50, center_y)
        painter.drawText(center_x + 55, center_y + 5, "X")
        
        # Y axis (green)
        painter.setPen(QPen(QColor(0, 255, 0), 2))
        painter.drawLine(center_x, center_y, center_x, center_y - 50)
        painter.drawText(center_x + 5, center_y - 55, "Y")
        
        # Z axis (blue) - represented as a circle
        painter.setPen(QPen(QColor(0, 0, 255), 2))
        painter.drawEllipse(center_x - 5, center_y - 5, 10, 10)
        painter.drawText(center_x + 15, center_y - 15, "Z")
    
    def draw_robot(self, painter):
        """Draw simplified robot representation"""
        if not self.robot_state:
            return
        
        center_x = self.width() // 2
        center_y = self.height() // 2
        
        # Get robot position and orientation
        position = self.robot_state.get("position", (0, 0, 0))
        orientation = self.robot_state.get("orientation", (0, 0, 0))
        joint_positions = self.robot_state.get("joint_positions", {})
        
        # Scale and offset position
        scale = 100  # pixels per meter
        robot_x = center_x + position[0] * scale
        robot_y = center_y - position[1] * scale  # Flip Y for screen coordinates
        
        # Draw base
        painter.setPen(QPen(QColor(100, 100, 255), 3))
        painter.setBrush(QBrush(QColor(100, 100, 255, 100)))
        base_size = 30
        painter.drawEllipse(int(robot_x - base_size/2), int(robot_y - base_size/2), 
                          base_size, base_size)
        
        # Draw arms based on joint positions
        self.draw_robot_arms(painter, robot_x, robot_y, joint_positions)
        
        # Draw orientation indicator
        yaw = math.radians(orientation[2])
        end_x = robot_x + 40 * math.cos(yaw)
        end_y = robot_y - 40 * math.sin(yaw)
        
        painter.setPen(QPen(QColor(255, 255, 0), 2))
        painter.drawLine(int(robot_x), int(robot_y), int(end_x), int(end_y))
    
    def draw_robot_arms(self, painter, base_x, base_y, joint_positions):
        """Draw robot arms based on joint positions"""
        if not joint_positions:
            return
        
        # Arm 1
        pitch1_1 = joint_positions.get("pitch1_1", 0)
        pitch2_1 = joint_positions.get("pitch2_1", 0)
        
        # First segment
        arm1_len = 40
        arm1_end_x = base_x + arm1_len * math.cos(pitch1_1)
        arm1_end_y = base_y - arm1_len * math.sin(pitch1_1)
        
        painter.setPen(QPen(QColor(255, 100, 100), 3))
        painter.drawLine(int(base_x), int(base_y), int(arm1_end_x), int(arm1_end_y))
        
        # Second segment
        arm2_len = 30
        total_angle = pitch1_1 + pitch2_1
        arm2_end_x = arm1_end_x + arm2_len * math.cos(total_angle)
        arm2_end_y = arm1_end_y - arm2_len * math.sin(total_angle)
        
        painter.setPen(QPen(QColor(255, 150, 150), 3))
        painter.drawLine(int(arm1_end_x), int(arm1_end_y), int(arm2_end_x), int(arm2_end_y))
        
        # Draw joints
        painter.setPen(QPen(QColor(255, 255, 255), 2))
        painter.setBrush(QBrush(QColor(255, 255, 255)))
        painter.drawEllipse(int(arm1_end_x - 3), int(arm1_end_y - 3), 6, 6)
        painter.drawEllipse(int(arm2_end_x - 3), int(arm2_end_y - 3), 6, 6)
    
    def draw_info_text(self, painter):
        """Draw information text"""
        painter.setPen(QPen(QColor(255, 255, 255)))
        painter.setFont(QFont("Arial", 10))
        
        if self.robot_state:
            timestamp = self.robot_state.get("timestamp", 0)
            painter.drawText(10, 20, f"Last Update: {timestamp:.2f}")
            
            joint_count = len(self.robot_state.get("joint_positions", {}))
            painter.drawText(10, 40, f"Active Joints: {joint_count}")
        else:
            painter.drawText(10, 20, "No simulation data")
            painter.drawText(10, 40, "Connect to Isaac Sim to see live robot")