#!/usr/bin/env python3
"""
Test Isaac Sim Viewport Capture System
Tests both internal API and fallback viewport capture methods
"""

import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget
from ui.widgets.isaac_sim_viewer import IsaacSimViewer

class TestWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Isaac Sim Viewport Capture Test")
        self.setGeometry(100, 100, 800, 600)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create layout
        layout = QVBoxLayout(central_widget)
        
        # Add Isaac Sim viewer
        self.isaac_viewer = IsaacSimViewer()
        layout.addWidget(self.isaac_viewer)

def main():
    app = QApplication(sys.argv)
    
    # Create and show test window
    window = TestWindow()
    window.show()
    
    print("Isaac Sim Viewport Capture Test")
    print("================================")
    print("1. Make sure Isaac Sim is running")
    print("2. Try the 'Internal API' tab first (most accurate)")
    print("3. If that doesn't work, try 'Viewport Region' tab")
    print("4. Adjust viewport margins in the Viewport Region tab if needed")
    print("")
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()