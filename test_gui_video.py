#!/usr/bin/env python3
"""
Quick GUI video test - Check if video is reaching the GUI
"""

import sys
import json
from pathlib import Path
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer

def test_gui_video():
    """Test GUI video connection"""
    
    # Load config
    config_path = Path("config/settings.json")
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    print(f"🎥 Testing GUI video connection to {config['pi_ip']}:{config['pi_port']}")
    
    # Create Qt application
    app = QApplication(sys.argv)
    
    try:
        # Import and create main components
        from ui.main_window import MainWindow
        from networking.production_ws_client import ProductionWebSocketClient
        
        # Create WebSocket client
        ws_client = ProductionWebSocketClient(config)
        
        # Connect video signal to test function
        frame_count = 0
        
        def on_video_frame(frame):
            nonlocal frame_count
            frame_count += 1
            print(f"✅ GUI received video frame {frame_count}: {frame.shape}")
            
            if frame_count >= 5:
                print("🎉 GUI video test successful!")
                app.quit()
        
        ws_client.video_frame_received.connect(on_video_frame)
        
        # Connect WebSocket
        ws_client.connect_to_server()
        print("📡 WebSocket client started...")
        
        # Set timeout
        def timeout():
            if frame_count == 0:
                print("❌ No video frames received in GUI")
            else:
                print(f"⚠️ Only {frame_count} frames received")
            app.quit()
        
        QTimer.singleShot(10000, timeout)  # 10 second timeout
        
        # Run event loop
        app.exec()
        
        return frame_count > 0
        
    except Exception as e:
        print(f"❌ GUI video test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_gui_video()
    sys.exit(0 if success else 1)