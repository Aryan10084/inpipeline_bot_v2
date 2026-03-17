"""
Test Isaac Sim Screenshot Viewer
Shows your exact 3D robot from Isaac Sim in a GUI widget
"""

import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton, QHBoxLayout, QLabel
from PySide6.QtCore import Qt

from ui.widgets.isaac_sim_viewer import IsaacSimViewer

class IsaacSimViewerTest(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Isaac Sim Live 3D Robot Viewer Test")
        self.setGeometry(100, 100, 800, 600)
        
        # Create main widget
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)
        
        # Instructions
        instructions = QLabel("""
🚀 Isaac Sim Live 3D Robot Viewer Test

Instructions:
1. Make sure Isaac Sim is running with your robot loaded
2. Click 'Find Isaac Sim' to detect the Isaac Sim window
3. Enable 'Auto Capture' to start live view
4. Move joints in Isaac Sim - see them update here in real-time!

This shows your EXACT 3D robot model from Isaac Sim.
        """)
        instructions.setStyleSheet("background-color: #f0f8ff; padding: 10px; border: 1px solid #ddd; border-radius: 5px;")
        layout.addWidget(instructions)
        
        # Isaac Sim viewer
        self.isaac_viewer = IsaacSimViewer()
        layout.addWidget(self.isaac_viewer)
        
        # Control buttons
        controls = QWidget()
        controls_layout = QHBoxLayout(controls)
        
        # FPS control
        fps_label = QLabel("Capture FPS:")
        controls_layout.addWidget(fps_label)
        
        fps_5_btn = QPushButton("5 FPS")
        fps_5_btn.clicked.connect(lambda: self.isaac_viewer.set_capture_fps(5))
        controls_layout.addWidget(fps_5_btn)
        
        fps_10_btn = QPushButton("10 FPS")
        fps_10_btn.clicked.connect(lambda: self.isaac_viewer.set_capture_fps(10))
        controls_layout.addWidget(fps_10_btn)
        
        fps_15_btn = QPushButton("15 FPS")
        fps_15_btn.clicked.connect(lambda: self.isaac_viewer.set_capture_fps(15))
        controls_layout.addWidget(fps_15_btn)
        
        controls_layout.addStretch()
        
        # Test info
        test_info = QLabel("Move robot joints in Isaac Sim to see live updates!")
        test_info.setStyleSheet("color: #666; font-style: italic;")
        controls_layout.addWidget(test_info)
        
        layout.addWidget(controls)

def main():
    app = QApplication(sys.argv)
    
    # Check if required packages are installed
    try:
        import pyautogui
        import PIL
        print("✅ Screenshot packages available")
    except ImportError as e:
        print(f"❌ Missing packages: {e}")
        print("Run: install_screenshot_packages.bat")
        print("Or manually: pip install pyautogui pillow pywin32")
    
    window = IsaacSimViewerTest()
    window.show()
    
    print("🚀 Isaac Sim Live 3D Robot Viewer Test")
    print("=" * 50)
    print("This will capture your EXACT robot from Isaac Sim!")
    print()
    print("Setup:")
    print("1. Make sure Isaac Sim is running")
    print("2. Your robot should be loaded and visible")
    print("3. Click 'Find Isaac Sim' in the app")
    print("4. Enable 'Auto Capture' for live view")
    print()
    print("Features:")
    print("- Real-time capture of Isaac Sim viewport")
    print("- Shows your exact 3D robot model")
    print("- Live joint movements")
    print("- Adjustable capture rate (5-15 FPS)")
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()