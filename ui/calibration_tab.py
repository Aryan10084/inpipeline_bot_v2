"""
Calibration tab for sensor and motor calibration
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                               QLabel, QProgressBar, QTextEdit, QGroupBox,
                               QLineEdit, QFormLayout)
from PySide6.QtCore import Qt, QTimer


class CalibrationTab(QWidget):
    """Calibration interface tab"""
    
    def __init__(self, api_client):
        super().__init__()
        self.api_client = api_client
        self.calibration_timer = QTimer()
        self.calibration_timer.timeout.connect(self.check_calibration_status)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup calibration UI"""
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Sensor and Motor Calibration")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title)
        
        # Pipeline diameter input
        diameter_group = QGroupBox("Pipeline Configuration")
        diameter_layout = QFormLayout()
        self.diameter_input = QLineEdit("300")
        self.diameter_input.setPlaceholderText("Enter diameter in mm")
        diameter_layout.addRow("Pipeline Diameter (mm):", self.diameter_input)
        
        set_diameter_btn = QPushButton("Set Diameter")
        set_diameter_btn.clicked.connect(self.set_pipeline_diameter)
        diameter_layout.addRow("", set_diameter_btn)
        
        diameter_group.setLayout(diameter_layout)
        layout.addWidget(diameter_group)
        
        # Calibration buttons
        button_group = QGroupBox("Calibration Actions")
        button_layout = QVBoxLayout()
        
        self.imu_btn = QPushButton("Calibrate IMU")
        self.imu_btn.clicked.connect(self.calibrate_imu)
        button_layout.addWidget(self.imu_btn)
        
        self.motor_btn = QPushButton("Calibrate Motors")
        self.motor_btn.clicked.connect(self.calibrate_motors)
        button_layout.addWidget(self.motor_btn)
        
        self.sensor_btn = QPushButton("Zero Sensors")
        self.sensor_btn.clicked.connect(self.zero_sensors)
        button_layout.addWidget(self.sensor_btn)
        
        self.calibrate_all_btn = QPushButton("Calibrate All")
        self.calibrate_all_btn.setStyleSheet("font-weight: bold; padding: 10px;")
        self.calibrate_all_btn.clicked.connect(self.calibrate_all)
        button_layout.addWidget(self.calibrate_all_btn)
        
        button_group.setLayout(button_layout)
        layout.addWidget(button_group)
        
        # Progress bar
        progress_group = QGroupBox("Calibration Progress")
        progress_layout = QVBoxLayout()
        
        self.progress_label = QLabel("Ready")
        progress_layout.addWidget(self.progress_label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        progress_layout.addWidget(self.progress_bar)
        
        progress_group.setLayout(progress_layout)
        layout.addWidget(progress_group)
        
        # Status/Results panel
        status_group = QGroupBox("Calibration Results")
        status_layout = QVBoxLayout()
        
        self.status_text = QTextEdit()
        self.status_text.setReadOnly(True)
        self.status_text.setMaximumHeight(200)
        self.status_text.setPlaceholderText("Calibration results will appear here...")
        status_layout.addWidget(self.status_text)
        
        status_group.setLayout(status_layout)
        layout.addWidget(status_group)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def set_pipeline_diameter(self):
        """Set pipeline diameter"""
        try:
            diameter = float(self.diameter_input.text())
            response = self.api_client.set_pipeline_diameter(diameter)
            self.log_status(f"Pipeline diameter set to {diameter} mm")
        except ValueError:
            self.log_status("Error: Invalid diameter value")
        except Exception as e:
            self.log_status(f"Error setting diameter: {str(e)}")
    
    def calibrate_imu(self):
        """Start IMU calibration"""
        self.start_calibration("IMU", self.api_client.calibrate_imu)
    
    def calibrate_motors(self):
        """Start motor calibration"""
        self.start_calibration("Motors", self.api_client.calibrate_motors)
    
    def zero_sensors(self):
        """Zero all sensors"""
        self.start_calibration("Sensors", self.api_client.calibrate_sensors)
    
    def calibrate_all(self):
        """Run all calibrations sequentially"""
        self.log_status("Starting full calibration sequence...")
        self.calibrate_imu()
    
    def start_calibration(self, name, calibration_func):
        """Generic calibration starter"""
        self.disable_buttons()
        self.progress_label.setText(f"Calibrating {name}...")
        self.progress_bar.setValue(0)
        self.log_status(f"Starting {name} calibration...")
        
        try:
            response = calibration_func()
            self.calibration_timer.start(500)  # Check status every 500ms
        except Exception as e:
            self.log_status(f"Error: {str(e)}")
            self.enable_buttons()
    
    def check_calibration_status(self):
        """Check calibration progress"""
        try:
            status = self.api_client.get_calibration_status()
            
            if status.get("status") == "running":
                progress = status.get("progress", 0)
                self.progress_bar.setValue(progress)
                self.progress_label.setText(f"Calibrating... {progress}%")
            
            elif status.get("status") == "complete":
                self.progress_bar.setValue(100)
                self.progress_label.setText("Calibration Complete")
                self.log_status("Calibration completed successfully!")
                
                # Log results
                if "imu_offset" in status:
                    self.log_status(f"IMU Offsets: {status['imu_offset']}")
                if "motor_offsets" in status:
                    self.log_status(f"Motor Offsets: {status['motor_offsets']}")
                
                self.calibration_timer.stop()
                self.enable_buttons()
            
            elif status.get("status") == "error":
                self.progress_label.setText("Calibration Failed")
                self.log_status(f"Error: {status.get('message', 'Unknown error')}")
                self.calibration_timer.stop()
                self.enable_buttons()
        
        except Exception as e:
            self.log_status(f"Status check error: {str(e)}")
    
    def log_status(self, message):
        """Add message to status log"""
        self.status_text.append(message)
    
    def disable_buttons(self):
        """Disable calibration buttons during operation"""
        self.imu_btn.setEnabled(False)
        self.motor_btn.setEnabled(False)
        self.sensor_btn.setEnabled(False)
        self.calibrate_all_btn.setEnabled(False)
    
    def enable_buttons(self):
        """Enable calibration buttons"""
        self.imu_btn.setEnabled(True)
        self.motor_btn.setEnabled(True)
        self.sensor_btn.setEnabled(True)
        self.calibrate_all_btn.setEnabled(True)
