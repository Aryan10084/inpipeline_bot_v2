"""
Production WebSocket client for real-time communication with Raspberry Pi
Handles video streaming, telemetry, and orientation data
"""

import asyncio
import websockets
import json
import base64
import logging
import threading
import time
from typing import Dict, Optional, Callable
from PySide6.QtCore import QObject, Signal
import cv2
import numpy as np

logger = logging.getLogger(__name__)


class ProductionWebSocketClient(QObject):
    """Production WebSocket client for real-time robot communication"""
    
    # Signals for Qt integration
    connected = Signal()
    disconnected = Signal()
    video_frame_received = Signal(object)  # numpy array
    telemetry_received = Signal(dict)
    orientation_received = Signal(dict)
    simulation_data_received = Signal(dict)
    connection_error = Signal(str)
    
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.pi_ip = config.get('pi_ip', '192.168.1.100')
        self.ws_port = config.get('websocket_port', config.get('pi_port', 8000))  # Use same port as API
        
        # WebSocket connections
        self.video_ws = None
        self.telemetry_ws = None
        self.orientation_ws = None
        self.simulation_ws = None
        
        # Connection state
        self.is_connected = False
        self.reconnect_attempts = 0
        self.max_reconnect_attempts = 10
        self.reconnect_delay = 2.0
        
        # Event loop and tasks
        self.loop = None
        self.tasks = []
        self.running = False
        
        # Threading
        self.thread = None
        
        # Statistics
        self.stats = {
            'video_frames': 0,
            'telemetry_updates': 0,
            'last_video_time': 0,
            'last_telemetry_time': 0,
            'video_fps': 0.0,
            'telemetry_rate': 0.0
        }
        
        logger.info(f"WebSocket client initialized for {self.pi_ip}:{self.ws_port}")
    
    def update_config(self, config):
        """Update configuration"""
        self.config = config
        self.pi_ip = config.get('pi_ip', '192.168.1.100')
        self.ws_port = config.get('websocket_port', config.get('pi_port', 8000))  # Use same port as API
        logger.info(f"WebSocket config updated: {self.pi_ip}:{self.ws_port}")
    
    def connect_to_server(self):
        """Start WebSocket connections in separate thread"""
        if self.running:
            logger.warning("WebSocket client already running")
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._run_event_loop, daemon=True)
        self.thread.start()
        logger.info("WebSocket client thread started")
    
    def disconnect(self):
        """Disconnect all WebSocket connections"""
        logger.info("Disconnecting WebSocket client")
        self.running = False
        
        if self.loop and not self.loop.is_closed():
            # Cancel all tasks
            for task in self.tasks:
                if not task.done():
                    task.cancel()
            
            # Schedule loop stop
            self.loop.call_soon_threadsafe(self.loop.stop)
        
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=5.0)
        
        self.is_connected = False
        self.disconnected.emit()
        logger.info("WebSocket client disconnected")
    
    def _run_event_loop(self):
        """Run the asyncio event loop in separate thread"""
        try:
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)
            
            # Create connection tasks
            self.tasks = [
                self.loop.create_task(self._connect_video_stream()),
                self.loop.create_task(self._connect_telemetry_stream()),
                self.loop.create_task(self._connect_orientation_stream()),
                self.loop.create_task(self._stats_updater())
            ]
            
            # Run event loop
            self.loop.run_forever()
            
        except Exception as e:
            logger.error(f"Event loop error: {e}")
            self.connection_error.emit(str(e))
        finally:
            if self.loop and not self.loop.is_closed():
                self.loop.close()
    
    async def _connect_video_stream(self):
        """Connect to video stream WebSocket"""
        uri = f"ws://{self.pi_ip}:{self.ws_port}/ws/video"
        
        while self.running:
            try:
                logger.info(f"Connecting to video stream: {uri}")
                
                async with websockets.connect(uri, ping_interval=20, ping_timeout=10) as websocket:
                    self.video_ws = websocket
                    logger.info("Video stream connected")
                    
                    if not self.is_connected:
                        self.is_connected = True
                        self.connected.emit()
                    
                    self.reconnect_attempts = 0
                    
                    async for message in websocket:
                        if not self.running:
                            break
                        
                        try:
                            data = json.loads(message)
                            # Check if this is a video frame message
                            if data.get('type') == 'video_frame' and 'image' in data:
                                await self._process_video_frame(data)
                            else:
                                logger.debug(f"Received non-video message: {data.get('type', 'unknown')}")
                        except Exception as e:
                            logger.error(f"Video frame processing error: {e}")
            
            except Exception as e:
                logger.error(f"Video stream connection error: {e}")
                self.video_ws = None
                
                if self.running:
                    await self._handle_reconnect("video")
    
    async def _connect_telemetry_stream(self):
        """Connect to telemetry stream WebSocket"""
        uri = f"ws://{self.pi_ip}:{self.ws_port}/ws/telemetry"
        
        while self.running:
            try:
                logger.info(f"Connecting to telemetry stream: {uri}")
                
                async with websockets.connect(uri, ping_interval=20, ping_timeout=10) as websocket:
                    self.telemetry_ws = websocket
                    logger.info("Telemetry stream connected")
                    
                    async for message in websocket:
                        if not self.running:
                            break
                        
                        try:
                            data = json.loads(message)
                            await self._process_telemetry_data(data)
                        except Exception as e:
                            logger.error(f"Telemetry processing error: {e}")
            
            except Exception as e:
                logger.error(f"Telemetry stream connection error: {e}")
                self.telemetry_ws = None
                
                if self.running:
                    await self._handle_reconnect("telemetry")
    
    async def _connect_orientation_stream(self):
        """Connect to orientation stream WebSocket"""
        uri = f"ws://{self.pi_ip}:{self.ws_port}/ws/orientation"
        
        while self.running:
            try:
                logger.info(f"Connecting to orientation stream: {uri}")
                
                async with websockets.connect(uri, ping_interval=20, ping_timeout=10) as websocket:
                    self.orientation_ws = websocket
                    logger.info("Orientation stream connected")
                    
                    async for message in websocket:
                        if not self.running:
                            break
                        
                        try:
                            data = json.loads(message)
                            await self._process_orientation_data(data)
                        except Exception as e:
                            logger.error(f"Orientation processing error: {e}")
            
            except Exception as e:
                logger.error(f"Orientation stream connection error: {e}")
                self.orientation_ws = None
                
                if self.running:
                    await self._handle_reconnect("orientation")
    
    async def _process_video_frame(self, data: Dict):
        """Process received video frame"""
        try:
            # Decode base64 image
            image_data = base64.b64decode(data['image'])
            
            # Convert to numpy array
            nparr = np.frombuffer(image_data, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if frame is not None:
                # Update statistics
                self.stats['video_frames'] += 1
                current_time = time.time()
                
                if self.stats['last_video_time'] > 0:
                    time_diff = current_time - self.stats['last_video_time']
                    if time_diff > 0:
                        self.stats['video_fps'] = 1.0 / time_diff
                
                self.stats['last_video_time'] = current_time
                
                # Emit signal with frame
                self.video_frame_received.emit(frame)
            
        except Exception as e:
            logger.error(f"Video frame decode error: {e}")
    
    async def _process_telemetry_data(self, data: Dict):
        """Process received telemetry data"""
        try:
            # Update statistics
            self.stats['telemetry_updates'] += 1
            current_time = time.time()
            
            if self.stats['last_telemetry_time'] > 0:
                time_diff = current_time - self.stats['last_telemetry_time']
                if time_diff > 0:
                    self.stats['telemetry_rate'] = 1.0 / time_diff
            
            self.stats['last_telemetry_time'] = current_time
            
            # Emit telemetry signal
            self.telemetry_received.emit(data)
            
        except Exception as e:
            logger.error(f"Telemetry processing error: {e}")
    
    async def _process_orientation_data(self, data: Dict):
        """Process received orientation data"""
        try:
            # Emit orientation signal
            self.orientation_received.emit(data)
            
        except Exception as e:
            logger.error(f"Orientation processing error: {e}")
    
    async def _handle_reconnect(self, stream_type: str):
        """Handle reconnection logic"""
        if self.reconnect_attempts >= self.max_reconnect_attempts:
            logger.error(f"Max reconnection attempts reached for {stream_type}")
            self.connection_error.emit(f"Failed to reconnect {stream_type} stream")
            return
        
        self.reconnect_attempts += 1
        delay = self.reconnect_delay * self.reconnect_attempts
        
        logger.info(f"Reconnecting {stream_type} in {delay}s (attempt {self.reconnect_attempts})")
        await asyncio.sleep(delay)
    
    async def _stats_updater(self):
        """Update connection statistics"""
        while self.running:
            try:
                await asyncio.sleep(5.0)  # Update every 5 seconds
                
                logger.debug(f"WebSocket Stats - Video FPS: {self.stats['video_fps']:.1f}, "
                           f"Telemetry Rate: {self.stats['telemetry_rate']:.1f} Hz")
                
            except Exception as e:
                logger.error(f"Stats updater error: {e}")
    
    def get_connection_status(self) -> Dict:
        """Get detailed connection status"""
        return {
            "connected": self.is_connected,
            "pi_ip": self.pi_ip,
            "ws_port": self.ws_port,
            "video_connected": self.video_ws is not None,
            "telemetry_connected": self.telemetry_ws is not None,
            "orientation_connected": self.orientation_ws is not None,
            "reconnect_attempts": self.reconnect_attempts,
            "stats": self.stats.copy()
        }
    
    def get_statistics(self) -> Dict:
        """Get performance statistics"""
        return self.stats.copy()