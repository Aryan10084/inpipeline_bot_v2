"""
Custom widget for displaying video feed
"""

from PySide6.QtWidgets import QLabel
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QImage, QPixmap
import numpy as np
import cv2


class VideoWidget(QLabel):
    """Widget for displaying video frames"""
    
    frame_updated = Signal()
    
    def __init__(self):
        super().__init__()
        self.setMinimumSize(640, 480)
        self.setAlignment(Qt.AlignCenter)
        self.setStyleSheet("background-color: black; border: 2px solid gray;")
        self.setText("No Video Feed")
        self.setScaledContents(False)
        
        self.current_frame = None
        self.fps_counter = 0
        self.last_fps_time = 0
    
    def update_frame(self, frame):
        """Update displayed frame
        
        Args:
            frame: numpy array (BGR format from OpenCV) or QImage
        """
        try:
            if isinstance(frame, np.ndarray):
                # Convert BGR to RGB
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                h, w, ch = rgb_frame.shape
                bytes_per_line = ch * w
                
                # Create QImage
                qt_image = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
            else:
                qt_image = frame
            
            # Scale to widget size while maintaining aspect ratio
            pixmap = QPixmap.fromImage(qt_image)
            scaled_pixmap = pixmap.scaled(
                self.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            
            self.setPixmap(scaled_pixmap)
            self.current_frame = frame
            self.frame_updated.emit()
            
        except Exception as e:
            print(f"Error updating video frame: {e}")
    
    def get_current_frame(self):
        """Get current frame as numpy array"""
        return self.current_frame
    
    def clear_frame(self):
        """Clear the video display"""
        self.clear()
        self.setText("No Video Feed")
        self.current_frame = None
