"""
Video frame decoding and processing
"""

import cv2
import numpy as np
from io import BytesIO
from PIL import Image


class VideoDecoder:
    """Decode video frames from various formats"""
    
    def __init__(self):
        self.frame_count = 0
    
    def decode_mjpeg(self, jpeg_bytes: bytes) -> np.ndarray:
        """Decode MJPEG frame
        
        Args:
            jpeg_bytes: JPEG compressed frame bytes
            
        Returns:
            Decoded frame as numpy array (BGR format)
        """
        try:
            # Decode JPEG
            nparr = np.frombuffer(jpeg_bytes, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if frame is not None:
                self.frame_count += 1
                return frame
            else:
                raise ValueError("Failed to decode JPEG frame")
        
        except Exception as e:
            print(f"Error decoding MJPEG frame: {e}")
            return self._create_error_frame()
    
    def decode_raw(self, raw_bytes: bytes, width: int, height: int) -> np.ndarray:
        """Decode raw RGB frame
        
        Args:
            raw_bytes: Raw RGB bytes
            width: Frame width
            height: Frame height
            
        Returns:
            Decoded frame as numpy array (BGR format)
        """
        try:
            # Convert raw bytes to numpy array
            frame = np.frombuffer(raw_bytes, dtype=np.uint8)
            frame = frame.reshape((height, width, 3))
            
            # Convert RGB to BGR for OpenCV
            frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            
            self.frame_count += 1
            return frame
        
        except Exception as e:
            print(f"Error decoding raw frame: {e}")
            return self._create_error_frame()
    
    def decode_h264(self, h264_bytes: bytes) -> np.ndarray:
        """Decode H.264 frame (placeholder)
        
        Args:
            h264_bytes: H.264 compressed frame
            
        Returns:
            Decoded frame as numpy array (BGR format)
        """
        # TODO: Implement H.264 decoding if needed
        # This would require additional libraries like PyAV
        print("H.264 decoding not implemented")
        return self._create_error_frame()
    
    def _create_error_frame(self) -> np.ndarray:
        """Create error placeholder frame"""
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(frame, "DECODING ERROR", (200, 240),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        return frame
    
    def get_frame_count(self) -> int:
        """Get total decoded frame count"""
        return self.frame_count
    
    def reset(self):
        """Reset decoder state"""
        self.frame_count = 0


class FrameProcessor:
    """Process and enhance video frames"""
    
    def __init__(self):
        pass
    
    def add_overlay(self, frame: np.ndarray, text: str, position=(10, 30)) -> np.ndarray:
        """Add text overlay to frame
        
        Args:
            frame: Input frame
            text: Text to overlay
            position: Text position (x, y)
            
        Returns:
            Frame with overlay
        """
        frame_copy = frame.copy()
        cv2.putText(frame_copy, text, position,
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        return frame_copy
    
    def add_crosshair(self, frame: np.ndarray) -> np.ndarray:
        """Add crosshair to frame center
        
        Args:
            frame: Input frame
            
        Returns:
            Frame with crosshair
        """
        frame_copy = frame.copy()
        h, w = frame.shape[:2]
        center_x, center_y = w // 2, h // 2
        
        # Draw crosshair
        cv2.line(frame_copy, (center_x - 20, center_y), (center_x + 20, center_y),
                (0, 255, 0), 2)
        cv2.line(frame_copy, (center_x, center_y - 20), (center_x, center_y + 20),
                (0, 255, 0), 2)
        
        return frame_copy
    
    def enhance_contrast(self, frame: np.ndarray) -> np.ndarray:
        """Enhance frame contrast
        
        Args:
            frame: Input frame
            
        Returns:
            Enhanced frame
        """
        # Convert to LAB color space
        lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        # Apply CLAHE to L channel
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l = clahe.apply(l)
        
        # Merge and convert back
        enhanced = cv2.merge([l, a, b])
        enhanced = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
        
        return enhanced
    
    def resize_frame(self, frame: np.ndarray, width: int, height: int) -> np.ndarray:
        """Resize frame
        
        Args:
            frame: Input frame
            width: Target width
            height: Target height
            
        Returns:
            Resized frame
        """
        return cv2.resize(frame, (width, height), interpolation=cv2.INTER_LINEAR)
