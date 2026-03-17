"""
Telemetry tab with real-time sensor data graphs
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QGroupBox, QGridLayout)
from PySide6.QtCore import Qt
import pyqtgraph as pg
from collections import deque
import time


class TelemetryTab(QWidget):
    """Real-time telemetry display"""
    
    def __init__(self, ws_client):
        super().__init__()
        self.ws_client = ws_client
        
        # Data buffers (keep last 50 points for better performance)
        self.max_points = 50
        self.time_data = deque(maxlen=self.max_points)
        self.imu_roll = deque(maxlen=self.max_points)
        self.imu_pitch = deque(maxlen=self.max_points)
        self.imu_yaw = deque(maxlen=self.max_points)
        self.enc_left = deque(maxlen=self.max_points)
        self.enc_right = deque(maxlen=self.max_points)
        self.gas_ppm = deque(maxlen=self.max_points)
        self.temperature = deque(maxlen=self.max_points)
        self.pressure = deque(maxlen=self.max_points)
        self.battery = deque(maxlen=self.max_points)
        self.humidity = deque(maxlen=self.max_points)
        self.current_total = deque(maxlen=self.max_points)
        
        self.start_time = time.time()
        
        self.setup_ui()
        self.setup_connections()
    
    def setup_ui(self):
        """Setup telemetry UI"""
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Real-Time Telemetry")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title)
        
        # Current values display
        values_group = QGroupBox("Current Values")
        values_layout = QGridLayout()
        
        self.roll_label = QLabel("Roll: 0.0°")
        self.pitch_label = QLabel("Pitch: 0.0°")
        self.yaw_label = QLabel("Yaw: 0.0°")
        self.gas_label = QLabel("Gas: 0 PPM")
        self.temp_label = QLabel("Temp: 0.0°C")
        self.pressure_label = QLabel("Pressure: 0 Pa")
        self.battery_label = QLabel("Battery: 0.0 V")
        self.enc_left_label = QLabel("Enc L: 0")
        self.enc_right_label = QLabel("Enc R: 0")
        self.humidity_label = QLabel("Humidity: 0.0%")
        self.current_label = QLabel("Current: 0.0 A")
        self.odometry_label = QLabel("Position: X:0 Y:0 Z:0")
        
        values_layout.addWidget(self.roll_label, 0, 0)
        values_layout.addWidget(self.pitch_label, 0, 1)
        values_layout.addWidget(self.yaw_label, 0, 2)
        values_layout.addWidget(self.gas_label, 1, 0)
        values_layout.addWidget(self.temp_label, 1, 1)
        values_layout.addWidget(self.pressure_label, 1, 2)
        values_layout.addWidget(self.battery_label, 2, 0)
        values_layout.addWidget(self.enc_left_label, 2, 1)
        values_layout.addWidget(self.enc_right_label, 2, 2)
        values_layout.addWidget(self.humidity_label, 3, 0)
        values_layout.addWidget(self.current_label, 3, 1)
        values_layout.addWidget(self.odometry_label, 3, 2)
        
        values_group.setLayout(values_layout)
        layout.addWidget(values_group)
        
        # Graphs
        pg.setConfigOption('background', 'w')
        pg.setConfigOption('foreground', 'k')
        
        # IMU graph
        imu_group = QGroupBox("IMU (Roll, Pitch, Yaw)")
        imu_layout = QVBoxLayout()
        self.imu_plot = pg.PlotWidget()
        self.imu_plot.setLabel('left', 'Angle', units='deg')
        self.imu_plot.setLabel('bottom', 'Time', units='s')
        self.imu_plot.addLegend()
        self.imu_roll_curve = self.imu_plot.plot(pen='r', name='Roll')
        self.imu_pitch_curve = self.imu_plot.plot(pen='g', name='Pitch')
        self.imu_yaw_curve = self.imu_plot.plot(pen='b', name='Yaw')
        imu_layout.addWidget(self.imu_plot)
        imu_group.setLayout(imu_layout)
        layout.addWidget(imu_group)
        
        # Encoders graph
        enc_group = QGroupBox("Encoder Counts")
        enc_layout = QVBoxLayout()
        self.enc_plot = pg.PlotWidget()
        self.enc_plot.setLabel('left', 'Counts')
        self.enc_plot.setLabel('bottom', 'Time', units='s')
        self.enc_plot.addLegend()
        self.enc_left_curve = self.enc_plot.plot(pen='r', name='Left')
        self.enc_right_curve = self.enc_plot.plot(pen='b', name='Right')
        enc_layout.addWidget(self.enc_plot)
        enc_group.setLayout(enc_layout)
        layout.addWidget(enc_group)
        
        # Environmental sensors
        env_layout = QHBoxLayout()
        
        # Gas
        gas_group = QGroupBox("Gas Sensor")
        gas_layout = QVBoxLayout()
        self.gas_plot = pg.PlotWidget()
        self.gas_plot.setLabel('left', 'PPM')
        self.gas_plot.setLabel('bottom', 'Time', units='s')
        self.gas_curve = self.gas_plot.plot(pen='r')
        gas_layout.addWidget(self.gas_plot)
        gas_group.setLayout(gas_layout)
        env_layout.addWidget(gas_group)
        
        # Temperature
        temp_group = QGroupBox("Temperature")
        temp_layout = QVBoxLayout()
        self.temp_plot = pg.PlotWidget()
        self.temp_plot.setLabel('left', '°C')
        self.temp_plot.setLabel('bottom', 'Time', units='s')
        self.temp_curve = self.temp_plot.plot(pen='orange')
        temp_layout.addWidget(self.temp_plot)
        temp_group.setLayout(temp_layout)
        env_layout.addWidget(temp_group)
        
        layout.addLayout(env_layout)
        
        # Battery and pressure
        power_layout = QHBoxLayout()
        
        # Battery
        battery_group = QGroupBox("Battery Voltage")
        battery_layout = QVBoxLayout()
        self.battery_plot = pg.PlotWidget()
        self.battery_plot.setLabel('left', 'Voltage', units='V')
        self.battery_plot.setLabel('bottom', 'Time', units='s')
        self.battery_curve = self.battery_plot.plot(pen='g')
        battery_layout.addWidget(self.battery_plot)
        battery_group.setLayout(battery_layout)
        power_layout.addWidget(battery_group)
        
        # Pressure
        pressure_group = QGroupBox("Pressure")
        pressure_layout = QVBoxLayout()
        self.pressure_plot = pg.PlotWidget()
        self.pressure_plot.setLabel('left', 'Pa')
        self.pressure_plot.setLabel('bottom', 'Time', units='s')
        self.pressure_curve = self.pressure_plot.plot(pen='b')
        pressure_layout.addWidget(self.pressure_plot)
        pressure_group.setLayout(pressure_layout)
        power_layout.addWidget(pressure_group)
        
        layout.addLayout(power_layout)
        
        # Additional sensors
        extra_layout = QHBoxLayout()
        
        # Humidity
        humidity_group = QGroupBox("Humidity")
        humidity_layout = QVBoxLayout()
        self.humidity_plot = pg.PlotWidget()
        self.humidity_plot.setLabel('left', '%')
        self.humidity_plot.setLabel('bottom', 'Time', units='s')
        self.humidity_curve = self.humidity_plot.plot(pen='cyan')
        humidity_layout.addWidget(self.humidity_plot)
        humidity_group.setLayout(humidity_layout)
        extra_layout.addWidget(humidity_group)
        
        # Current
        current_group = QGroupBox("Total Current")
        current_layout = QVBoxLayout()
        self.current_plot = pg.PlotWidget()
        self.current_plot.setLabel('left', 'Current', units='A')
        self.current_plot.setLabel('bottom', 'Time', units='s')
        self.current_curve = self.current_plot.plot(pen='yellow')
        current_layout.addWidget(self.current_plot)
        current_group.setLayout(current_layout)
        extra_layout.addWidget(current_group)
        
        layout.addLayout(extra_layout)
        
        self.setLayout(layout)
    
    def setup_connections(self):
        """Setup signal connections"""
        self.ws_client.telemetry_received.connect(self.update_telemetry)
    
    def update_telemetry(self, data):
        """Update telemetry displays and graphs"""
        current_time = time.time() - self.start_time
        self.time_data.append(current_time)
        
        # IMU data
        if 'imu' in data:
            imu = data['imu']
            roll = imu.get('roll', 0)
            pitch = imu.get('pitch', 0)
            yaw = imu.get('yaw', 0)
            
            self.imu_roll.append(roll)
            self.imu_pitch.append(pitch)
            self.imu_yaw.append(yaw)
            
            self.roll_label.setText(f"Roll: {roll:.1f}°")
            self.pitch_label.setText(f"Pitch: {pitch:.1f}°")
            self.yaw_label.setText(f"Yaw: {yaw:.1f}°")
            
            self.imu_roll_curve.setData(list(self.time_data), list(self.imu_roll))
            self.imu_pitch_curve.setData(list(self.time_data), list(self.imu_pitch))
            self.imu_yaw_curve.setData(list(self.time_data), list(self.imu_yaw))
        
        # Encoder data
        enc_l = data.get('encL', 0)
        enc_r = data.get('encR', 0)
        self.enc_left.append(enc_l)
        self.enc_right.append(enc_r)
        self.enc_left_label.setText(f"Enc L: {enc_l}")
        self.enc_right_label.setText(f"Enc R: {enc_r}")
        self.enc_left_curve.setData(list(self.time_data), list(self.enc_left))
        self.enc_right_curve.setData(list(self.time_data), list(self.enc_right))
        
        # Gas sensor
        gas = data.get('gas', 0)
        self.gas_ppm.append(gas)
        self.gas_label.setText(f"Gas: {gas} PPM")
        self.gas_curve.setData(list(self.time_data), list(self.gas_ppm))
        
        # Temperature
        temp = data.get('temp', 0)
        self.temperature.append(temp)
        self.temp_label.setText(f"Temp: {temp:.1f}°C")
        self.temp_curve.setData(list(self.time_data), list(self.temperature))
        
        # Pressure
        press = data.get('pressure', 0)
        self.pressure.append(press)
        self.pressure_label.setText(f"Pressure: {press} Pa")
        self.pressure_curve.setData(list(self.time_data), list(self.pressure))
        
        # Battery
        battery = data.get('battery', 0)
        self.battery.append(battery)
        self.battery_label.setText(f"Battery: {battery:.2f} V")
        self.battery_curve.setData(list(self.time_data), list(self.battery))
        
        # Humidity
        humidity = data.get('humidity', 0)
        self.humidity.append(humidity)
        self.humidity_label.setText(f"Humidity: {humidity:.1f}%")
        self.humidity_curve.setData(list(self.time_data), list(self.humidity))
        
        # Current
        current = data.get('current', 0)
        self.current_total.append(current)
        self.current_label.setText(f"Current: {current:.2f} A")
        self.current_curve.setData(list(self.time_data), list(self.current_total))
        
        # Odometry
        if 'odometry' in data:
            odom = data['odometry']
            x = odom.get('x', 0)
            y = odom.get('y', 0)
            z = odom.get('z', 0)
            self.odometry_label.setText(f"Position: X:{x:.2f} Y:{y:.2f} Z:{z:.2f}")
