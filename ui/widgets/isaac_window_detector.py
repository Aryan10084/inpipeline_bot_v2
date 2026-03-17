"""
Isaac Sim Window Detection and Capture
Improved window detection and precise viewport capture
"""

import sys
import time
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QPushButton, QFrame, QCheckBox, QSpinBox, 
                               QSlider, QListWidget, QListWidgetItem)
from PySide6.QtCore import QTimer, Qt, Signal
from PySide6.QtGui import QPixmap, QImage
import numpy as np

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


class IsaacWindowDetector(QWidget):
    """Advanced Isaac Sim window detection and capture"""
    
    def __init__(self):
        super().__init__()
        self.setMinimumSize(500, 400)
        
        # Window detection
        self.detected_windows = []
        self.selected_window = None
        self.selected_window_handle = None
        
        # Capture settings
        self.auto_capture = False
        self.capture_fps = 10
        self.frame_count = 0
        self.last_fps_time = time.time()
        
        # Viewport region (as percentages of window)
        self.viewport_margins = {
            'top': 8,      # Menu bar
            'bottom': 3,   # Status bar  
            'left': 15,    # Side panels
            'right': 15    # Property panels
        }
        
        self.setup_ui()
        self.setup_timers()
        self.scan_for_windows()
    
    def setup_ui(self):
        """Setup the UI"""
        layout = QVBoxLayout(self)
        
        # Title
        title = QLabel("🔍 Isaac Sim Window Detection & Capture")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #2196F3; margin: 5px;")
        layout.addWidget(title)
        
        # Window detection section
        detection_frame = QFrame()
        detection_frame.setStyleSheet("border: 1px solid #ddd; padding: 10px; margin: 5px;")
        detection_layout = QVBoxLayout(detection_frame)
        
        # Detection controls
        detect_header = QHBoxLayout()
        detect_label = QLabel("Available Windows:")
        detect_label.setStyleSheet("font-weight: bold;")
        detect_header.addWidget(detect_label)
        
        detect_header.addStretch()
        
        scan_btn = QPushButton("🔄 Scan Windows")
        scan_btn.clicked.connect(self.scan_for_windows)
        detect_header.addWidget(scan_btn)
        
        detection_layout.addLayout(detect_header)
        
        # Window list
        self.window_list = QListWidget()
        self.window_list.itemClicked.connect(self.select_window)
        self.window_list.setMaximumHeight(120)
        detection_layout.addWidget(self.window_list)
        
        layout.addWidget(detection_frame)
        
        # Viewport adjustment section
        viewport_frame = QFrame()
        viewport_frame.setStyleSheet("border: 1px solid #ddd; padding: 10px; margin: 5px;")
        viewport_layout = QVBoxLayout(viewport_frame)
        
        viewport_title = QLabel("🎯 Viewport Region Adjustment")
        viewport_title.setStyleSheet("font-weight: bold;")
        viewport_layout.addWidget(viewport_title)
        
        # Margin sliders
        margins_layout = QHBoxLayout()
        
        for margin_name in ['top', 'left', 'right', 'bottom']:
            margin_group = QVBoxLayout()
            
            label = QLabel(f"{margin_name.title()}:")
            margin_group.addWidget(label)
            
            slider = QSlider(Qt.Horizontal)
            slider.setRange(0, 40)
            slider.setValue(self.viewport_margins[margin_name])
            slider.valueChanged.connect(lambda v, name=margin_name: self.update_margin(name, v))
            margin_group.addWidget(slider)
            
            value_label = QLabel(f"{self.viewport_margins[margin_name]}%")
            setattr(self, f"{margin_name}_label", value_label)
            margin_group.addWidget(value_label)
            
            margins_layout.addLayout(margin_group)
        
        viewport_layout.addLayout(margins_layout)
        layout.addWidget(viewport_frame)
        
        # Capture controls
        capture_frame = QFrame()
        capture_layout = QHBoxLayout(capture_frame)
        
        # FPS control
        fps_label = QLabel("FPS:")
        capture_layout.addWidget(fps_label)
        
        self.fps_spinbox = QSpinBox()
        self.fps_spinbox.setRange(1, 30)
        self.fps_spinbox.setValue(10)
        self.fps_spinbox.valueChanged.connect(self.update_fps)
        capture_layout.addWidget(self.fps_spinbox)
        
        capture_layout.addStretch()
        
        # Auto capture
        self.auto_checkbox = QCheckBox("Auto Capture")
        self.auto_checkbox.toggled.connect(self.toggle_auto_capture)
        capture_layout.addWidget(self.auto_checkbox)
        
        # Manual capture
        capture_btn = QPushButton("📸 Capture Now")
        capture_btn.clicked.connect(self.manual_capture)
        capture_layout.addWidget(capture_btn)
        
        layout.addWidget(capture_frame)
        
        # Display area
        self.display_label = QLabel()
        self.display_label.setStyleSheet("border: 2px solid #ddd; background-color: #f5f5f5;")
        self.display_label.setAlignment(Qt.AlignCenter)
        self.display_label.setText("Select an Isaac Sim window from the list above")
        self.display_label.setMinimumHeight(200)
        layout.addWidget(self.display_label)
        
        # Status bar
        status_frame = QFrame()
        status_layout = QHBoxLayout(status_frame)
        
        self.status_label = QLabel("Ready - scan for windows")
        status_layout.addWidget(self.status_label)
        
        status_layout.addStretch()
        
        self.fps_display = QLabel("FPS: 0")
        status_layout.addWidget(self.fps_display)
        
        layout.addWidget(status_frame)
    
    def setup_timers(self):
        """Setup capture and FPS timers"""
        self.capture_timer = QTimer()
        self.capture_timer.timeout.connect(self.auto_capture_screenshot)
        
        self.fps_timer = QTimer()
        self.fps_timer.timeout.connect(self.update_fps_display)
        self.fps_timer.start(1000)
    
    def scan_for_windows(self):
        """Scan for all visible windows"""
        self.window_list.clear()
        self.detected_windows = []
        
        if not WIN32_AVAILABLE:
            self.status_label.setText("❌ Win32 API not available - install pywin32")
            return
        
        try:
            def enum_windows_callback(hwnd, windows):
                if win32gui.IsWindowVisible(hwnd):
                    try:
                        window_title = win32gui.GetWindowText(hwnd)
                        if window_title.strip():  # Only windows with titles
                            rect = win32gui.GetWindowRect(hwnd)
                            width = rect[2] - rect[0]
                            height = rect[3] - rect[1]
                            
                            # Only include reasonably sized windows
                            if width > 200 and height > 200:
                                windows.append({
                                    'handle': hwnd,
                                    'title': window_title,
                                    'rect': rect,
                                    'size': f"{width}x{height}"
                                })
                    except:
                        pass
                return True
            
            windows = []
            win32gui.EnumWindows(enum_windows_callback, windows)
            
            # Sort windows - Isaac Sim related first
            isaac_windows = []
            other_windows = []
            
            for window in windows:
                title_lower = window['title'].lower()
                if any(keyword in title_lower for keyword in ['isaac', 'sim', 'omniverse', 'nvidia']):
                    isaac_windows.append(window)
                else:
                    other_windows.append(window)
            
            # Add to list
            self.detected_windows = isaac_windows + other_windows
            
            for i, window in enumerate(self.detected_windows):
                item_text = f"{window['title']} ({window['size']})"
                if any(keyword in window['title'].lower() for keyword in ['isaac', 'sim', 'omniverse']):
                    item_text = f"🎯 {item_text}"
                
                item = QListWidgetItem(item_text)
                item.setData(Qt.UserRole, i)  # Store window index
                self.window_list.addItem(item)
            
            self.status_label.setText(f"Found {len(self.detected_windows)} windows")
            
            # Auto-select first Isaac Sim window if found
            if isaac_windows:
                self.window_list.setCurrentRow(0)
                self.select_window(self.window_list.item(0))
            
        except Exception as e:
            self.status_label.setText(f"Window scan failed: {e}")
    
    def select_window(self, item):
        """Select a window for capture"""
        if not item:
            return
        
        window_index = item.data(Qt.UserRole)
        if window_index < len(self.detected_windows):
            self.selected_window = self.detected_windows[window_index]
            self.selected_window_handle = self.selected_window['handle']
            
            title = self.selected_window['title']
            size = self.selected_window['size']
            
            self.status_label.setText(f"✅ Selected: {title} ({size})")
            self.display_label.setText(f"Window selected: {title}\nClick 'Capture Now' to test")
    
    def update_margin(self, margin_name, value):
        """Update viewport margin"""
        self.viewport_margins[margin_name] = value
        
        # Update label
        label = getattr(self, f"{margin_name}_label")
        label.setText(f"{value}%")
    
    def update_fps(self, fps):
        """Update capture FPS"""
        self.capture_fps = fps
        
        if self.auto_capture:
            interval = int(1000 / self.capture_fps)
            self.capture_timer.start(interval)
    
    def toggle_auto_capture(self, enabled):
        """Toggle automatic capture"""
        if not self.selected_window_handle:
            self.auto_checkbox.setChecked(False)
            self.status_label.setText("❌ No window selected")
            return
        
        self.auto_capture = enabled
        
        if enabled:
            interval = int(1000 / self.capture_fps)
            self.capture_timer.start(interval)
            self.status_label.setText(f"🔴 Capturing at {self.capture_fps} FPS")
        else:
            self.capture_timer.stop()
            self.status_label.setText("⏸️ Capture stopped")
    
    def manual_capture(self):
        """Manual capture"""
        if not self.selected_window_handle:
            self.status_label.setText("❌ No window selected")
            return
        
        self.capture_screenshot()
    
    def auto_capture_screenshot(self):
        """Auto capture timer callback"""
        self.capture_screenshot()
    
    def capture_screenshot(self):
        """Capture screenshot from selected window"""
        if not self.selected_window_handle or not WIN32_AVAILABLE:
            return
        
        try:
            # Check if window still exists
            if not win32gui.IsWindow(self.selected_window_handle):
                self.status_label.setText("❌ Window no longer exists - rescan")
                return
            
            # Get current window rect
            rect = win32gui.GetWindowRect(self.selected_window_handle)
            left, top, right, bottom = rect
            width = right - left
            height = bottom - top
            
            if width <= 0 or height <= 0:
                return
            
            # Calculate viewport region
            top_margin = int(height * self.viewport_margins['top'] / 100)
            bottom_margin = int(height * self.viewport_margins['bottom'] / 100)
            left_margin = int(width * self.viewport_margins['left'] / 100)
            right_margin = int(width * self.viewport_margins['right'] / 100)
            
            # Viewport coordinates
            viewport_left = left + left_margin
            viewport_top = top + top_margin
            viewport_width = width - left_margin - right_margin
            viewport_height = height - top_margin - bottom_margin
            
            if viewport_width <= 0 or viewport_height <= 0:
                return
            
            # Capture viewport region
            screenshot = self._capture_region(viewport_left, viewport_top, viewport_width, viewport_height)
            
            if screenshot is not None:
                self.display_screenshot(screenshot)
                self.frame_count += 1
            
        except Exception as e:
            print(f"Capture error: {e}")
            self.status_label.setText(f"Capture error: {e}")
    
    def _capture_region(self, x, y, width, height):
        """Capture specific screen region"""
        try:
            # Get desktop device context
            desktop_dc = win32gui.GetDC(0)
            img_dc = win32ui.CreateDCFromHandle(desktop_dc)
            mem_dc = img_dc.CreateCompatibleDC()
            
            # Create bitmap
            screenshot = win32ui.CreateBitmap()
            screenshot.CreateCompatibleBitmap(img_dc, width, height)
            mem_dc.SelectObject(screenshot)
            
            # Copy screen region
            mem_dc.BitBlt((0, 0), (width, height), img_dc, (x, y), win32con.SRCCOPY)
            
            # Convert to numpy array
            bmpinfo = screenshot.GetInfo()
            bmpstr = screenshot.GetBitmapBits(True)
            
            img_array = np.frombuffer(bmpstr, dtype=np.uint8).copy()
            
            if len(img_array) == 0:
                return None
            
            # Reshape and convert color format
            img_array = img_array.reshape((height, width, 4))  # BGRA
            img_array = img_array[:, :, :3]  # Remove alpha
            img_array = np.ascontiguousarray(img_array[:, :, ::-1])  # BGR to RGB
            
            # Cleanup
            win32gui.DeleteObject(screenshot.GetHandle())
            mem_dc.DeleteDC()
            img_dc.DeleteDC()
            win32gui.ReleaseDC(0, desktop_dc)
            
            return img_array
            
        except Exception as e:
            print(f"Region capture error: {e}")
            return None
    
    def display_screenshot(self, img_array):
        """Display captured screenshot"""
        try:
            if img_array is None or img_array.size == 0:
                return
            
            height, width, channels = img_array.shape
            bytes_per_line = channels * width
            
            # Ensure contiguous array
            if not img_array.flags['C_CONTIGUOUS']:
                img_array = np.ascontiguousarray(img_array)
            
            # Create QImage
            q_image = QImage(img_array.data, width, height, bytes_per_line, QImage.Format_RGB888)
            
            # Scale to fit display
            widget_size = self.display_label.size()
            if widget_size.width() > 0 and widget_size.height() > 0:
                scaled_pixmap = QPixmap.fromImage(q_image).scaled(
                    widget_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                
                self.display_label.setPixmap(scaled_pixmap)
            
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
        """Get last captured screenshot"""
        # This would need to be implemented to store the last screenshot
        return None