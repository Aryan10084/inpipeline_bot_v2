"""
ROS2 Network Client for Pipeline Robot Control
Connects to ROS2 running on Raspberry Pi over network
"""

import socket
import json
import threading
import time
from typing import Dict, Optional, Callable
from dataclasses import dataclass


@dataclass
class ROS2Command:
    """ROS2 command structure"""
    topic: str
    msg_type: str
    data: dict
    timestamp: float = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()


class ROS2NetworkClient:
    """Network client to send ROS2 commands to Pi"""
    
    def __init__(self, pi_ip: str = "192.168.1.100", ros2_port: int = 9090):
        self.pi_ip = pi_ip
        self.ros2_port = ros2_port
        self.connected = False
        self.socket = None
        self.callbacks = []
        
        # Command queue for reliable delivery
        self.command_queue = []
        self.queue_lock = threading.Lock()
        
        # Connection monitoring
        self.connection_thread = None
        self.running = False
        
        print(f"ROS2 Network Client initialized for Pi at {pi_ip}:{ros2_port}")
    
    def set_pi_ip(self, ip: str):
        """Update Pi IP address"""
        self.pi_ip = ip
        print(f"Pi IP updated to: {ip}")
    
    def add_callback(self, callback: Callable):
        """Add callback for status updates"""
        self.callbacks.append(callback)
    
    def connect(self) -> bool:
        """Connect to ROS2 bridge on Pi"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(5.0)  # 5 second timeout
            
            print(f"Connecting to Pi ROS2 bridge at {self.pi_ip}:{self.ros2_port}...")
            self.soc