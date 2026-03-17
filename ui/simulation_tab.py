"""
Simulation tab for Isaac Sim integration
Shows live 3D simulation of the robot
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                              QLabel, QGroupBox, QTextEdit, QSplitter)
from PySide6.QtCore import Qt, QTimer, Signal
from ui.widgets.simulation_widget import SimulationWidget
import json


class SimulationTab(QWidget):
    """Isaac Sim simulation tab"""
    
    joint_command_sent = Signal(dict)  # Joint positions to send to robot
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.setup_connections()
    
    def setup_ui(self):
        """Setup the simulation tab UI"""
        layout = QVBoxLayout(self)
        
        # Create splitter for main content
        splitter = QSplitter(Qt.Vertical)
        
        # Top section - 3D simulation
        self.simulation_widget = SimulationWidget()
        splitter.addWidget(self.simulation_widget)
        
        # Bottom section - simulation data and controls
        bottom_widget = self.create_bottom_section()
        splitter.addWidget(bottom_widget)
        
        # Set splitter proportions (3:1 ratio)
        splitter.setSizes([600, 200])
        
        layout.addWidget(splitter)
    
    def create_bottom_section(self):
        """Create bottom section with data and controls"""
        widget = QWidget()
        layout = QHBoxLayout(widget)
        
        # Left - Simulation data log
        data_group = QGroupBox("Simulation Data Stream")
        data_layout = QVBoxLayout(data_group)
        
        self.data_log = QTextEdit()
        self.data_log.setMaximumHeight(150)
        self.data_log.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #00ff00;
                font-family: 'Courier New', monospace;
                font-size: 10px;
            }
        """)
        data_layout.addWidget(self.data_log)
        
        # Clear log button
        clear_btn = QPushButton("Clear Log")
        clear_btn.clicked.connect(self.data_log.clear)
        data_layout.addWidget(clear_btn)
        
        layout.addWidget(data_group, 2)
        
        # Right - Quick controls
        controls_group = QGroupBox("Quick Actions")
        controls_layout = QVBoxLayout(controls_group)
        
        # Preset positions
        preset_btn1 = QPushButton("Home Position")
        preset_btn1.clicked.connect(self.set_home_position)
        controls_layout.addWidget(preset_btn1)
        
        preset_btn2 = QPushButton("Inspection Position")
        preset_btn2.clicked.connect(self.set_inspection_position)
        controls_layout.addWidget(preset_btn2)
        
        preset_btn3 = QPushButton("Retracted Position")
        preset_btn3.clicked.connect(self.set_retracted_position)
        controls_layout.addWidget(preset_btn3)
        
        # Send to robot button
        send_btn = QPushButton("Send Pose to Real Robot")
        send_btn.setStyleSheet("background-color: #4CAF50; font-weight: bold;")
        send_btn.clicked.connect(self.send_pose_to_robot)
        controls_layout.addWidget(send_btn)
        
        controls_layout.addStretch()
        
        layout.addWidget(controls_group, 1)
        
        return widget
    
    def setup_connections(self):
        """Setup signal connections"""
        # Connect simulation widget signals
        self.simulation_widget.joint_changed.connect(self.on_joint_changed)
        
        # Setup data logging timer
        self.log_timer = QTimer()
        self.log_timer.timeout.connect(self.update_data_log)
        self.log_timer.start(1000)  # Update every second
    
    def on_joint_changed(self, joint_name: str, position: float):
        """Handle joint position change from simulation"""
        self.log_message(f"Joint {joint_name}: {position:.3f} rad ({position*57.3:.1f}°)")
    
    def update_data_log(self):
        """Update simulation data log"""
        if hasattr(self.simulation_widget, 'isaac_bridge') and self.simulation_widget.isaac_bridge:
            try:
                state = self.simulation_widget.isaac_bridge.get_simulation_state()
                if state:
                    # Log key state information
                    pos = state.get("position", (0, 0, 0))
                    ori = state.get("orientation", (0, 0, 0))
                    
                    log_entry = f"[{state.get('timestamp', 0):.1f}] "
                    log_entry += f"Pos: ({pos[0]:.2f}, {pos[1]:.2f}, {pos[2]:.2f}) "
                    log_entry += f"Ori: ({ori[0]:.1f}°, {ori[1]:.1f}°, {ori[2]:.1f}°)"
                    
                    self.log_message(log_entry)
            except Exception as e:
                self.log_message(f"Error reading simulation state: {e}")
    
    def log_message(self, message: str):
        """Add message to data log"""
        self.data_log.append(message)
        
        # Keep log size manageable
        if self.data_log.document().blockCount() > 100:
            cursor = self.data_log.textCursor()
            cursor.movePosition(cursor.Start)
            cursor.select(cursor.BlockUnderCursor)
            cursor.removeSelectedText()
    
    def set_home_position(self):
        """Set robot to home position"""
        home_joints = {
            "pitch1_1": 0.0,
            "pitch2_1": 0.0,
            "roll1": 0.0,
            "pitch1_2": 0.0,
            "pitch2_2": 0.0,
            "roll2": 0.0,
            "roll3": 0.0
        }
        
        self.simulation_widget.set_joint_positions(home_joints)
        self.log_message("Set to HOME position")
    
    def set_inspection_position(self):
        """Set robot to inspection position"""
        inspection_joints = {
            "pitch1_1": 0.785,   # 45 degrees
            "pitch2_1": -0.524,  # -30 degrees
            "roll1": 0.0,
            "pitch1_2": -0.785,  # -45 degrees
            "pitch2_2": 0.524,   # 30 degrees
            "roll2": 0.0,
            "roll3": 0.0
        }
        
        self.simulation_widget.set_joint_positions(inspection_joints)
        self.log_message("Set to INSPECTION position")
    
    def set_retracted_position(self):
        """Set robot to retracted position"""
        retracted_joints = {
            "pitch1_1": -1.047,  # -60 degrees
            "pitch2_1": 1.047,   # 60 degrees
            "roll1": 0.0,
            "pitch1_2": 1.047,   # 60 degrees
            "pitch2_2": -1.047,  # -60 degrees
            "roll2": 0.0,
            "roll3": 0.0
        }
        
        self.simulation_widget.set_joint_positions(retracted_joints)
        self.log_message("Set to RETRACTED position")
    
    def send_pose_to_robot(self):
        """Send current simulation pose to real robot"""
        if hasattr(self.simulation_widget, 'isaac_bridge') and self.simulation_widget.isaac_bridge:
            try:
                state = self.simulation_widget.isaac_bridge.get_simulation_state()
                joint_positions = state.get("joint_positions", {})
                
                if joint_positions:
                    # Emit signal to send to robot
                    self.joint_command_sent.emit(joint_positions)
                    self.log_message(f"Sent pose to real robot: {len(joint_positions)} joints")
                else:
                    self.log_message("No joint positions available to send")
                    
            except Exception as e:
                self.log_message(f"Error sending pose to robot: {e}")
        else:
            self.log_message("Simulation not connected - cannot send pose")
    
    def update_from_robot_state(self, joint_positions: dict):
        """Update simulation from real robot state"""
        try:
            self.simulation_widget.set_joint_positions(joint_positions)
            self.log_message(f"Updated from real robot: {len(joint_positions)} joints")
        except Exception as e:
            self.log_message(f"Error updating from robot: {e}")
    
    def connect_simulation(self):
        """Connect to Isaac Sim"""
        self.simulation_widget.connect_isaac_sim()
    
    def disconnect_simulation(self):
        """Disconnect from Isaac Sim"""
        self.simulation_widget.disconnect_isaac_sim()
    
    def reset_simulation(self):
        """Reset simulation"""
        self.simulation_widget.reset_simulation()
        self.log_message("Simulation reset to initial state")