"""
Production ROS2 Client - Network mode only
Sends commands via WebSocket to Pi5, no local ROS2 required
"""

import logging
import json
import time
from typing import Dict, Optional, Callable

logger = logging.getLogger(__name__)


class ProductionROS2Client:
    """Production ROS2 client that sends commands via WebSocket to Pi5"""
    
    def __init__(self, ws_client):
        self.ws_client = ws_client
        self.callbacks = []
        self.connected = False
        
        # Connect to WebSocket client signals
        if hasattr(ws_client, 'connected'):
            ws_client.connected.connect(self._on_connected)
        if hasattr(ws_client, 'disconnected'):
            ws_client.disconnected.connect(self._on_disconnected)
        
        logger.info("Production ROS2 Client initialized (WebSocket mode)")
    
    def _on_connected(self):
        """Handle WebSocket connection"""
        self.connected = True
        logger.info("ROS2 Client connected via WebSocket")
    
    def _on_disconnected(self):
        """Handle WebSocket disconnection"""
        self.connected = False
        logger.info("ROS2 Client disconnected")
    
    def add_callback(self, callback: Callable):
        """Add callback for status updates"""
        self.callbacks.append(callback)
    
    def _send_command(self, command_type: str, data: Dict) -> bool:
        """Send command via WebSocket"""
        # Check WebSocket connection status
        if not hasattr(self.ws_client, 'is_connected') or not self.ws_client.is_connected:
            logger.warning(f"Cannot send {command_type} - WebSocket not connected")
            return False
        
        try:
            command = {
                'type': command_type,
                'data': data,
                'timestamp': time.time()
            }
            
            # Send via WebSocket (assuming ws_client has a send method)
            if hasattr(self.ws_client, 'send_command'):
                self.ws_client.send_command(command)
            
            logger.info(f"Sent {command_type} command: {data}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send {command_type} command: {e}")
            return False
    
    def send_velocity_command(self, linear_x: float, angular_z: float) -> bool:
        """Send velocity command for movement"""
        return self._send_command('movement', {
            'command': 'move',
            'linear': linear_x,
            'angular': angular_z
        })
    
    def send_pwm_command(self, pwm_value: int) -> bool:
        """Send PWM command for motor control"""
        pwm_clamped = max(0, min(255, pwm_value))
        return self._send_command('movement', {
            'command': 'pwm',
            'pwm_value': pwm_clamped
        })
    
    def send_joint_command(self, joint_positions: Dict[str, float]) -> bool:
        """Send joint position commands"""
        return self._send_command('arm_control', {
            'command': 'set_positions',
            'positions': joint_positions
        })
    
    def send_servo_command(self, servo_name: str, angle: int) -> bool:
        """Send servo control command"""
        angle_clamped = max(0, min(180, angle))
        return self._send_command('servo_control', {
            'servo_name': servo_name,
            'angle': angle_clamped
        })
    
    def send_camera_pan(self, angle: float) -> bool:
        """Send camera pan command"""
        angle_clamped = max(-180.0, min(180.0, angle))
        return self._send_command('camera_control', {
            'command': 'pan',
            'angle': angle_clamped
        })
    
    def send_camera_tilt(self, angle: float) -> bool:
        """Send camera tilt command"""
        angle_clamped = max(-90.0, min(90.0, angle))
        return self._send_command('camera_control', {
            'command': 'tilt',
            'angle': angle_clamped
        })
    
    def send_lights_command(self, brightness: int) -> bool:
        """Send lights brightness command"""
        brightness_clamped = max(0, min(100, brightness))
        return self._send_command('lights_control', {
            'brightness': brightness_clamped,
            'state': brightness_clamped > 0
        })
    
    def send_mode_command(self, mode: str) -> bool:
        """Send robot mode command"""
        if mode not in ['manual', 'autonomous']:
            logger.error(f"Invalid mode: {mode}")
            return False
        
        return self._send_command('mode_control', {
            'mode': mode
        })
    
    def stop_robot(self) -> bool:
        """Send stop command (zero velocity)"""
        return self.send_velocity_command(0.0, 0.0)
    
    def get_connection_status(self) -> Dict:
        """Get connection status"""
        return {
            'connected': self.connected,
            'mode': 'websocket',
            'type': 'production'
        }


class ProductionROS2Manager:
    """Manager for production ROS2 client"""
    
    def __init__(self, ws_client):
        self.client = ProductionROS2Client(ws_client)
        self.running = False
    
    def start(self) -> bool:
        """Start ROS2 client"""
        try:
            self.running = True
            logger.info("Production ROS2 client started")
            return True
        except Exception as e:
            logger.error(f"Failed to start ROS2 client: {e}")
            return False
    
    def stop(self):
        """Stop ROS2 client"""
        self.running = False
        logger.info("Production ROS2 client stopped")
    
    def get_client(self) -> Optional[ProductionROS2Client]:
        """Get the ROS2 client instance"""
        return self.client if self.running else None


def get_production_ros2_manager(ws_client) -> ProductionROS2Manager:
    """Get production ROS2 manager"""
    return ProductionROS2Manager(ws_client)