"""
Isaac Sim Viewer Widget - Removed
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout
from PySide6.QtCore import Qt


class IsaacSimViewer(QWidget):
    """Empty widget - Isaac Sim capture removed"""
    
    def __init__(self):
        super().__init__()
        self.setMinimumSize(400, 300)
        self.setup_ui()
    
    def setup_ui(self):
        """Setup empty UI"""
        layout = QVBoxLayout(self)
        layout.addStretch()
    
    def get_last_screenshot(self):
        """Get the last captured screenshot - always None"""
        return None
    
    def get_current_capture_method(self):
        """Get the currently active capture method - always None"""
        return "removed"