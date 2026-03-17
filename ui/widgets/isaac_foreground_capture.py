"""
Isaac Sim Foreground Capture
Simple solution: Bring Isaac Sim to front, capture, restore previous window
"""

import sys
import time
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QPushButton, QFrame, QCheckBox, QSpinBox, QComboBox)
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


class IsaacForegroundCapture(QWidget):
    """Simple Isaac Sim capture by bringing window to foreground"""
    
    def __init__(self):
        super().__init__()
        self.setMinimumSize(400, 300)
        
        # Window detection
        self.isaac_windows = []
        self.selected_window_handle = None
        self.selected_window_title = ""
        
        # Capture settings
        self.auto_capture = False
        self.capture_fps = 2  # Very low FPS to minimize flickering
        self.frame_count = 0
        self.last_fps_time = time.time()
        self.last_screenshot = None
        
        # Smart switching
        self.gui_window_handle = None
        self.last_switch_time = 0
        self.min_switch_interval = 0.5  # Minimum 500ms between switches
        
        self.setup_ui()
        self.setup_timers()
        self.find_isaac_windows()
    
    def setup_ui(self):
        """Setup the UI"""
        layout = QVBoxLayout(self)
        
        # Title
        title = QLabel("🚀 Isaac Sim Foreground Capture")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #4CAF50; margin: 5px;")
        layout.addWidget(title)
        
        # Info
        info_label = QLabel("Quick window switching - minimal flickering, keeps GUI in front!")
        info_label.setStyleSheet("color: #666; font-style: italic; margin: 5px;")
        layout.addWidget(info_label)
        
        # Window selection
        window_frame = QFrame()
        window_frame.setStyleSheet("border: 1px solid #ddd; padding: 10px; margin: 5px;")
        window_layout = QVBoxLayout(window_frame)
        
        # Window dropdown
        select_layout = QHBoxLayout()
        
        select_label = QLabel("Isaac Sim Window:")
        select_layout.addWidget(select_label)
        
        self.window_combo = QComboBox()
        self.window_combo.currentTextChanged.connect(self.select_window)
        select_layout.addWidget(self.window_combo)
        
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.find_isaac_windows)
        select_layout.addWidget(refresh_btn)
        
        window_layout.addLayout(select_layout)
        layout.addWidget(window_frame)
        
        # Capture controls
        controls_frame = QFrame()
        controls_layout = QHBoxLayout(controls_frame)
        
        # FPS control
        fps_label = QLabel("FPS:")
        controls_layout.addWidget(fps_label)
        
        self.fps_spinbox = QSpinBox()
        self.fps_spinbox.setRange(1, 3)  # Max 3 FPS to reduce flickering
        self.fps_spinbox.setValue(2)
        self.fps_spinbox.valueChanged.connect(self.update_fps)
        controls_layout.addWidget(self.fps_spinbox)
        
        controls_layout.addStretch()
        
        # Auto capture
        self.auto_checkbox = QCheckBox("Live Capture")
        self.auto_checkbox.toggled.connect(self.toggle_auto_capture)
        controls_layout.addWidget(self.auto_checkbox)
        
        # Manual capture
        capture_btn = QPushButton("📸 Capture")
        capture_btn.clicked.connect(self.manual_capture)
        controls_layout.addWidget(capture_btn)
        
        layout.addWidget(controls_frame)
        
        # Display area
        self.display_label = QLabel()
        self.display_label.setStyleSheet("border: 2px solid #ddd; background-color: #f5f5f5;")
        self.display_label.setAlignment(Qt.AlignCenter)
        self.display_label.setText("Select Isaac Sim window and click Capture")
        self.display_label.setMinimumHeight(250)
        layout.addWidget(self.display_label)
        
        # Status bar
        status_frame = QFrame()
        status_layout = QHBoxLayout(status_frame)
        
        self.status_label = QLabel("Ready")
        status_layout.addWidget(self.status_label)
        
        status_layout.addStretch()
        
        self.fps_display = QLabel("FPS: 0")
        status_layout.addWidget(self.fps_display)
        
        layout.addWidget(status_frame)
    
    def setup_timers(self):
        """Setup timers"""
        self.capture_timer = QTimer()
        self.capture_timer.timeout.connect(self.auto_capture_screenshot)
        
        self.fps_timer = QTimer()
        self.fps_timer.timeout.connect(self.update_fps_display)
        self.fps_timer.start(1000)
    
    def find_isaac_windows(self):
        """Find Isaac Sim windows"""
        self.window_combo.clear()
        self.isaac_windows = []
        
        if not WIN32_AVAILABLE:
            self.status_label.setText("❌ pywin32 not available")
            return
        
        try:
            def enum_callback(hwnd, windows):
                if win32gui.IsWindow(hwnd):
                    try:
                        title = win32gui.GetWindowText(hwnd)
                        if title and any(keyword in title.lower() for keyword in ['isaac', 'sim', 'omniverse']):
                            rect = win32gui.GetWindowRect(hwnd)
                            width = rect[2] - rect[0]
                            height = rect[3] - rect[1]
                            
                            if width > 300 and height > 200:
                                is_visible = win32gui.IsWindowVisible(hwnd)
                                is_minimized = win32gui.IsIconic(hwnd)
                                
                                status = ""
                                if is_minimized:
                                    status = " [Minimized]"
                                elif not is_visible:
                                    status = " [Hidden]"
                                elif win32gui.GetForegroundWindow() != hwnd:
                                    status = " [Background]"
                                else:
                                    status = " [Foreground]"
                                
                                windows.append({
                                    'handle': hwnd,
                                    'title': title,
                                    'rect': rect,
                                    'size': f"{width}x{height}",
                                    'status': status
                                })
                    except:
                        pass
                return True
            
            windows = []
            win32gui.EnumWindows(enum_callback, windows)
            
            self.isaac_windows = windows
            
            # Populate dropdown
            for window in windows:
                display_text = f"{window['title']} ({window['size']}){window['status']}"
                self.window_combo.addItem(display_text)
            
            if windows:
                self.status_label.setText(f"Found {len(windows)} Isaac Sim windows")
                self.select_window(self.window_combo.currentText())
            else:
                self.status_label.setText("No Isaac Sim windows found")
                
        except Exception as e:
            self.status_label.setText(f"Error finding windows: {e}")
    
    def select_window(self, window_text):
        """Select window for capture"""
        if not window_text or not self.isaac_windows:
            return
        
        current_index = self.window_combo.currentIndex()
        if 0 <= current_index < len(self.isaac_windows):
            selected = self.isaac_windows[current_index]
            self.selected_window_handle = selected['handle']
            self.selected_window_title = selected['title']
            
            self.status_label.setText(f"✅ Selected: {selected['title']}")
            self.display_label.setText(f"Window: {selected['title']}\nSize: {selected['size']}\nStatus: {selected['status'].strip('[]')}\nClick 'Capture' to test")
    
    def update_fps(self, fps):
        """Update FPS"""
        self.capture_fps = fps
        if self.auto_capture:
            interval = int(1000 / fps)
            self.capture_timer.start(interval)
    
    def toggle_auto_capture(self, enabled):
        """Toggle auto capture"""
        if not self.selected_window_handle:
            self.auto_checkbox.setChecked(False)
            self.status_label.setText("❌ No window selected")
            return
        
        self.auto_capture = enabled
        
        if enabled:
            # Store our GUI window handle
            self.gui_window_handle = win32gui.GetForegroundWindow()
            
            interval = int(1000 / self.capture_fps)
            self.capture_timer.start(interval)
            self.status_label.setText(f"🔴 Live capture: {self.capture_fps} FPS (minimal switching)")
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
        """Auto capture callback"""
        self.capture_screenshot()
    
    def capture_screenshot(self):
        """Capture Isaac Sim with smart window switching"""
        if not self.selected_window_handle:
            return
        
        try:
            # Check if window still exists
            if not win32gui.IsWindow(self.selected_window_handle):
                self.status_label.setText("❌ Window closed - refresh list")
                return
            
            # Throttle switching to reduce flickering
            current_time = time.time()
            if current_time - self.last_switch_time < self.min_switch_interval:
                return  # Skip this capture to reduce flickering
            
            self.last_switch_time = current_time
            
            # Store current foreground window (should be our GUI)
            current_fg = win32gui.GetForegroundWindow()
            if not self.gui_window_handle:
                self.gui_window_handle = current_fg
            
            try:
                # Quick restore if minimized
                if win32gui.IsIconic(self.selected_window_handle):
                    win32gui.ShowWindow(self.selected_window_handle, win32con.SW_RESTORE)
                    time.sleep(0.05)  # Minimal wait
                
                # Quick switch to Isaac Sim
                win32gui.SetForegroundWindow(self.selected_window_handle)
                time.sleep(0.03)  # Very brief wait - just enough for switch
                
                # Quick capture
                if PYAUTOGUI_AVAILABLE:
                    rect = win32gui.GetWindowRect(self.selected_window_handle)
                    left, top, right, bottom = rect
                    width = right - left
                    height = bottom - top
                    
                    # Fast screenshot
                    screenshot = pyautogui.screenshot(region=(left, top, width, height))
                    img_array = np.array(screenshot)
                    
                    if img_array is not None and img_array.size > 0:
                        self.display_screenshot(img_array)
                        self.frame_count += 1
                        self.last_screenshot = img_array
                
                else:
                    self.status_label.setText("❌ pyautogui not available")
                
            finally:
                # Always restore GUI to front immediately
                if self.gui_window_handle and win32gui.IsWindow(self.gui_window_handle):
                    try:
                        win32gui.SetForegroundWindow(self.gui_window_handle)
                    except:
                        # Fallback to any GUI window
                        if current_fg and win32gui.IsWindow(current_fg):
                            try:
                                win32gui.SetForegroundWindow(current_fg)
                            except:
                                pass
                
        except Exception as e:
            print(f"Capture error: {e}")
            self.status_label.setText(f"Capture error: {str(e)[:50]}")
    
    def display_screenshot(self, img_array):
        """Display screenshot"""
        try:
            if img_array is None or img_array.size == 0:
                return
            
            height, width, channels = img_array.shape
            bytes_per_line = channels * width
            
            # Ensure contiguous
            if not img_array.flags['C_CONTIGUOUS']:
                img_array = np.ascontiguousarray(img_array)
            
            # Create QImage
            q_image = QImage(img_array.data, width, height, bytes_per_line, QImage.Format_RGB888)
            
            # Scale to fit
            widget_size = self.display_label.size()
            if widget_size.width() > 0 and widget_size.height() > 0:
                scaled_pixmap = QPixmap.fromImage(q_image).scaled(
                    widget_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                
                self.display_label.setPixmap(scaled_pixmap)
            
        except Exception as e:
            print(f"Display error: {e}")
    
    def update_fps_display(self):
        """Update FPS display"""
        current_time = time.time()
        time_diff = current_time - self.last_fps_time
        
        if time_diff >= 1.0:
            fps = self.frame_count / time_diff
            self.fps_display.setText(f"FPS: {fps:.1f}")
            
            self.frame_count = 0
            self.last_fps_time = current_time
    
    def get_last_screenshot(self):
        """Get last screenshot"""
        return self.last_screenshot