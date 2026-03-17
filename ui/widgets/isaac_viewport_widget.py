"""
Isaac Sim Viewport Widget - Captures exact 3D robot from Isaac Sim
Shows your real robot model in the GUI dashboard
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout
from PySide6.QtCore import QTimer, Qt, pyqtSignal
from PySide6.QtGui import QPixmap, QImage
import numpy as np
import cv2
import pyautogui
import win32gui
import win32con


class IsaacViewportWidget(QWidget):
    """Widget that captures Isaac Sim viewport and displays your exact robot"""
    
    def __init__(self):
        super().__init__()
        self.setMinimumSize(400, 300)
        
        # Isaac Sim window detection
        self.isaac_window = None
        self.isaac_rect = None
        self.capturing = False
        
        # Joint positions for synchronization
        self.joint_positions = {}
        
        self.setup_ui()
        self.setup_capture_timer()
        self.find_isaac_sim_window()
    
    def setup_ui(self):
        """Setup the UI"""
        layout = QVBoxLayout(self)
        
        # Title and controls
        header_layout = QHBoxLayout()
        
        title = QLabel("Isaac Sim - Live Robot View")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #2196F3;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Control buttons
        self.capture_btn = QPushButton("Start Capture")
        self.capture_btn.clicked.connect(self.toggle_capture)
        header_layout.addWidget(self.capture_btn)
        
        self.find_window_btn = QPushButton("Find Isaac Sim")
        self.find_window_btn.clicked.connect(self.find_isaac_sim_window)
        header_layout.addWidget(self.find_window_btn)
        
        layout.addLayout(header_layout)
        
        # Main display area
        self.display_label = QLabel()
        self.display_label.setStyleSheet("border: 2px solid #ddd; background-color: #f0f0f0;")
        self.display_label.setAlignment(Qt.AlignCenter)
        self.display_label.setText("Isaac Sim viewport will appear here\nClick 'Find Isaac Sim' to detect window")
        self.display_label.setMinimumHeight(250)
        layout.addWidget(self.display_label)
        
        # Status info
        self.status_label = QLabel("Status: Not connected")
        self.status_label.setStyleSheet("color: #666; font-size: 10px;")
        layout.addWidget(self.status_label)
    
    def setup_capture_timer(self):
        """Setup timer for capturing screenshots"""
        self.capture_timer = QTimer()
        self.capture_timer.timeout.connect(self.capture_isaac_viewport)
        # 15 FPS for smooth updates without too much CPU usage
        self.capture_timer.setInterval(66)  # ~15 FPS  
  
    def find_isaac_sim_window(self):
        """Find Isaac Sim window"""
        def enum_windows_callback(hwnd, windows):
            if win32gui.IsWindowVisible(hwnd):
                window_title = win32gui.GetWindowText(hwnd)
                if "isaac" in window_title.lower() or "omniverse" in window_title.lower():
                    windows.append((hwnd, window_title))
            return True
        
        windows = []
        win32gui.EnumWindows(enum_windows_callback, windows)
        
        if windows:
            # Use the first Isaac Sim window found
            self.isaac_window = windows[0][0]
            window_title = windows[0][1]
            
            # Get window rectangle
            rect = win32gui.GetWindowRect(self.isaac_window)
            self.isaac_rect = rect
            
            self.status_label.setText(f"Found: {window_title}")
            self.status_label.setStyleSheet("color: green; font-size: 10px;")
            
            # Enable capture button
            self.capture_btn.setEnabled(True)
            
            print(f"Found Isaac Sim window: {window_title}")
            print(f"Window rect: {rect}")
            
        else:
            self.status_label.setText("Isaac Sim window not found - make sure Isaac Sim is running")
            self.status_label.setStyleSheet("color: red; font-size: 10px;")
            self.capture_btn.setEnabled(False)
    
    def toggle_capture(self):
        """Start/stop capturing Isaac Sim viewport"""
        if not self.capturing:
            if self.isaac_window and self.isaac_rect:
                self.capturing = True
                self.capture_timer.start()
                self.capture_btn.setText("Stop Capture")
                self.status_label.setText("Capturing Isaac Sim viewport...")
                self.status_label.setStyleSheet("color: blue; font-size: 10px;")
            else:
                self.find_isaac_sim_window()
        else:
            self.capturing = False
            self.capture_timer.stop()
            self.capture_btn.setText("Start Capture")
            self.status_label.setText("Capture stopped")
            self.status_label.setStyleSheet("color: orange; font-size: 10px;")
    
    def capture_isaac_viewport(self):
        """Capture Isaac Sim viewport and display it"""
        if not self.isaac_window or not self.isaac_rect:
            return
        
        try:
            # Check if window still exists
            if not win32gui.IsWindow(self.isaac_window):
                self.find_isaac_sim_window()
                return
            
            # Get updated window rectangle (in case window moved)
            rect = win32gui.GetWindowRect(self.isaac_window)
            
            # Adjust for window borders and title bar
            # Typical window has ~8px border and ~30px title bar
            x, y, right, bottom = rect
            x += 8  # Left border
            y += 30  # Title bar
            right -= 8  # Right border  
            bottom -= 8  # Bottom border
            
            width = right - x
            height = bottom - y
            
            if width <= 0 or height <= 0:
                return
            
            # Capture screenshot of Isaac Sim viewport area
            screenshot = pyautogui.screenshot(region=(x, y, width, height))
            
            # Convert PIL image to QPixmap
            screenshot_array = np.array(screenshot)
            height, width, channel = screenshot_array.shape
            bytes_per_line = 3 * width
            
            q_image = QImage(screenshot_array.data, width, height, bytes_per_line, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(q_image)
            
            # Scale to fit widget while maintaining aspect ratio
            scaled_pixmap = pixmap.scaled(
                self.display_label.size(), 
                Qt.KeepAspectRatio, 
                Qt.SmoothTransformation
            )
            
            self.display_label.setPixmap(scaled_pixmap)
            
        except Exception as e:
            print(f"Capture error: {e}")
            self.status_label.setText(f"Capture error: {str(e)}")
            self.status_label.setStyleSheet("color: red; font-size: 10px;")
    
    def update_joint_positions(self, joint_positions):
        """Update joint positions (for future synchronization)"""
        self.joint_positions = joint_positions
        # Joint positions are sent to Isaac Sim via the existing bridge
        # This widget just displays the result
    
    def update_orientation(self, roll, pitch, yaw):
        """Update orientation (for future synchronization)"""
        # Orientation changes are reflected in Isaac Sim
        # This widget shows the visual result
        pass