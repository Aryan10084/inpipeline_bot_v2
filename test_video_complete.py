#!/usr/bin/env python3
"""
Complete video system test - Tests video stream and capture
"""

import json
import requests
import websocket
import threading
import time
import base64
import cv2
import numpy as np

def load_config():
    with open('config/settings.json', 'r') as f:
        return json.load(f)

def test_video_stream():
    """Test video WebSocket stream"""
    config = load_config()
    ws_url = f"ws://{config['pi_ip']}:{config['pi_port']}/ws/video"
    
    print(f"📺 Testing video stream at {ws_url}")
    
    frames_received = 0
    
    def on_message(ws, message):
        nonlocal frames_received
        try:
            data = json.loads(message)
            if data.get('type') == 'video_frame':
                frames_received += 1
                
                # Decode and verify frame
                image_data = base64.b64decode(data['image'])
                nparr = np.frombuffer(image_data, np.uint8)
                frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                
                if frame is not None:
                    print(f"✅ Frame {frames_received}: {frame.shape} - {data.get('format')}")
                    
                    # Save first frame as test
                    if frames_received == 1:
                        cv2.imwrite("test_video_frame.jpg", frame)
                        print("💾 Saved test frame as test_video_frame.jpg")
                else:
                    print(f"❌ Frame {frames_received}: Failed to decode")
                    
        except Exception as e:
            print(f"❌ Frame processing error: {e}")
    
    def on_error(ws, error):
        print(f"❌ WebSocket error: {error}")
    
    def on_open(ws):
        print("✅ Video WebSocket connected")
    
    def on_close(ws, close_status_code, close_msg):
        print("📡 Video WebSocket closed")
    
    try:
        ws = websocket.WebSocketApp(ws_url,
                                  on_message=on_message,
                                  on_error=on_error,
                                  on_open=on_open,
                                  on_close=on_close)
        
        # Run for 5 seconds
        ws_thread = threading.Thread(target=ws.run_forever)
        ws_thread.daemon = True
        ws_thread.start()
        
        time.sleep(5)
        ws.close()
        
        print(f"📊 Video test results:")
        print(f"   Frames received: {frames_received}")
        print(f"   Average FPS: {frames_received / 5:.1f}")
        
        return frames_received > 0
        
    except Exception as e:
        print(f"❌ Video stream test failed: {e}")
        return False

def test_capture():
    """Test image capture endpoint"""
    config = load_config()
    base_url = f"http://{config['pi_ip']}:{config['pi_port']}"
    
    print(f"📸 Testing capture at {base_url}/capture_image")
    
    try:
        response = requests.post(f"{base_url}/capture_image", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'ok':
                print(f"✅ Capture successful: {data.get('filename')}")
                print(f"   Filepath: {data.get('filepath')}")
                return True
            else:
                print(f"❌ Capture failed: {data.get('message')}")
                return False
        else:
            print(f"❌ Capture HTTP error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Capture test failed: {e}")
        return False

def main():
    """Run complete video tests"""
    print("🎥 Complete Video System Test")
    print("=" * 40)
    
    # Test 1: Video stream
    stream_ok = test_video_stream()
    print()
    
    # Test 2: Image capture
    capture_ok = test_capture()
    print()
    
    # Results
    print("=" * 40)
    if stream_ok and capture_ok:
        print("🎉 All video tests passed!")
        print("✨ Video system is working correctly")
    elif stream_ok:
        print("⚠️ Video stream works, but capture failed")
    elif capture_ok:
        print("⚠️ Capture works, but video stream failed")
    else:
        print("❌ Both video tests failed")
        print("💡 Check Pi5 camera and API server")

if __name__ == "__main__":
    main()