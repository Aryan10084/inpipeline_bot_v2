from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel

class IsaacPositionCapture(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        label = QLabel("Isaac Position Capture")
        layout.addWidget(label)
    
    def get_last_screenshot(self):
        return None