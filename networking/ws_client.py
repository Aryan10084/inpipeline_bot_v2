"""
WebSocket client for real-time data streaming
"""

from PySide6.QtCore import QObject, Signal, QTimer
import json
import numpy as np
import cv2
from threading import Thread
import time
import random
import math


class WebSocketClient(QObject):
    """WebSocket client for streaming data"""
    
    # Signals for different data types
    video_frame_received = Signal(np.ndarray)
    orientation_received = Signal(dict)
    telemetry_received = Signal(dict)
    simulation_data_received = Signal(dict)
    connected = Signal()
    disconnected = Signal()
    
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.is_connected = False
        self.demo_mode = config.get('demo_mode', False)
        
        # Demo mode timers
        self.demo_video_timer = QTimer()
        self.demo_telemetry_timer = QTimer()
        self.demo_orientation_timer = QTimer()
        
        self.demo_video_timer.timeout.connect(self._generate_demo_video)
        self.demo_telemetry_timer.timeout.connect(self._generate_demo_telemetry)
        self.demo_orientation_timer.timeout.connect(self._generate_demo_orientation)
        
        # Demo data state
        self.demo_time = 0
        self.demo_enc_left = 0
        self.demo_enc_right = 0
    
    def update_config(self, config):
        """Update configuration"""
        self.config = config
        self.demo_mode = config.get('demo_mode', False)
    
    def connect_to_server(self):
        """Connect to WebSocket server"""
        if self.demo_mode:
            self.start_demo_mode()
            return
        
        # TODO: Implement actual WebSocket connection
        # For now, just emit connected signal
        self.is_connected = True
        self.connected.emit()
    
    def disconnect(self):
        """Disconnect from WebSocket server"""
        self.is_connected = False
        self.demo_video_timer.stop()
        self.demo_telemetry_timer.stop()
        self.demo_orientation_timer.stop()
        self.disconnected.emit()
    
    def start_demo_mode(self):
        """Start demo mode with simulated data"""
        self.is_connected = True
        self.demo_time = 0
        
        # Start demo timers (optimized for performance)
        self.demo_video_timer.start(100)  # ~10 FPS (reduced from 30)
        self.demo_telemetry_timer.start(200)  # 5 Hz (reduced from 20)
        self.demo_orientation_timer.start(200)  # 5 Hz (reduced from 20)
        
        self.connected.emit()
    
    def _generate_demo_video(self):
        """Generate demo video frames (optimized)"""
        # Create a simple animated frame (smaller for performance)
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Add some animated content
        t = time.time()
        x = int(320 + 200 * math.sin(t))
        y = int(240 + 150 * math.cos(t * 0.7))
        
        # Draw moving circle
        cv2.circle(frame, (x, y), 30, (0, 255, 0), -1)
        
        # Add text overlay
        cv2.putText(frame, "DEMO MODE - Pipeline View", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, f"Time: {int(t)}s", (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        
        # Add crosshair
        cv2.line(frame, (320, 0), (320, 480), (255, 0, 0), 1)
        cv2.line(frame, (0, 240), (640, 240), (255, 0, 0), 1)
        
        # Removed noise generation for better performance
        
        self.video_frame_received.emit(frame)
    
    def _generate_demo_telemetry(self):
        """Generate demo telemetry data"""
        self.demo_time += 0.05
        t = self.demo_time
        
        # Simulate encoder counts
        self.demo_enc_left += random.randint(-5, 5)
        self.demo_enc_right += random.randint(-5, 5)
        
        telemetry = {
            "imu": {
                "roll": 5 * math.sin(t * 0.5) + random.uniform(-1, 1),
                "pitch": 3 * math.cos(t * 0.3) + random.uniform(-0.5, 0.5),
                "yaw": (t * 10) % 360
            },
            "encL": self.demo_enc_left,
            "encR": self.demo_enc_right,
            "gas": int(100 + 50 * math.sin(t * 0.2) + random.uniform(-10, 10)),
            "temp": 25 + 5 * math.sin(t * 0.1) + random.uniform(-1, 1),
            "pressure": int(101325 + 1000 * math.sin(t * 0.15)),
            "battery": 12.0 - (t * 0.001) + random.uniform(-0.1, 0.1),
            "humidity": 45 + 10 * math.sin(t * 0.08) + random.uniform(-2, 2),
            "current": 1.5 + 0.5 * math.sin(t * 0.3) + random.uniform(-0.1, 0.1),
            "odometry": {
                "x": t * 0.1 * math.cos(t * 0.05),
                "y": t * 0.1 * math.sin(t * 0.05),
                "z": 0.0
            },
            "voltage_readings": {
                "main_battery_voltage": 24.8 - (t * 0.0005),
                "system_voltage": 5.0 + random.uniform(-0.1, 0.1),
                "arm_a_voltage": 12.4 + random.uniform(-0.2, 0.2),
                "arm_b_voltage": 12.2 + random.uniform(-0.2, 0.2)
            },
            "current_readings": {
                "j1a_current": 0.5 + random.uniform(-0.1, 0.1),
                "j2a_current": 0.3 + random.uniform(-0.1, 0.1),
                "j1b_current": 0.4 + random.uniform(-0.1, 0.1),
                "j2b_current": 0.2 + random.uniform(-0.1, 0.1),
                "total_current": 1.4 + random.uniform(-0.2, 0.2)
            },
            "system_status": {
                "connection_status": "connected",
                "temperature": 28.5 + random.uniform(-1, 1),
                "data_rate": 10.0 + random.uniform(-0.5, 0.5),
                "error_count": 0,
                "uptime": int(t)
            }
        }
        
        self.telemetry_received.emit(telemetry)
    
    def _generate_demo_orientation(self):
        """Generate demo orientation data"""
        t = self.demo_time
        
        orientation = {
            "roll": 5 * math.sin(t * 0.5),
            "pitch": 3 * math.cos(t * 0.3),
            "yaw": (t * 10) % 360
        }
        
        self.orientation_received.emit(orientation)
    
    def send_command(self, command, data):
        """Send command through WebSocket"""
        if not self.is_connected:
            return
        
        # TODO: Implement actual WebSocket send
        pass
