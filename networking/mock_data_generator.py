
"""
Mock data generator for demo/showcase mode
Simulates robot telemetry without actual hardware
"""

import random
import math
import time
from PySide6.QtCore import QObject, QTimer, Signal


class MockDataGenerator(QObject):
    """Generates realistic mock robot data for demos"""

    # Signals matching real data streams
    telemetry_received = Signal(dict)
    video_frame_received = Signal(bytes)
    imu_data_received = Signal(dict)
    joint_state_received = Signal(dict)

    def __init__(self):
        super().__init__()
        self.running = False
        self.time_offset = time.time()

        # Timers for different data rates
        self.telemetry_timer = QTimer()
        self.telemetry_timer.timeout.connect(self.generate_telemetry)

        self.imu_timer = QTimer()
        self.imu_timer.timeout.connect(self.generate_imu)

        self.joint_timer = QTimer()
        self.joint_timer.timeout.connect(self.generate_joints)

        # Mock state
        self.battery_voltage = 12.6
        self.battery_drain = 0.001
        self.motor_speed = 0.0
        self.servo_angles = [90, 90, 90, 90, 90, 90, 90, 90]
        self.orientation = [0.0, 0.0, 0.0]  # roll, pitch, yaw

    def start(self):
        """Start generating mock data"""
        self.running = True
        self.telemetry_timer.start(100)  # 10 Hz
        self.imu_timer.start(100)  # 10 Hz
        self.joint_timer.start(50)  # 20 Hz
        print("🎭 Mock data generator started")

    def stop(self):
        """Stop generating mock data"""
        self.running = False
        self.telemetry_timer.stop()
        self.imu_timer.stop()
        self.joint_timer.stop()

    def generate_telemetry(self):
        """Generate mock telemetry data"""
        # Simulate battery drain
        self.battery_voltage -= self.battery_drain
        if self.battery_voltage < 10.5:
            self.battery_voltage = 12.6  # "Recharge"

        # Simulate sensor readings with noise
        telemetry = {
            'timestamp': time.time() - self.time_offset,
            'battery': {
                'voltage': self.battery_voltage + random.uniform(-0.1, 0.1),
                'current': abs(self.motor_speed) * 2.5 + random.uniform(0, 0.5),
                'percentage': int((self.battery_voltage - 10.5) / 2.1 * 100)
            },
            'motors': {
                'left': self.motor_speed + random.uniform(-0.05, 0.05),
                'right': self.motor_speed + random.uniform(-0.05, 0.05),
                'temperature': 35 + abs(self.motor_speed) * 10 + random.uniform(-2, 2)
            },
            'sensors': {
                'gas': random.randint(50, 150),
                'temperature': 22 + random.uniform(-1, 1),
                'humidity': 45 + random.uniform(-5, 5),
                'pressure': 1013 + random.uniform(-2, 2)
            },
            'status': 'operational',
            'mode': 'autonomous' if random.random() > 0.9 else 'manual'
        }

        self.telemetry_received.emit(telemetry)

    def generate_imu(self):
        """Generate mock IMU data"""
        # Simulate gentle rocking motion
        t = time.time() - self.time_offset
        self.orientation[0] = math.sin(t * 0.5) * 5  # roll ±5°
        self.orientation[1] = math.cos(t * 0.3) * 3  # pitch ±3°
        self.orientation[2] += random.uniform(-0.5, 0.5)  # yaw drift

        imu_data = {
            'timestamp': t,
            'orientation': {
                'roll': self.orientation[0],
                'pitch': self.orientation[1],
                'yaw': self.orientation[2]
            },
            'angular_velocity': {
                'x': random.uniform(-0.1, 0.1),
                'y': random.uniform(-0.1, 0.1),
                'z': random.uniform(-0.05, 0.05)
            },
            'linear_acceleration': {
                'x': random.uniform(-0.2, 0.2),
                'y': random.uniform(-0.2, 0.2),
                'z': 9.81 + random.uniform(-0.1, 0.1)
            }
        }

        self.imu_data_received.emit(imu_data)

    def generate_joints(self):
        """Generate mock joint state data"""
        # Simulate servo movement with smooth transitions
        for i in range(len(self.servo_angles)):
            target = 90 + math.sin(time.time() * 0.2 + i) * 30
            self.servo_angles[i] += (target - self.servo_angles[i]) * 0.1

        joint_data = {
            'timestamp': time.time() - self.time_offset,
            'positions': self.servo_angles.copy(),
            'names': [
                'arm1_j1a', 'arm1_j1b', 'arm1_j2a', 'arm1_j2b',
                'arm2_j1a', 'arm2_j1b', 'arm2_j2a', 'arm2_j2b'
            ]
        }

        self.joint_state_received.emit(joint_data)

    def set_motor_speed(self, speed):
        """Update motor speed for realistic telemetry"""
        self.motor_speed = max(-1.0, min(1.0, speed))

    def set_servo_angle(self, index, angle):
        """Update servo target angle"""
        if 0 <= index < len(self.servo_angles):
            self.servo_angles[index] = angle
