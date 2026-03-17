"""
Isaac Sim File Monitor
Monitors a folder for Isaac Sim screenshots - NO window capture needed!
"""

import os
import time
from pathlib import Path
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QPushButton, QFrame, QCheckBox, QSpinBox, QLineEdit)
from PySide6.QtCore import QTimer, Qt, QFileSystemWatcher
from PySide6.QtGui import QPixmap, QImage
import numpy as np


class IsaacFileMonitor(QWidget):
    """Monitor folder for Isaac Sim screenshots - BEST approach!"""
    
    def __init__(self):
        super().__init__()
        self.setMinimumSize(400, 300)
        
        # File monitoring
        self.screenshot_folder = "isaac_screenshots"
        self.file_watcher = QFileSystemWatcher()
        self.last_screenshot = None
        self.frame_count = 0
        self.last_fps_time = time.time()
        
        # Create screenshots folder
        os.makedirs(self.screenshot_folder, exist_ok=True)
        
        self.setup_ui()
        self.setup_file_monitoring()
    
    def setup_ui(self):
        """Setup the UI"""
        layout = QVBoxLayout(self)
        
        # Title
        title = QLabel("📁 Isaac Sim File Monitor")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #FF5722; margin: 5px;")
        layout.addWidget(title)
        
        # Info
        info_label = QLabel("Monitors folder for Isaac Sim screenshots - NO window capture!")
        info_label.setStyleSheet("color: #4CAF50; font-weight: bold; margin: 5px;")
        layout.addWidget(info_label)
        
        # Folder settings
        folder_frame = QFrame()
        folder_frame.setStyleSheet("border: 1px solid #ddd; padding: 10px; margin: 5px;")
        folder_layout = QVBoxLayout(folder_frame)
        
        # Folder path
        path_layout = QHBoxLayout()
        
        path_label = QLabel("Screenshots Folder:")
        path_layout.addWidget(path_label)
        
        self.folder_input = QLineEdit(self.screenshot_folder)
        self.folder_input.textChanged.connect(self.change_folder)
        path_layout.addWidget(self.folder_input)
        
        browse_btn = QPushButton("📂 Browse")
        browse_btn.clicked.connect(self.browse_folder)
        path_layout.addWidget(browse_btn)
        
        folder_layout.addLayout(path_layout)
        
        # Instructions
        instructions = QLabel(
            "Instructions:\n"
            "1. In Isaac Sim, run: isaac_screenshot_service.py\n"
            "2. Or manually save screenshots to this folder\n"
            "3. This widget will automatically display new screenshots!"
        )
        instructions.setStyleSheet("color: #666; margin: 5px; font-size: 11px;")
        folder_layout.addWidget(instructions)
        
        layout.addWidget(folder_frame)
        
        # Controls
        controls_frame = QFrame()
        controls_layout = QHBoxLayout(controls_frame)
        
        # Auto-refresh
        self.auto_refresh_cb = QCheckBox("Auto Refresh")
        self.auto_refresh_cb.setChecked(True)
        controls_layout.addWidget(self.auto_refresh_cb)
        
        # Manual refresh
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.manual_refresh)
        controls_layout.addWidget(refresh_btn)
        
        # Clear folder
        clear_btn = QPushButton("🗑️ Clear Folder")
        clear_btn.clicked.connect(self.clear_folder)
        controls_layout.addWidget(clear_btn)
        
        controls_layout.addStretch()
        
        layout.addWidget(controls_frame)
        
        # Display area
        self.display_label = QLabel()
        self.display_label.setStyleSheet("border: 2px solid #ddd; background-color: #f5f5f5;")
        self.display_label.setAlignment(Qt.AlignCenter)
        self.display_label.setText(f"Monitoring: {self.screenshot_folder}\nWaiting for Isaac Sim screenshots...")
        self.display_label.setMinimumHeight(250)
        layout.addWidget(self.display_label)
        
        # Status bar
        status_frame = QFrame()
        status_layout = QHBoxLayout(status_frame)
        
        self.status_label = QLabel("Ready - monitoring folder")
        status_layout.addWidget(self.status_label)
        
        status_layout.addStretch()
        
        self.fps_display = QLabel("FPS: 0")
        status_layout.addWidget(self.fps_display)
        
        self.file_count_label = QLabel("Files: 0")
        status_layout.addWidget(self.file_count_label)
        
        layout.addWidget(status_frame)
        
        # FPS timer
        self.fps_timer = QTimer()
        self.fps_timer.timeout.connect(self.update_fps_display)
        self.fps_timer.start(1000)
    
    def setup_file_monitoring(self):
        """Setup file system monitoring"""
        # Watch the screenshots folder
        self.file_watcher.addPath(self.screenshot_folder)
        self.file_watcher.directoryChanged.connect(self.on_folder_changed)
        
        # Also check for existing files
        self.check_for_latest_screenshot()
    
    def change_folder(self, new_folder):
        """Change the monitored folder"""
        if os.path.exists(new_folder):
            # Remove old path
            if self.screenshot_folder in self.file_watcher.directories():
                self.file_watcher.removePath(self.screenshot_folder)
            
            # Add new path
            self.screenshot_folder = new_folder
            self.file_watcher.addPath(self.screenshot_folder)
            
            self.status_label.setText(f"Monitoring: {self.screenshot_folder}")
            self.check_for_latest_screenshot()
    
    def browse_folder(self):
        """Browse for screenshots folder"""
        from PySide6.QtWidgets import QFileDialog
        
        folder = QFileDialog.getExistingDirectory(self, "Select Screenshots Folder", self.screenshot_folder)
        if folder:
            self.folder_input.setText(folder)
            self.change_folder(folder)
    
    def on_folder_changed(self, path):
        """Handle folder changes"""
        if self.auto_refresh_cb.isChecked():
            # Small delay to ensure file is fully written
            QTimer.singleShot(100, self.check_for_latest_screenshot)
    
    def manual_refresh(self):
        """Manual refresh"""
        self.check_for_latest_screenshot()
    
    def check_for_latest_screenshot(self):
        """Check for the latest screenshot in folder"""
        try:
            if not os.path.exists(self.screenshot_folder):
                self.status_label.setText("Folder not found")
                return
            
            # Get all image files
            image_files = []
            for ext in ['*.png', '*.jpg', '*.jpeg', '*.bmp']:
                image_files.extend(Path(self.screenshot_folder).glob(ext))
            
            if not image_files:
                self.status_label.setText("No screenshots found")
                self.file_count_label.setText("Files: 0")
                return
            
            # Sort by modification time (newest first)
            image_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            latest_file = image_files[0]
            
            # Update file count
            self.file_count_label.setText(f"Files: {len(image_files)}")
            
            # Load and display latest screenshot
            self.load_screenshot(str(latest_file))
            
            # Update status
            file_time = time.ctime(latest_file.stat().st_mtime)
            self.status_label.setText(f"Latest: {latest_file.name} ({file_time})")
            
        except Exception as e:
            self.status_label.setText(f"Error: {e}")
    
    def load_screenshot(self, filepath):
        """Load and display screenshot"""
        try:
            # Load image
            pixmap = QPixmap(filepath)
            
            if not pixmap.isNull():
                # Scale to fit display
                widget_size = self.display_label.size()
                if widget_size.width() > 0 and widget_size.height() > 0:
                    scaled_pixmap = pixmap.scaled(
                        widget_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                    
                    self.display_label.setPixmap(scaled_pixmap)
                    self.frame_count += 1
                    
                    # Store for external access
                    self.last_screenshot = filepath
            
        except Exception as e:
            print(f"Error loading screenshot: {e}")
    
    def clear_folder(self):
        """Clear screenshots folder"""
        try:
            for file in Path(self.screenshot_folder).glob("*"):
                if file.is_file():
                    file.unlink()
            
            self.status_label.setText("Folder cleared")
            self.file_count_label.setText("Files: 0")
            self.display_label.clear()
            self.display_label.setText(f"Monitoring: {self.screenshot_folder}\nWaiting for Isaac Sim screenshots...")
            
        except Exception as e:
            self.status_label.setText(f"Clear error: {e}")
    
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
        """Get path to last screenshot"""
        return self.last_screenshot