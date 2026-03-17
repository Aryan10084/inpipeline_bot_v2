"""
Isaac Sim Viewport Fallback Capture
Precise viewport region capture when Isaac Sim API is not available
"""

import sys
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QPushButton, QFrame, QCheckBox, QSpinBox, QSlider)
from PySide6.QtCore import QTimer, Qt, Signal
from PySide6.QtGui import QPixmap, QImage, QPainter, QPen, QColor
import numpy as np
import time

# Import screenshot libraries
try:
    import win32gui
    import win32ui
    import win32con
    WIN32_AVAILABLE = True
except ImportError:
    WIN32_AVAILABLE = False

try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False


class IsaacViewportFallback(QWidget):
    """Fallback viewport capture using precise window region detection"""
    
    def __init__(self):
        super().__init__()
        self.setMinimumSize(400, 300)
        
        # Window detection
        self.isaac_window_handle = None
        self.isaac_window_rect = None
        self.viewport_region = None
        
        # Capture settings
        self.auto_capture = False
        self.capture_fps = 10
        self.last_capture_time = 0
        
        # Viewport region adjustment (percentages)
        self.viewport_margins = {
            'top': 15,     # Menu bar and toolbar
            'bottom': 5,   # Status bar
            'left': 20,    # Side panels
            'right': 20    # Property panels
        }
        
        # Status
        self.is_isaac_detected = False
        self.last_screenshot = None
        self.frame_count = 0
        self.last_fps_time = time.time()
        
        self.setup_ui()
        self.setup_capture_timer()
        self.detect_isaac_window()
    
    def setup_ui(self):
        """Setup the UI"""
        layout = QVBoxLayout(self)
        
        # Title and controls
        header = QFrame()
        header_layout = QHBoxLayout(header)
        
        title = QLabel("Isaac Sim - Viewport Region Capture")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #FF9800;")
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
        
        # Auto capture checkbox
        self.auto_checkbox = QCheckBox("Auto Capture")
        self.auto_checkbox.toggled.connect(self.toggle_auto_capture)
        header_layout.addWidget(self.auto_checkbox)
        
        # Manual capture button
        self.capture_btn = QPushButton("Capture Now")
        self.capture_btn.clicked.connect(self.manual_capture)
        header_layout.addWidget(self.capture_btn)
        
        # Detect window button
        detect_btn = QPushButton("Find Isaac Sim")
        detect_btn.clicked.connect(self.detect_isaac_window)
        header_layout.addWidget(detect_btn)
        
        layout.addWidget(header)
        
        # Viewport region adjustment controls
        region_frame = QFrame()
        region_frame.setStyleSheet("border: 1px solid #ccc; padding: 5px;")
        region_layout = QVBoxLayout(region_frame)
        
        region_title = QLabel("Viewport Region Adjustment")
        region_title.setStyleSheet("font-weight: bold;")
        region_layout.addWidget(region_title)
        
        # Margin controls
        margins_layout = QHBoxLayout()
        
        for margin_name in ['top', 'bottom', 'left', 'right']:
            margin_group = QVBoxLayout()
            
            label = QLabel(f"{margin_name.title()}:")
            margin_group.addWidget(label)
            
            slider = QSlider(Qt.Horizontal)
            slider.setRange(0, 50)
            slider.setValue(self.viewport_margins[margin_name])
            slider.valueChanged.connect(lambda v, name=margin_name: self.update_margin(name, v))
            margin_group.addWidget(slider)
            
            value_label = QLabel(f"{self.viewport_margins[margin_name]}%")
            setattr(self, f"{margin_name}_label", value_label)
            margin_group.addWidget(value_label)
            
            margins_layout.addLayout(margin_group)
        
        region_layout.addLayout(margins_layout)
        layout.addWidget(region_frame)
        
        # Main display area
        self.display_label = QLabel()
        self.display_label.setStyleSheet("border: 2px solid #ddd; background-color: #f5f5f5;")
        self.display_label.setAlignment(Qt.AlignCenter)
        self.display_label.setText("Isaac Sim not detected\nClick 'Find Isaac Sim' to locate window")
        self.display_label.setMinimumHeight(200)
        layout.addWidget(self.display_label)
        
        # Status bar
        status_frame = QFrame()
        status_layout = QHBoxLayout(status_frame)
        
        self.status_label = QLabel("Status: Searching for Isaac Sim...")
        status_layout.addWidget(self.status_label)
        
        status_layout.addStretch()
        
        self.fps_display = QLabel("FPS: 0")
        status_layout.addWidget(self.fps_display)
        
        layout.addWidget(status_frame)
    
    def setup_capture_timer(self):
        """Setup automatic capture timer"""
        self.capture_timer = QTimer()
        self.capture_timer.timeout.connect(self.auto_capture_screenshot)
        
        # FPS calculation timer
        self.fps_timer = QTimer()
        self.fps_timer.timeout.connect(self.update_fps_display)
        self.fps_timer.start(1000)
    
    def detect_isaac_window(self):
        """Detect Isaac Sim window and calculate viewport region"""
        self.status_label.setText("Searching for Isaac Sim window...")
        
        if WIN32_AVAILABLE:
            self._detect_with_win32()
        elif PYAUTOGUI_AVAILABLE:
            self._detect_with_pyautogui()
        else:
            self.status_label.setText("No screenshot library available")
            return
        
        if self.is_isaac_detected:
            self._calculate_viewport_region()
            self.status_label.setText("✅ Isaac Sim detected! Viewport region calculated")
            self.display_label.setText("Isaac Sim window found!\nViewport region calculated\nEnable 'Auto Capture' to start")
        else:
            self.status_label.setText("❌ Isaac Sim window not found")
    
    def _detect_with_win32(self):
        """Detect Isaac Sim using Win32 API"""
        try:
            def enum_windows_callback(hwnd, windows):
                if win32gui.IsWindowVisible(hwnd):
                    window_title = win32gui.GetWindowText(hwnd)
                    if any(keyword in window_title.lower() for keyword in ['isaac', 'sim', 'omniverse']):
                        windows.append((hwnd, window_title))
                return True
            
            windows = []
            win32gui.EnumWindows(enum_windows_callback, windows)
            
            if windows:
                # Use the first Isaac Sim window found
                self.isaac_window_handle, window_title = windows[0]
                
                # Get window rectangle
                rect = win32gui.GetWindowRect(self.isaac_window_handle)
                self.isaac_window_rect = rect
                
                self.is_isaac_detected = True
                print(f"Found Isaac Sim window: {window_title}")
                print(f"Window rect: {rect}")
                
        except Exception as e:
            print(f"Win32 detection failed: {e}")
            self.is_isaac_detected = False
    
    def _detect_with_pyautogui(self):
        """Detect Isaac Sim using PyAutoGUI (fallback)"""
        try:
            # For PyAutoGUI, we'll use screen center as default
            screen_width, screen_height = pyautogui.size()
            
            # Assume Isaac Sim window covers most of the screen
            self.isaac_window_rect = (0, 0, screen_width, screen_height)
            self.is_isaac_detected = True
            
            print("Using PyAutoGUI fallback - assuming fullscreen Isaac Sim")
            
        except Exception as e:
            print(f"PyAutoGUI detection failed: {e}")
            self.is_isaac_detected = False
    
    def _calculate_viewport_region(self):
        """Calculate viewport region based on window size and margins"""
        if not self.isaac_window_rect:
            return
        
        left, top, right, bottom = self.isaac_window_rect
        width = right - left
        height = bottom - top
        
        # Calculate margins in pixels
        top_margin = int(height * self.viewport_margins['top'] / 100)
        bottom_margin = int(height * self.viewport_margins['bottom'] / 100)
        left_margin = int(width * self.viewport_margins['left'] / 100)
        right_margin = int(width * self.viewport_margins['right'] / 100)
        
        # Calculate viewport region
        viewport_left = left + left_margin
        viewport_top = top + top_margin
        viewport_right = right - right_margin
        viewport_bottom = bottom - bottom_margin
        
        self.viewport_region = (viewport_left, viewport_top, viewport_right, viewport_bottom)
        
        print(f"Viewport region: {self.viewport_region}")
    
    def update_margin(self, margin_name, value):
        """Update viewport margin"""
        self.viewport_margins[margin_name] = value
        
        # Update label
        label = getattr(self, f"{margin_name}_label")
        label.setText(f"{value}%")
        
        # Recalculate viewport region
        if self.is_isaac_detected:
            self._calculate_viewport_region()
    
    def update_fps(self, fps):
        """Update capture FPS"""
        self.capture_fps = fps
        
        if self.auto_capture:
            # Restart timer with new interval
            interval = int(1000 / self.capture_fps)
            self.capture_timer.start(interval)
    
    def toggle_auto_capture(self, enabled):
        """Toggle automatic capture"""
        self.auto_capture = enabled
        
        if enabled and self.is_isaac_detected:
            # Start auto capture
            interval = int(1000 / self.capture_fps)
            self.capture_timer.start(interval)
            self.status_label.setText(f"🔴 Live capture active ({self.capture_fps} FPS)")
        else:
            # Stop auto capture
            self.capture_timer.stop()
            self.status_label.setText("⏸️ Auto capture stopped")
    
    def manual_capture(self):
        """Manual screenshot capture"""
        if not self.is_isaac_detected:
            self.detect_isaac_window()
            return
        
        self.capture_screenshot()
    
    def auto_capture_screenshot(self):
        """Automatic screenshot capture"""
        if self.is_isaac_detected:
            self.capture_screenshot()
    
    def capture_screenshot(self):
        """Capture screenshot from Isaac Sim viewport region"""
        try:
            if WIN32_AVAILABLE and self.isaac_window_handle:
                screenshot = self._capture_viewport_win32()
            elif PYAUTOGUI_AVAILABLE and self.viewport_region:
                screenshot = self._capture_viewport_pyautogui()
            else:
                return
            
            if screenshot is not None:
                self.display_screenshot(screenshot)
                self.frame_count += 1
                
        except Exception as e:
            print(f"Screenshot capture failed: {e}")
            self.status_label.setText(f"Capture error: {e}")
    
    def _capture_viewport_win32(self):
        """Capture viewport using Win32 API"""
        try:
            if not self.viewport_region:
                return None
            
            # Get viewport region coordinates
            left, top, right, bottom = self.viewport_region
            width = right - left
            height = bottom - top
            
            if width <= 0 or height <= 0:
                return None
            
            # Get desktop device context
            desktop_dc = win32gui.GetDC(0)
            img_dc = win32ui.CreateDCFromHandle(desktop_dc)
            mem_dc = img_dc.CreateCompatibleDC()
            
            # Create bitmap
            screenshot = win32ui.CreateBitmap()
            screenshot.CreateCompatibleBitmap(img_dc, width, height)
            mem_dc.SelectObject(screenshot)
            
            # Copy viewport region
            mem_dc.BitBlt((0, 0), (width, height), img_dc, (left, top), win32con.SRCCOPY)
            
            # Convert to numpy array
            bmpinfo = screenshot.GetInfo()
            bmpstr = screenshot.GetBitmapBits(True)
            
            # Create array
            img_array = np.frombuffer(bmpstr, dtype=np.uint8).copy()
            
            if len(img_array) == 0:
                return None
            
            try:
                img_array = img_array.reshape((height, width, 4))  # BGRA format
                img_array = img_array[:, :, :3]  # Remove alpha channel
                img_array = np.ascontiguousarray(img_array[:, :, ::-1])  # BGR to RGB
            except ValueError:
                return None
            
            # Cleanup
            win32gui.DeleteObject(screenshot.GetHandle())
            mem_dc.DeleteDC()
            img_dc.DeleteDC()
            win32gui.ReleaseDC(0, desktop_dc)
            
            return img_array
            
        except Exception as e:
            print(f"Win32 viewport capture error: {e}")
            return None
    
    def _capture_viewport_pyautogui(self):
        """Capture viewport using PyAutoGUI"""
        try:
            if not self.viewport_region:
                return None
            
            left, top, right, bottom = self.viewport_region
            width = right - left
            height = bottom - top
            
            if width <= 0 or height <= 0:
                return None
            
            screenshot = pyautogui.screenshot(region=(left, top, width, height))
            
            # Convert PIL to numpy array
            img_array = np.array(screenshot)
            return img_array
            
        except Exception as e:
            print(f"PyAutoGUI viewport capture error: {e}")
            return None
    
    def display_screenshot(self, img_array):
        """Display screenshot in widget"""
        try:
            if img_array is None or img_array.size == 0:
                return
            
            height, width, channels = img_array.shape
            bytes_per_line = channels * width
            
            # Ensure array is contiguous
            if not img_array.flags['C_CONTIGUOUS']:
                img_array = np.ascontiguousarray(img_array)
            
            # Create QImage
            q_image = QImage(img_array.data, width, height, bytes_per_line, QImage.Format_RGB888)
            
            # Scale to fit widget
            widget_size = self.display_label.size()
            if widget_size.width() > 0 and widget_size.height() > 0:
                scaled_pixmap = QPixmap.fromImage(q_image).scaled(
                    widget_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                
                self.display_label.setPixmap(scaled_pixmap)
                self.last_screenshot = img_array
            
        except Exception as e:
            print(f"Display error: {e}")
    
    def update_fps_display(self):
        """Update FPS counter"""
        current_time = time.time()
        time_diff = current_time - self.last_fps_time
        
        if time_diff >= 1.0:
            fps = self.frame_count / time_diff
            self.fps_display.setText(f"FPS: {fps:.1f}")
            
            self.frame_count = 0
            self.last_fps_time = current_time
    
    def get_last_screenshot(self):
        """Get the last captured screenshot"""
        return self.last_screenshot