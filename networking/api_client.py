"""
REST API client for communicating with Raspberry Pi
"""

import requests
import json
from typing import Dict, Any
import random


class APIClient:
    """HTTP REST API client for robot control"""
    
    def __init__(self, config):
        self.config = config
        self.base_url = f"http://{config.get('pi_ip', '192.168.1.100')}:{config.get('pi_port', 8000)}"
        self.demo_mode = config.get('demo_mode', False)
        self.timeout = 2.0
    
    def update_config(self, config):
        """Update configuration"""
        self.config = config
        self.base_url = f"http://{config.get('pi_ip', '192.168.1.100')}:{config.get('pi_port', 8000)}"
        self.demo_mode = config.get('demo_mode', False)
    
    def _make_request(self, method, endpoint, data=None):
        """Make HTTP request with error handling"""
        if self.demo_mode:
            return self._demo_response(endpoint, data)
        
        try:
            url = f"{self.base_url}{endpoint}"
            
            if method == "GET":
                response = requests.get(url, timeout=self.timeout)
            elif method == "POST":
                response = requests.post(url, json=data, timeout=self.timeout)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            response.raise_for_status()
            return response.json() if response.text else {}
        
        except requests.exceptions.ConnectionError:
            raise Exception("Cannot connect to robot")
        except requests.exceptions.Timeout:
            raise Exception("Request timeout")
        except requests.exceptions.RequestException as e:
            raise Exception(f"Request failed: {str(e)}")
    
    def _demo_response(self, endpoint, data):
        """Generate demo responses for testing"""
        if "/calibrate/" in endpoint:
            return {"status": "running", "progress": 0}
        elif "/calibration/status" in endpoint:
            return {"status": "complete", "progress": 100, 
                   "imu_offset": {"x": 0.01, "y": -0.02, "z": 0.00},
                   "motor_offsets": {"left": 5, "right": -3}}
        elif "/move" in endpoint:
            return {"status": "ok"}
        elif "/stop" in endpoint:
            return {"status": "ok"}
        elif "/capture_image" in endpoint:
            return {"status": "ok", "filename": "capture_001.jpg"}
        elif "/set/pipeline_diameter" in endpoint:
            return {"status": "ok"}
        elif "/camera_control" in endpoint:
            return {"status": "ok", "command": data.get("command")}
        elif "/lights_control" in endpoint:
            return {"status": "ok", "state": data.get("state")}
        elif "/mode_control" in endpoint:
            return {"status": "ok", "mode": data.get("mode")}
        elif "/servo_control" in endpoint:
            return {"status": "ok", "servo": data.get("servo"), "angle": data.get("angle")}
        else:
            return {"status": "ok"}
    
    def check_connection(self):
        """Check if connection to Pi is alive"""
        if self.demo_mode:
            return True
        
        try:
            response = requests.get(f"{self.base_url}/health", timeout=1.0)
            return response.status_code == 200
        except:
            return False
    
    # Movement commands
    def move(self, linear: float, angular: float):
        """Send movement command
        
        Args:
            linear: Linear velocity (m/s)
            angular: Angular velocity (rad/s)
        """
        return self._make_request("POST", "/move", {
            "linear": linear,
            "angular": angular
        })
    
    def stop(self):
        """Stop robot movement"""
        return self._make_request("POST", "/stop")
    
    # Calibration commands
    def calibrate_imu(self):
        """Start IMU calibration"""
        return self._make_request("POST", "/calibrate/imu")
    
    def calibrate_motors(self):
        """Start motor calibration"""
        return self._make_request("POST", "/calibrate/motors")
    
    def calibrate_sensors(self):
        """Start sensor zeroing"""
        return self._make_request("POST", "/calibrate/sensors")
    
    def get_calibration_status(self):
        """Get calibration status"""
        return self._make_request("GET", "/calibration/status")
    
    # Configuration
    def set_pipeline_diameter(self, diameter: float):
        """Set pipeline diameter
        
        Args:
            diameter: Diameter in millimeters
        """
        return self._make_request("POST", "/set/pipeline_diameter", {
            "diameter": diameter
        })
    
    # Image capture
    def capture_image(self):
        """Capture current camera frame"""
        return self._make_request("POST", "/capture_image")
    
    # Camera control
    def camera_control(self, command: str):
        """Control camera open/close
        
        Args:
            command: "OPEN" or "CLOSE"
        """
        return self._make_request("POST", "/camera_control", {
            "command": command
        })
    
    # Lights control
    def lights_control(self, state: bool):
        """Control lights on/off
        
        Args:
            state: True for ON, False for OFF
        """
        return self._make_request("POST", "/lights_control", {
            "state": state
        })
    
    # Mode control
    def mode_control(self, mode: str):
        """Set control mode
        
        Args:
            mode: "manual" or "autonomous"
        """
        return self._make_request("POST", "/mode_control", {
            "mode": mode
        })
    
    # Joint control commands
    def send_joint_command(self, joint_name: str, angle: int):
        """Send individual joint command
        
        Args:
            joint_name: Joint identifier (J1A, J2A, J1B, J2B)
            angle: Angle in degrees (-55 to 55)
        """
        return self._make_request("POST", "/joint_control", {
            "joint": joint_name,
            "angle": angle
        })
    
    # Arm control commands
    def send_arm_command(self, command: str):
        """Send arm control command
        
        Args:
            command: Arm command (INIT_ARMS, RESET_ARMS, OPEN_ARMS, CLOSE_ARMS)
        """
        return self._make_request("POST", "/arm_control", {
            "command": command
        })
    
    def send_arm_positions(self, positions: dict):
        """Send multiple joint positions for arm control
        
        Args:
            positions: Dictionary of joint names to angles {joint: angle}
        """
        return self._make_request("POST", "/arm_positions", {
            "positions": positions
        })
    
    # Camera control commands
    def send_camera_pan(self, angle: float):
        """Send camera pan command
        
        Args:
            angle: Pan angle in degrees (-180 to 180)
        """
        return self._make_request("POST", "/camera/pan", {
            "angle": angle
        })
    
    def send_camera_tilt(self, angle: float):
        """Send camera tilt command
        
        Args:
            angle: Tilt angle in degrees (-90 to 90)
        """
        return self._make_request("POST", "/camera/tilt", {
            "angle": angle
        })
    
    def send_camera_settings(self, settings: dict):
        """Send camera settings
        
        Args:
            settings: Dictionary of camera settings
        """
        return self._make_request("POST", "/camera/settings", {
            "settings": settings
        })
    
    def start_burst_capture(self, count: int, quality: int = 80):
        """Start burst capture
        
        Args:
            count: Number of images to capture
            quality: JPEG quality (1-100)
        """
        return self._make_request("POST", "/camera/burst", {
            "count": count,
            "quality": quality
        })
    
    def start_timelapse(self, interval: int, quality: int = 80):
        """Start time-lapse capture
        
        Args:
            interval: Interval between captures in seconds
            quality: JPEG quality (1-100)
        """
        return self._make_request("POST", "/camera/timelapse/start", {
            "interval": interval,
            "quality": quality
        })
    
    def stop_timelapse(self):
        """Stop time-lapse capture"""
        return self._make_request("POST", "/camera/timelapse/stop")
    
    def start_recording(self, duration: int, resolution: str = "1080p"):
        """Start video recording
        
        Args:
            duration: Recording duration in seconds
            resolution: Video resolution
        """
        return self._make_request("POST", "/camera/record/start", {
            "duration": duration,
            "resolution": resolution
        })
    
    def stop_recording(self):
        """Stop video recording"""
        return self._make_request("POST", "/camera/record/stop")
    
    # Servo control commands
    def send_servo_command(self, servo_name: str, angle: int):
        """Send servo control command
        
        Args:
            servo_name: Servo identifier (servo_1, servo_2, servo_3)
            angle: Servo angle in degrees (0-180)
        """
        return self._make_request("POST", "/servo_control", {
            "servo": servo_name,
            "angle": angle
        })