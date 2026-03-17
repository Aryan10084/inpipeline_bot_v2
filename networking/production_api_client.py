"""
Production REST API client for communicating with Raspberry Pi
No mock modes - production ready with proper error handling
"""

import requests
import json
import logging
from typing import Dict, Any, Optional
import time

logger = logging.getLogger(__name__)


class ProductionAPIClient:
    """Production HTTP REST API client for robot control"""
    
    def __init__(self, config):
        self.config = config
        self.pi_ip = config.get('pi_ip', '192.168.1.100')
        self.pi_port = config.get('pi_port', 8000)
        self.base_url = f"http://{self.pi_ip}:{self.pi_port}"
        self.timeout = 5.0
        self.retry_count = 3
        self.retry_delay = 1.0
        
        # Connection state
        self.connected = False
        self.last_health_check = 0
        self.health_check_interval = 5.0  # seconds
        
        logger.info(f"API Client initialized for {self.base_url}")
    
    def update_config(self, config):
        """Update configuration"""
        self.config = config
        self.pi_ip = config.get('pi_ip', '192.168.1.100')
        self.pi_port = config.get('pi_port', 8000)
        self.base_url = f"http://{self.pi_ip}:{self.pi_port}"
        logger.info(f"API Client config updated: {self.base_url}")
    
    def _make_request(self, method: str, endpoint: str, data: Optional[Dict] = None, retries: int = None) -> Dict:
        """Make HTTP request with retry logic and error handling"""
        if retries is None:
            retries = self.retry_count
        
        url = f"{self.base_url}{endpoint}"
        
        for attempt in range(retries + 1):
            try:
                if method == "GET":
                    response = requests.get(url, timeout=self.timeout)
                elif method == "POST":
                    response = requests.post(url, json=data, timeout=self.timeout)
                else:
                    raise ValueError(f"Unsupported method: {method}")
                
                response.raise_for_status()
                self.connected = True
                
                return response.json() if response.text else {"status": "ok"}
            
            except requests.exceptions.ConnectionError:
                self.connected = False
                if attempt < retries:
                    logger.warning(f"Connection failed, retrying in {self.retry_delay}s (attempt {attempt + 1}/{retries + 1})")
                    time.sleep(self.retry_delay)
                    continue
                raise Exception(f"Cannot connect to robot at {self.base_url}")
            
            except requests.exceptions.Timeout:
                if attempt < retries:
                    logger.warning(f"Request timeout, retrying (attempt {attempt + 1}/{retries + 1})")
                    time.sleep(self.retry_delay)
                    continue
                raise Exception("Request timeout - robot not responding")
            
            except requests.exceptions.HTTPError as e:
                raise Exception(f"HTTP error: {e.response.status_code} - {e.response.text}")
            
            except requests.exceptions.RequestException as e:
                raise Exception(f"Request failed: {str(e)}")
    
    def check_connection(self) -> bool:
        """Check if connection to Pi is alive with caching"""
        current_time = time.time()
        
        # Use cached result if recent
        if current_time - self.last_health_check < self.health_check_interval:
            return self.connected
        
        try:
            response = requests.get(f"{self.base_url}/health", timeout=2.0)
            self.connected = response.status_code == 200
            self.last_health_check = current_time
            
            if self.connected:
                logger.debug("Health check passed")
            else:
                logger.warning(f"Health check failed: {response.status_code}")
            
            return self.connected
        
        except Exception as e:
            self.connected = False
            self.last_health_check = current_time
            logger.warning(f"Health check failed: {e}")
            return False
    
    def get_connection_status(self) -> Dict:
        """Get detailed connection status"""
        is_connected = self.check_connection()
        return {
            "connected": is_connected,
            "pi_ip": self.pi_ip,
            "pi_port": self.pi_port,
            "last_check": self.last_health_check,
            "base_url": self.base_url
        }
    
    # Movement commands
    def move(self, linear: float, angular: float) -> Dict:
        """Send movement command"""
        logger.info(f"Sending move command: linear={linear}, angular={angular}")
        return self._make_request("POST", "/move", {
            "linear": linear,
            "angular": angular
        })
    
    def stop(self) -> Dict:
        """Stop robot movement"""
        logger.info("Sending stop command")
        return self._make_request("POST", "/stop")
    
    # PWM control
    def send_pwm_command(self, pwm_value: int) -> Dict:
        """Send PWM command"""
        logger.info(f"Sending PWM command: {pwm_value}")
        return self._make_request("POST", "/pwm_control", {
            "pwm_value": pwm_value
        })
    
    # Joint control commands
    def send_joint_command(self, joint_name: str, angle: int) -> Dict:
        """Send individual joint command"""
        logger.info(f"Sending joint command: {joint_name}={angle}°")
        return self._make_request("POST", "/joint_control", {
            "joint": joint_name,
            "angle": angle
        })
    
    def send_arm_positions(self, positions: Dict[str, int]) -> Dict:
        """Send multiple joint positions for arm control"""
        logger.info(f"Sending arm positions: {positions}")
        return self._make_request("POST", "/arm_positions", {
            "positions": positions
        })
    
    # Servo control commands
    def send_servo_command(self, servo_name: str, angle: int) -> Dict:
        """Send servo control command"""
        logger.info(f"Sending servo command: {servo_name}={angle}°")
        return self._make_request("POST", "/servo_control", {
            "servo": servo_name,
            "angle": angle
        })
    
    # Camera control
    def camera_control(self, command: str) -> Dict:
        """Control camera open/close"""
        logger.info(f"Sending camera command: {command}")
        return self._make_request("POST", "/camera_control", {
            "command": command
        })
    
    def send_camera_pan(self, angle: float) -> Dict:
        """Send camera pan command"""
        logger.info(f"Sending camera pan: {angle}°")
        return self._make_request("POST", "/camera/pan", {
            "angle": angle
        })
    
    def send_camera_tilt(self, angle: float) -> Dict:
        """Send camera tilt command"""
        logger.info(f"Sending camera tilt: {angle}°")
        return self._make_request("POST", "/camera/tilt", {
            "angle": angle
        })
    
    # Lights control
    def lights_control(self, state: bool) -> Dict:
        """Control lights on/off"""
        logger.info(f"Sending lights command: {state}")
        return self._make_request("POST", "/lights_control", {
            "state": state
        })
    
    def send_lights_brightness(self, brightness: int) -> Dict:
        """Send lights brightness command"""
        logger.info(f"Sending lights brightness: {brightness}%")
        return self._make_request("POST", "/lights_control", {
            "state": brightness > 0
        })
    
    # Mode control
    def mode_control(self, mode: str) -> Dict:
        """Set control mode"""
        logger.info(f"Sending mode command: {mode}")
        return self._make_request("POST", "/mode_control", {
            "mode": mode
        })
    
    # Calibration commands
    def calibrate_imu(self) -> Dict:
        """Start IMU calibration"""
        logger.info("Starting IMU calibration")
        return self._make_request("POST", "/calibrate/imu")
    
    def calibrate_motors(self) -> Dict:
        """Start motor calibration"""
        logger.info("Starting motor calibration")
        return self._make_request("POST", "/calibrate/motors")
    
    def calibrate_sensors(self) -> Dict:
        """Start sensor zeroing"""
        logger.info("Starting sensor calibration")
        return self._make_request("POST", "/calibrate/sensors")
    
    def get_calibration_status(self) -> Dict:
        """Get calibration status"""
        return self._make_request("GET", "/calibration/status")
    
    # Configuration
    def set_pipeline_diameter(self, diameter: float) -> Dict:
        """Set pipeline diameter"""
        logger.info(f"Setting pipeline diameter: {diameter} mm")
        return self._make_request("POST", "/set/pipeline_diameter", {
            "diameter": diameter
        })
    
    # Image capture
    def capture_image(self) -> Dict:
        """Capture current camera frame"""
        logger.info("Capturing image")
        return self._make_request("POST", "/capture_image")
    
    # Camera settings and capture
    def send_camera_settings(self, settings: Dict) -> Dict:
        """Send camera settings"""
        logger.info(f"Sending camera settings: {settings}")
        return self._make_request("POST", "/camera/settings", {
            "settings": settings
        })
    
    def start_burst_capture(self, count: int, quality: int = 80) -> Dict:
        """Start burst capture"""
        logger.info(f"Starting burst capture: {count} images")
        return self._make_request("POST", "/camera/burst", {
            "count": count,
            "quality": quality
        })
    
    def start_timelapse(self, interval: int, quality: int = 80) -> Dict:
        """Start time-lapse capture"""
        logger.info(f"Starting timelapse: {interval}s interval")
        return self._make_request("POST", "/camera/timelapse/start", {
            "interval": interval,
            "quality": quality
        })
    
    def stop_timelapse(self) -> Dict:
        """Stop time-lapse capture"""
        logger.info("Stopping timelapse")
        return self._make_request("POST", "/camera/timelapse/stop")
    
    def start_recording(self, duration: int, resolution: str = "1080p") -> Dict:
        """Start video recording"""
        logger.info(f"Starting recording: {duration}s at {resolution}")
        return self._make_request("POST", "/camera/record/start", {
            "duration": duration,
            "resolution": resolution
        })
    
    def stop_recording(self) -> Dict:
        """Stop video recording"""
        logger.info("Stopping recording")
        return self._make_request("POST", "/camera/record/stop")