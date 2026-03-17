#!/usr/bin/env python3
"""
Test camera on Pi5 - Run this on your Pi5 to verify camera works
"""

import cv2
import time

def test_camera():
    """Test camera functionality"""
    print("🔍 Testing camera on Pi5...")
    
    # Check available cameras
    print("Checking available cameras...")
    for i in range(5):  # Check first 5 camera indices
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            print(f"✅ Camera found at index {i}")
            cap.release()
        else:
            print(f"❌ No camera at index {i}")
    
    # Test camera capture
    print("\n📹 Testing camera capture...")
    camera = cv2.VideoCapture(0)
    
    if not camera.isOpened():
        print("❌ Failed to open camera")
        return False
    
    # Set properties
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    print("✅ Camera opened successfully")
    print("📊 Camera properties:")
    print(f"   Width: {camera.get(cv2.CAP_PROP_FRAME_WIDTH)}")
    print(f"   Height: {camera.get(cv2.CAP_PROP_FRAME_HEIGHT)}")
    print(f"   FPS: {camera.get(cv2.CAP_PROP_FPS)}")
    
    # Capture a few frames
    print("\n📸 Capturing test frames...")
    for i in range(5):
        ret, frame = camera.read()
        if ret:
            print(f"✅ Frame {i+1}: {frame.shape}")
        else:
            print(f"❌ Failed to capture frame {i+1}")
        time.sleep(0.1)
    
    # Save test image
    ret, frame = camera.read()
    if ret:
        cv2.imwrite("test_capture.jpg", frame)
        print("✅ Test image saved as test_capture.jpg")
    
    camera.release()
    print("🎉 Camera test completed!")
    return True

if __name__ == "__main__":
    test_camera()