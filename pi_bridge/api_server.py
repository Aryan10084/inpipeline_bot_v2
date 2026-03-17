#!/usr/bin/env python3
"""
FastAPI Server for Raspberry Pi Bridge
Provides REST API and WebSocket streaming for laptop control application
"""

import asyncio
import json
import logging
from datetime import datetime
from typing import Dict, Optional
import yaml
import cv2
import base64
import threading
import time

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load configuration
with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

# Create FastAPI app
app = FastAPI(title="Pipeline Robot Bridge API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
class RobotState:
    def __init__(self):
        self.connected = False
        self.calibration_status = {"status": "idle", "progress": 0}
        self.telemetry_data = {}
        self.video_frame = None
        self.orientation = {"roll": 0, "pitch": 0, "yaw": 0}
        
robot_state = RobotState()

# Camera globals
camera = None
current_frame = None
camera_running = False

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, list] = {
            "video": [],
            "telemetry": [],
            "orientation": [],
            "simulation": []
        }
    
    async def connect(self, websocket: WebSocket, stream_type: str):
        await websocket.accept()
        self.active_connections[stream_type].append(websocket)
        logger.info(f"Client connected to {stream_type} stream")
    
    def disconnect(self, websocket: WebSocket, stream_type: str):
        self.active_connections[stream_type].remove(websocket)
        logger.info(f"Client disconnected from {stream_type} stream")
    
    async def broadcast(self, message: dict, stream_type: str):
        for connection in self.active_connections[stream_type]:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to {stream_type}: {e}")

manager = ConnectionManager()

# Pydantic models for request validation
class MoveCommand(BaseModel):
    linear: float
    angular: float

class JointCommand(BaseModel):
    joint: str
    angle: int

class ArmCommand(BaseModel):
    command: str

class PipelineDiameter(BaseModel):
    diameter: float

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "connected": robot_state.connected
    }

# Movement commands
@app.post("/move")
async def move_robot(command: MoveCommand):
    """Send movement command to robot"""
    logger.info(f"Move command: linear={command.linear}, angular={command.angular}")
    
    # TODO: Publish to ROS2 /cmd_vel topic
    # For now, just acknowledge
    
    return {
        "status": "ok",
        "command": "move",
        "linear": command.linear,
        "angular": command.angular
    }

@app.post("/stop")
async def stop_robot():
    """Emergency stop"""
    logger.info("Stop command received")
    
    # TODO: Publish stop to ROS2
    
    return {"status": "ok", "command": "stop"}

# Joint control
@app.post("/joint_control")
async def control_joint(command: JointCommand):
    """Control individual joint"""
    logger.info(f"Joint command: {command.joint} = {command.angle}°")
    
    # Validate joint name
    valid_joints = ["J1A", "J2A", "J1B", "J2B"]
    if command.joint not in valid_joints:
        raise HTTPException(status_code=400, detail="Invalid joint name")
    
    # Validate angle range
    if command.angle < -55 or command.angle > 55:
        raise HTTPException(status_code=400, detail="Angle out of range (-55 to 55)")
    
    # TODO: Publish to ROS2 joint topic
    
    return {
        "status": "ok",
        "joint": command.joint,
        "angle": command.angle
    }

# Arm control
@app.post("/arm_control")
async def control_arm(command: ArmCommand):
    """Control arm (INIT, RESET, OPEN, CLOSE)"""
    logger.info(f"Arm command: {command.command}")
    
    valid_commands = ["INIT_ARMS", "RESET_ARMS", "OPEN_ARMS", "CLOSE_ARMS"]
    if command.command not in valid_commands:
        raise HTTPException(status_code=400, detail="Invalid arm command")
    
    # TODO: Publish to ROS2 arm control topic
    
    return {
        "status": "ok",
        "command": command.command
    }

class ArmPositionsCommand(BaseModel):
    positions: dict  # Dictionary of joint positions {joint: angle}

@app.post("/arm_positions")
async def control_arm_positions(command: ArmPositionsCommand):
    """Control multiple arm positions simultaneously"""
    logger.info(f"Arm positions: {command.positions}")
    
    # Validate joint names
    valid_joints = ["J1A", "J2A", "J1B", "J2B"]
    for joint in command.positions.keys():
        if joint not in valid_joints:
            raise HTTPException(status_code=400, detail=f"Invalid joint name: {joint}")
    
    # Validate angles
    for joint, angle in command.positions.items():
        if not -55 <= angle <= 55:
            raise HTTPException(status_code=400, detail=f"Angle out of range for {joint}: {angle}")
    
    # TODO: Publish to ROS2 joint control topic
    
    return {"status": "ok", "positions": command.positions}

class CameraCommand(BaseModel):
    command: str

@app.post("/camera_control")
async def control_camera(command: CameraCommand):
    """Control camera open/close"""
    logger.info(f"Camera command: {command.command}")
    
    if command.command not in ["OPEN", "CLOSE"]:
        raise HTTPException(status_code=400, detail="Invalid camera command")
    
    # TODO: Execute camera sequence
    
    return {"status": "ok", "command": command.command}

def start_camera():
    """Start camera capture in background thread"""
    global camera, current_frame, camera_running
    
    try:
        logger.info("Starting camera...")
        camera = cv2.VideoCapture(0)  # Try camera index 0
        
        if not camera.isOpened():
            logger.error("Failed to open camera")
            return
        
        # Set camera properties
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        camera.set(cv2.CAP_PROP_FPS, 30)
        
        camera_running = True
        logger.info("✅ Camera started successfully")
        
        while camera_running:
            ret, frame = camera.read()
            if ret:
                # Add timestamp overlay
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                cv2.putText(frame, timestamp, (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                # Add "LIVE" indicator
                cv2.putText(frame, "LIVE", (10, frame.shape[0] - 10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                
                current_frame = frame
            else:
                logger.warning("Failed to read camera frame")
            
            time.sleep(1/30)  # 30 FPS
            
    except Exception as e:
        logger.error(f"Camera error: {e}")
    finally:
        if camera:
            camera.release()
        camera_running = False
        logger.info("Camera stopped")

def stop_camera():
    """Stop camera capture"""
    global camera_running
    camera_running = False

# Calibration endpoints
@app.post("/calibrate/imu")
async def calibrate_imu():
    """Start IMU calibration"""
    logger.info("Starting IMU calibration")
    
    robot_state.calibration_status = {
        "status": "running",
        "progress": 0,
        "type": "imu"
    }
    
    # TODO: Start calibration in background task
    
    return {"status": "ok", "message": "IMU calibration started"}

@app.post("/calibrate/motors")
async def calibrate_motors():
    """Start motor calibration"""
    logger.info("Starting motor calibration")
    
    robot_state.calibration_status = {
        "status": "running",
        "progress": 0,
        "type": "motors"
    }
    
    # TODO: Start calibration in background task
    
    return {"status": "ok", "message": "Motor calibration started"}

@app.post("/calibrate/sensors")
async def calibrate_sensors():
    """Zero all sensors"""
    logger.info("Starting sensor calibration")
    
    robot_state.calibration_status = {
        "status": "running",
        "progress": 0,
        "type": "sensors"
    }
    
    # TODO: Start calibration in background task
    
    return {"status": "ok", "message": "Sensor calibration started"}

@app.get("/calibration/status")
async def get_calibration_status():
    """Get calibration status"""
    return robot_state.calibration_status

# Configuration
@app.post("/set/pipeline_diameter")
async def set_pipeline_diameter(data: PipelineDiameter):
    """Set pipeline diameter"""
    logger.info(f"Setting pipeline diameter: {data.diameter} mm")
    
    # TODO: Store in config or publish to ROS2
    
    return {
        "status": "ok",
        "diameter": data.diameter
    }

# Image capture
@app.post("/capture_image")
async def capture_image():
    """Capture current camera frame"""
    logger.info("Capturing image")
    
    if current_frame is not None:
        try:
            # Create captures directory if it doesn't exist
            import os
            os.makedirs("captures", exist_ok=True)
            
            # Save current frame
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"capture_{timestamp}.jpg"
            filepath = f"captures/{filename}"
            
            success = cv2.imwrite(filepath, current_frame)
            
            if success:
                logger.info(f"Image saved: {filepath}")
                return {
                    "status": "ok",
                    "filename": filename,
                    "filepath": filepath,
                    "timestamp": timestamp
                }
            else:
                raise Exception("Failed to save image")
                
        except Exception as e:
            logger.error(f"Capture failed: {e}")
            return {
                "status": "error",
                "message": str(e),
                "timestamp": datetime.now().strftime("%Y%m%d_%H%M%S")
            }
    else:
        return {
            "status": "error",
            "message": "No camera frame available",
            "timestamp": datetime.now().strftime("%Y%m%d_%H%M%S")
        }

# WebSocket endpoints
@app.websocket("/ws/video")
async def websocket_video(websocket: WebSocket):
    """Video stream WebSocket"""
    await manager.connect(websocket, "video")
    try:
        while True:
            if current_frame is not None:
                try:
                    # Encode frame as JPEG
                    _, buffer = cv2.imencode('.jpg', current_frame, 
                                           [cv2.IMWRITE_JPEG_QUALITY, 80])
                    
                    # Send as JSON
                    frame_data = {
                        'type': 'video_frame',
                        'timestamp': time.time(),
                        'image': base64.b64encode(buffer).decode('utf-8'),
                        'format': 'jpeg',
                        'width': current_frame.shape[1],
                        'height': current_frame.shape[0],
                        'fps': 30
                    }
                    await websocket.send_json(frame_data)
                    
                except Exception as e:
                    logger.error(f"Video frame send error: {e}")
            
            await asyncio.sleep(1/30)  # 30 FPS
    except WebSocketDisconnect:
        manager.disconnect(websocket, "video")

@app.websocket("/ws/telemetry")
async def websocket_telemetry(websocket: WebSocket):
    """Telemetry stream WebSocket"""
    await manager.connect(websocket, "telemetry")
    try:
        while True:
            await asyncio.sleep(0.1)
    except WebSocketDisconnect:
        manager.disconnect(websocket, "telemetry")

@app.websocket("/ws/orientation")
async def websocket_orientation(websocket: WebSocket):
    """Orientation stream WebSocket"""
    await manager.connect(websocket, "orientation")
    try:
        while True:
            await asyncio.sleep(0.1)
    except WebSocketDisconnect:
        manager.disconnect(websocket, "orientation")

@app.websocket("/ws/simulation")
async def websocket_simulation(websocket: WebSocket):
    """Simulation sync WebSocket"""
    await manager.connect(websocket, "simulation")
    try:
        while True:
            await asyncio.sleep(0.1)
    except WebSocketDisconnect:
        manager.disconnect(websocket, "simulation")

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    logger.info("Starting Pipeline Robot Bridge API")
    logger.info(f"REST API on port {config['network']['rest_port']}")
    logger.info(f"WebSocket on port {config['network']['websocket_port']}")
    
    # Start camera in background thread
    camera_thread = threading.Thread(target=start_camera, daemon=True)
    camera_thread.start()
    
    # TODO: Initialize ROS2 connection
    robot_state.connected = True

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down Pipeline Robot Bridge API")
    
    # Stop camera
    stop_camera()
    
    robot_state.connected = False

# Run server
if __name__ == "__main__":
    # Run both REST API and WebSocket on same port for simplicity
    uvicorn.run(
        "api_server:app",
        host=config['network']['host'],
        port=config['network']['rest_port'],
        reload=False,
        log_level="info"
    )
