"""
Isaac Sim Viewport Capture Widget
Uses Isaac Sim's internal screenshot API for precise viewport capture
"""

import sys
import os
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QCheckBox, QSpinBox
from PySide6.QtCore import QTimer, Qt, Signal, QThread
from PySide6.QtGui import QPixmap, QImage
import numpy as np
import time
import tempfile
import threading
from pathlib import Path


class IsaacScreenshotThread(QThread):
    """Thread for capturing Isaac Sim screenshots"""
    screenshot_ready = Signal(str)  # Emits path to screenshot file
    error_occurred = Signal(str)
    
    def __init__(self):
        super().__init__()
        self.running = False
        self.capture_interval = 0.1  # 10 FPS default
        self.isaac_available = False
        self.screenshot_dir = None
        
        # Try to import Isaac Sim
        try:
            self._setup_isaac_sim()
            self.isaac_available = True
        except Exception as e:
            print(f"Isaac Sim not available: {e}")
            self.isaac_available = False
    
    def _setup_isaac_sim(self):
        """Setup Isaac Sim imports"""
        # Add Isaac Sim to path if needed
        import glob
        
        search_patterns = [
            "C:/isaac-sim",
            "C:/isaac-sim-*",
            "C:/NVIDIA/isaac-sim-*",
        ]
        
        for pattern in search_patterns:
            matches = glob.glob(pattern)
            for match in matches:
                if os.path.isdir(match):
                    if match not in sys.path:
                        sys.path.insert(0, match)
                    
                    # Add kit/python path
                    kit_python = os.path.join(match, "kit", "python")
                    if os.path.exists(kit_python) and kit_python not in sys.path:
                        sys.path.insert(0, kit_python)
        
        # Import Isaac Sim modules
        import omni.kit.app
        import omni.kit.viewport.utility
        from omni.kit.viewport.utility import get_active_viewport_window
        
        self.omni_app = omni.kit.app
        self.viewport_utility = omni.kit.viewport.utility
        
        # Create temp directory for screenshots
        self.screenshot_dir = tempfile.mkdtemp(prefix="isaac_screenshots_")
        print(f"Screenshot directory: {self.screenshot_dir}")
    
    def set_fps(self, fps):
        """Set capture frame rate"""
        self.capture_interval = 1.0 / max(1, min(30, fps))
    
    def start_capture(self):
        """Start screenshot capture"""
        if not self.isaac_available:
            self.error_occurred.emit("Isaac Sim not available")
            return
        
        self.running = True
        self.start()
    
    def stop_capture(self):
        """Stop screenshot capture"""
        self.running = False
        self.wait()
    
    def run(self):
        """Main capture loop"""
        frame_count = 0
        
        while self.running:
            try:
                if self.isaac_available:
                    screenshot_path = self._capture_viewport()
                    if screenshot_path:
                        self.screenshot_ready.emit(screenshot_path)
                        frame_count += 1
                
                time.sleep(self.capture_interval)
                
            except Exception as e:
                self.error_occurred.emit(f"Capture error: {e}")
                time.sleep(1.0)  # Wait longer on error
    
    def _capture_viewport(self):
        """Capture Isaac Sim viewport using internal API"""
        try:
            # Get active viewport
            viewport_window = self.viewport_utility.get_active_viewport_window()
            if not viewport_window:
                return None
            
            # Generate unique filename
            timestamp = int(time.time() * 1000)
            filename = f"isaac_viewport_{timestamp}.png"
            filepath = os.path.join(self.screenshot_dir, filename)
            
            # Capture viewport to file
            viewport_window.capture_viewport_to_file(filepath)
            
            # Wait a moment for file to be written
            time.sleep(0.01)
            
            if os.path.exists(filepath):
                return filepath
            else:
                return None
                
        except Exception as e:
            print(f"Viewport capture error: {e}")
            return None
    
    def cleanup(self):
        """Cleanup temp files"""
        if self.screenshot_dir and os.path.exists(self.screenshot_dir):
            try:
                import shutil
                shutil.rmtree(self.screenshot_dir)
            except:
                pass


class IsaacViewportCapture(QWidget):
    """Widget for capturing Isaac Sim viewport with internal API"""
    
    def __init__(self):
        super().__init__()
        self.setMinimumSize(400, 300)
        
        # Screenshot thread
        self.screenshot_thread = IsaacScreenshotThread()
        self.screenshot_thread.screenshot_ready.connect(self.display_screenshot)
        self.screenshot_thread.error_occurred.connect(self.handle_error)
        
        # Status
        self.is_capturing = False
        self.frame_count = 0
        self.last_fps_time = time.time()
        
        self.setup_ui()
        self.setup_fps_timer()
    
    def setup_ui(self):
        """Setup the UI"""
        layout = QVBoxLayout(self)
        
        # Title and controls
        header = QFrame()
        header_layout = QHBoxLayout(header)
        
        title = QLabel("Isaac Sim - Viewport Capture")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #2196F3;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # FPS control
        fps_label = QLabel("FPS:")
        header_layout.addWidget(fps_label)
        
        self.fps_spinbox = QSpinBox()
        self.fps_spinbox.setRange(1, 30)
        self.fps_spinbox.setValue(10)
        self.fps_spinbox.valueChanged.connect(self.update_fps)
        header_layout.addWidget(self.fps_spinbox)
        
        # Start/Stop button
        self.capture_btn = QPushButton("Start Capture")
        self.capture_btn.clicked.connect(self.toggle_capture)
        header_layout.addWidget(self.capture_btn)
        
        # Manual capture button
        manual_btn = QPushButton("Single Shot")
        manual_btn.clicked.connect(self.manual_capture)
        header_layout.addWidget(manual_btn)
        
        layout.addWidget(header)
        
        # Main display area
        self.display_label = QLabel()
        self.display_label.setStyleSheet("border: 2px solid #ddd; background-color: #f5f5f5;")
        self.display_label.setAlignment(Qt.AlignCenter)
        
        if self.screenshot_thread.isaac_available:
            self.display_label.setText("Isaac Sim viewport ready\nClick 'Start Capture' for live view")
        else:
            self.display_label.setText("Isaac Sim not detected\nMake sure Isaac Sim is running")
        
        self.display_label.setMinimumHeight(250)
        layout.addWidget(self.display_label)
        
        # Status bar
        status_frame = QFrame()
        status_layout = QHBoxLayout(status_frame)
        
        self.status_label = QLabel("Ready")
        if not self.screenshot_thread.isaac_available:
            self.status_label.setText("Isaac Sim not available")
        status_layout.addWidget(self.status_label)
        
        status_layout.addStretch()
        
        self.fps_display = QLabel("FPS: 0")
        status_layout.addWidget(self.fps_display)
        
        layout.addWidget(status_frame)
    
    def setup_fps_timer(self):
        """Setup FPS display timer"""
        self.fps_timer = QTimer()
        self.fps_timer.timeout.connect(self.update_fps_display)
        self.fps_timer.start(1000)  # Update every second
    
    def toggle_capture(self):
        """Toggle capture on/off"""
        if not self.screenshot_thread.isaac_available:
            self.status_label.setText("Isaac Sim not available")
            return
        
        if self.is_capturing:
            # Stop capture
            self.screenshot_thread.stop_capture()
            self.capture_btn.setText("Start Capture")
            self.status_label.setText("Capture stopped")
            self.is_capturing = False
        else:
            # Start capture
            self.screenshot_thread.set_fps(self.fps_spinbox.value())
            self.screenshot_thread.start_capture()
            self.capture_btn.setText("Stop Capture")
            self.status_label.setText(f"🔴 Capturing at {self.fps_spinbox.value()} FPS")
            self.is_capturing = True
    
    def manual_capture(self):
        """Take a single screenshot"""
        if not self.screenshot_thread.isaac_available:
            self.status_label.setText("Isaac Sim not available")
            return
        
        # Temporarily start capture for one frame
        if not self.is_capturing:
            self.screenshot_thread.set_fps(1)
            
            # Create a temporary thread for single capture
            temp_thread = IsaacScreenshotThread()
            temp_thread.screenshot_ready.connect(self.display_screenshot)
            temp_thread.error_occurred.connect(self.handle_error)
            
            if temp_thread.isaac_available:
                screenshot_path = temp_thread._capture_viewport()
                if screenshot_path:
                    self.display_screenshot(screenshot_path)
                    self.status_label.setText("Single screenshot captured")
                else:
                    self.status_label.setText("Screenshot failed")
    
    def update_fps(self, fps):
        """Update capture FPS"""
        if self.is_capturing:
            self.screenshot_thread.set_fps(fps)
            self.status_label.setText(f"🔴 Capturing at {fps} FPS")
    
    def display_screenshot(self, filepath):
        """Display captured screenshot"""
        try:
            if os.path.exists(filepath):
                # Load image
                pixmap = QPixmap(filepath)
                
                if not pixmap.isNull():
                    # Scale to fit widget
                    widget_size = self.display_label.size()
                    if widget_size.width() > 0 and widget_size.height() > 0:
                        scaled_pixmap = pixmap.scaled(
                            widget_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                        
                        self.display_label.setPixmap(scaled_pixmap)
                        self.frame_count += 1
                
                # Clean up old screenshot file
                try:
                    os.remove(filepath)
                except:
                    pass
            
        except Exception as e:
            print(f"Display error: {e}")
    
    def handle_error(self, error_msg):
        """Handle capture errors"""
        self.status_label.setText(f"Error: {error_msg}")
        if self.is_capturing:
            self.toggle_capture()  # Stop on error
    
    def update_fps_display(self):
        """Update FPS counter"""
        current_time = time.time()
        time_diff = current_time - self.last_fps_time
        
        if time_diff >= 1.0:
            fps = self.frame_count / time_diff
            self.fps_display.setText(f"FPS: {fps:.1f}")
            
            self.frame_count = 0
            self.last_fps_time = current_time
    
    def closeEvent(self, event):
        """Cleanup on close"""
        if self.is_capturing:
            self.screenshot_thread.stop_capture()
        
        self.screenshot_thread.cleanup()
        event.accept()