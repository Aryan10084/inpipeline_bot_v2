"""
System Diagnostics tab for monitoring system health and status
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QGroupBox, QGridLayout, QProgressBar, QTextEdit)
from PySide6.QtCore import Qt, QTimer
from datetime import datetime, timedelta


class DiagnosticsTab(QWidget):
    """System diagnostics and health monitoring"""
    
    def __init__(self, ws_client):
        super().__init__()
        self.ws_client = ws_client
        self.start_time = datetime.now()
        self.error_count = 0
        self.data_rate = 0.0
        
        self.setup_ui()
        
        # Update timer
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_diagnostics)
        self.update_timer.start(1000)  # Update every second
    
    def setup_ui(self):
        """Setup diagnostics UI"""
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("System Diagnostics")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title)
        
        # System Status Grid
        status_group = QGroupBox("System Status")
        status_layout = QGridLayout()
        
        # Connection Status
        status_layout.addWidget(QLabel("Connection:"), 0, 0)
        self.connection_status = QLabel("Disconnected")
        self.connection_status.setStyleSheet("color: red; font-weight: bold;")
        status_layout.addWidget(self.connection_status, 0, 1)
        
        # Uptime
        status_layout.addWidget(QLabel("Uptime:"), 1, 0)
        self.uptime_label = QLabel("00:00:00")
        status_layout.addWidget(self.uptime_label, 1, 1)
        
        # Data Rate
        status_layout.addWidget(QLabel("Data Rate:"), 2, 0)
        self.data_rate_label = QLabel("0.0 Hz")
        status_layout.addWidget(self.data_rate_label, 2, 1)
        
        # Error Count
        status_layout.addWidget(QLabel("Error Count:"), 3, 0)
        self.error_count_label = QLabel("0")
        status_layout.addWidget(self.error_count_label, 3, 1)
        
        # Last Update
        status_layout.addWidget(QLabel("Last Update:"), 4, 0)
        self.last_update_label = QLabel("Never")
        status_layout.addWidget(self.last_update_label, 4, 1)
        
        status_group.setLayout(status_layout)
        layout.addWidget(status_group)
        
        # Hardware Status
        hardware_group = QGroupBox("Hardware Status")
        hardware_layout = QGridLayout()
        
        # Raspberry Pi
        hardware_layout.addWidget(QLabel("Raspberry Pi:"), 0, 0)
        self.pi_status = QLabel("Unknown")
        hardware_layout.addWidget(self.pi_status, 0, 1)
        self.pi_indicator = QLabel("●")
        self.pi_indicator.setStyleSheet("color: gray; font-size: 20px;")
        hardware_layout.addWidget(self.pi_indicator, 0, 2)
        
        # Teensy/Microcontroller
        hardware_layout.addWidget(QLabel("Teensy 4.1:"), 1, 0)
        self.teensy_status = QLabel("Unknown")
        hardware_layout.addWidget(self.teensy_status, 1, 1)
        self.teensy_indicator = QLabel("●")
        self.teensy_indicator.setStyleSheet("color: gray; font-size: 20px;")
        hardware_layout.addWidget(self.teensy_indicator, 1, 2)
        
        # Camera
        hardware_layout.addWidget(QLabel("Camera:"), 2, 0)
        self.camera_status = QLabel("Unknown")
        hardware_layout.addWidget(self.camera_status, 2, 1)
        self.camera_indicator = QLabel("●")
        self.camera_indicator.setStyleSheet("color: gray; font-size: 20px;")
        hardware_layout.addWidget(self.camera_indicator, 2, 2)
        
        # IMU
        hardware_layout.addWidget(QLabel("IMU:"), 3, 0)
        self.imu_status = QLabel("Unknown")
        hardware_layout.addWidget(self.imu_status, 3, 1)
        self.imu_indicator = QLabel("●")
        self.imu_indicator.setStyleSheet("color: gray; font-size: 20px;")
        hardware_layout.addWidget(self.imu_indicator, 3, 2)
        
        hardware_group.setLayout(hardware_layout)
        layout.addWidget(hardware_group)
        
        # Voltage Monitoring
        voltage_group = QGroupBox("Voltage Monitoring")
        voltage_layout = QGridLayout()
        
        # Main Battery
        voltage_layout.addWidget(QLabel("Main Battery:"), 0, 0)
        self.main_battery_label = QLabel("0.0 V")
        voltage_layout.addWidget(self.main_battery_label, 0, 1)
        self.main_battery_bar = QProgressBar()
        self.main_battery_bar.setRange(0, 100)
        voltage_layout.addWidget(self.main_battery_bar, 0, 2)
        
        # System Voltage
        voltage_layout.addWidget(QLabel("System (5V):"), 1, 0)
        self.system_voltage_label = QLabel("0.0 V")
        voltage_layout.addWidget(self.system_voltage_label, 1, 1)
        self.system_voltage_bar = QProgressBar()
        self.system_voltage_bar.setRange(0, 100)
        voltage_layout.addWidget(self.system_voltage_bar, 1, 2)
        
        # Arm A Voltage
        voltage_layout.addWidget(QLabel("Arm A:"), 2, 0)
        self.arm_a_voltage_label = QLabel("0.0 V")
        voltage_layout.addWidget(self.arm_a_voltage_label, 2, 1)
        
        # Arm B Voltage
        voltage_layout.addWidget(QLabel("Arm B:"), 3, 0)
        self.arm_b_voltage_label = QLabel("0.0 V")
        voltage_layout.addWidget(self.arm_b_voltage_label, 3, 1)
        
        voltage_group.setLayout(voltage_layout)
        layout.addWidget(voltage_group)
        
        # Current Monitoring
        current_group = QGroupBox("Current Monitoring")
        current_layout = QGridLayout()
        
        current_layout.addWidget(QLabel("J1A Current:"), 0, 0)
        self.j1a_current_label = QLabel("0.0 A")
        current_layout.addWidget(self.j1a_current_label, 0, 1)
        
        current_layout.addWidget(QLabel("J2A Current:"), 0, 2)
        self.j2a_current_label = QLabel("0.0 A")
        current_layout.addWidget(self.j2a_current_label, 0, 3)
        
        current_layout.addWidget(QLabel("J1B Current:"), 1, 0)
        self.j1b_current_label = QLabel("0.0 A")
        current_layout.addWidget(self.j1b_current_label, 1, 1)
        
        current_layout.addWidget(QLabel("J2B Current:"), 1, 2)
        self.j2b_current_label = QLabel("0.0 A")
        current_layout.addWidget(self.j2b_current_label, 1, 3)
        
        current_layout.addWidget(QLabel("Total Current:"), 2, 0)
        self.total_current_label = QLabel("0.0 A")
        self.total_current_label.setStyleSheet("font-weight: bold;")
        current_layout.addWidget(self.total_current_label, 2, 1)
        
        current_group.setLayout(current_layout)
        layout.addWidget(current_group)
        
        # System Log
        log_group = QGroupBox("System Log")
        log_layout = QVBoxLayout()
        
        self.system_log = QTextEdit()
        self.system_log.setReadOnly(True)
        self.system_log.setMaximumHeight(150)
        self.system_log.setStyleSheet("background-color: #1a1a1a; color: #00ff00; font-family: 'Courier New';")
        log_layout.addWidget(self.system_log)
        
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)
        
        layout.addStretch()
        self.setLayout(layout)
        
        # Log startup
        self.log_message("System diagnostics initialized")
    
    def update_diagnostics(self):
        """Update diagnostic displays"""
        # Update uptime
        uptime = datetime.now() - self.start_time
        hours, remainder = divmod(int(uptime.total_seconds()), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.uptime_label.setText(f"{hours:02d}:{minutes:02d}:{seconds:02d}")
        
        # Update connection status
        if hasattr(self.ws_client, 'is_connected') and self.ws_client.is_connected:
            self.connection_status.setText("Connected")
            self.connection_status.setStyleSheet("color: green; font-weight: bold;")
        else:
            self.connection_status.setText("Disconnected")
            self.connection_status.setStyleSheet("color: red; font-weight: bold;")
    
    def update_telemetry_data(self, data):
        """Update diagnostics with telemetry data"""
        # Update last update time
        self.last_update_label.setText(datetime.now().strftime("%H:%M:%S"))
        
        # Update voltage readings
        if 'voltage_readings' in data:
            voltages = data['voltage_readings']
            
            main_battery = voltages.get('main_battery_voltage', 0)
            self.main_battery_label.setText(f"{main_battery:.2f} V")
            battery_percent = int((main_battery / 25.2) * 100)  # Assuming 6S LiPo (25.2V max)
            self.main_battery_bar.setValue(battery_percent)
            
            system_voltage = voltages.get('system_voltage', 0)
            self.system_voltage_label.setText(f"{system_voltage:.2f} V")
            system_percent = int((system_voltage / 5.0) * 100)
            self.system_voltage_bar.setValue(system_percent)
            
            self.arm_a_voltage_label.setText(f"{voltages.get('arm_a_voltage', 0):.2f} V")
            self.arm_b_voltage_label.setText(f"{voltages.get('arm_b_voltage', 0):.2f} V")
        
        # Update current readings
        if 'current_readings' in data:
            currents = data['current_readings']
            self.j1a_current_label.setText(f"{currents.get('j1a_current', 0):.2f} A")
            self.j2a_current_label.setText(f"{currents.get('j2a_current', 0):.2f} A")
            self.j1b_current_label.setText(f"{currents.get('j1b_current', 0):.2f} A")
            self.j2b_current_label.setText(f"{currents.get('j2b_current', 0):.2f} A")
            self.total_current_label.setText(f"{currents.get('total_current', 0):.2f} A")
        
        # Update system status
        if 'system_status' in data:
            status = data['system_status']
            self.data_rate = status.get('data_rate', 0)
            self.data_rate_label.setText(f"{self.data_rate:.1f} Hz")
            self.error_count = status.get('error_count', 0)
            self.error_count_label.setText(str(self.error_count))
            
            # Update hardware indicators
            if status.get('connection_status') == 'connected':
                self.update_hardware_status('pi', 'Online', 'green')
                self.update_hardware_status('teensy', 'Online', 'green')
                self.update_hardware_status('camera', 'Online', 'green')
                self.update_hardware_status('imu', 'Online', 'green')
            else:
                self.update_hardware_status('pi', 'Offline', 'red')
                self.update_hardware_status('teensy', 'Offline', 'red')
                self.update_hardware_status('camera', 'Offline', 'red')
                self.update_hardware_status('imu', 'Offline', 'red')
    
    def update_hardware_status(self, device, status, color):
        """Update hardware status indicator"""
        status_label = getattr(self, f'{device}_status', None)
        indicator = getattr(self, f'{device}_indicator', None)
        
        if status_label:
            status_label.setText(status)
        if indicator:
            indicator.setStyleSheet(f"color: {color}; font-size: 20px;")
    
    def log_message(self, message):
        """Add message to system log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.system_log.append(f"[{timestamp}] {message}")
    
    def log_error(self, error_message):
        """Log an error and increment error count"""
        self.error_count += 1
        self.error_count_label.setText(str(self.error_count))
        self.log_message(f"ERROR: {error_message}")
