"""
Isaac Sim Screenshot Service
Run this inside Isaac Sim to automatically save viewport screenshots
"""

import os
import time
import asyncio
from pathlib import Path

# Create screenshots directory
SCREENSHOT_DIR = "isaac_screenshots"
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

print(f"Isaac Sim Screenshot Service")
print(f"Saving screenshots to: {os.path.abspath(SCREENSHOT_DIR)}")
print("=" * 50)

try:
    # Try Isaac Sim 5.1.0 imports
    import omni.kit.viewport.utility as viewport_utils
    from omni.kit.viewport.utility import get_active_viewport_window
    import omni.kit.app
    
    ISAAC_AVAILABLE = True
    print("✅ Isaac Sim API available")
    
except ImportError as e:
    print(f"❌ Isaac Sim API not available: {e}")
    print("This script should be run inside Isaac Sim")
    ISAAC_AVAILABLE = False


class IsaacScreenshotService:
    """Service to automatically capture Isaac Sim viewport"""
    
    def __init__(self):
        self.running = False
        self.capture_interval = 0.1  # 10 FPS
        self.screenshot_count = 0
        
    def start_service(self, fps=10):
        """Start the screenshot service"""
        if not ISAAC_AVAILABLE:
            print("❌ Cannot start - Isaac Sim API not available")
            return
        
        self.capture_interval = 1.0 / fps
        self.running = True
        
        print(f"🚀 Starting screenshot service at {fps} FPS")
        print(f"📁 Screenshots will be saved to: {os.path.abspath(SCREENSHOT_DIR)}")
        print("Press Ctrl+C to stop")
        
        try:
            while self.running:
                self.capture_viewport()
                time.sleep(self.capture_interval)
                
        except KeyboardInterrupt:
            print("\n⏹️ Screenshot service stopped")
            self.running = False
    
    def capture_viewport(self):
        """Capture viewport screenshot"""
        try:
            # Get active viewport
            viewport_window = get_active_viewport_window()
            
            if viewport_window:
                # Generate filename with timestamp
                timestamp = int(time.time() * 1000)
                filename = f"isaac_viewport_{timestamp}.png"
                filepath = os.path.join(SCREENSHOT_DIR, filename)
                
                # Capture viewport to file
                viewport_window.capture_viewport_to_file(filepath)
                
                self.screenshot_count += 1
                
                # Print progress every 50 screenshots
                if self.screenshot_count % 50 == 0:
                    print(f"📸 Captured {self.screenshot_count} screenshots")
                
                return filepath
            else:
                print("❌ No active viewport found")
                return None
                
        except Exception as e:
            print(f"❌ Capture error: {e}")
            return None
    
    def stop_service(self):
        """Stop the screenshot service"""
        self.running = False
        print(f"✅ Service stopped. Total screenshots: {self.screenshot_count}")


# Alternative: Manual screenshot function
def save_single_screenshot():
    """Save a single screenshot manually"""
    if not ISAAC_AVAILABLE:
        print("❌ Isaac Sim API not available")
        return None
    
    try:
        viewport_window = get_active_viewport_window()
        
        if viewport_window:
            timestamp = int(time.time() * 1000)
            filename = f"isaac_manual_{timestamp}.png"
            filepath = os.path.join(SCREENSHOT_DIR, filename)
            
            viewport_window.capture_viewport_to_file(filepath)
            print(f"✅ Screenshot saved: {filename}")
            return filepath
        else:
            print("❌ No active viewport found")
            return None
            
    except Exception as e:
        print(f"❌ Screenshot error: {e}")
        return None


# Alternative: Async service for Isaac Sim
async def async_screenshot_service(fps=10):
    """Async version of screenshot service"""
    if not ISAAC_AVAILABLE:
        print("❌ Isaac Sim API not available")
        return
    
    interval = 1.0 / fps
    count = 0
    
    print(f"🚀 Starting async screenshot service at {fps} FPS")
    
    try:
        while True:
            viewport_window = get_active_viewport_window()
            
            if viewport_window:
                timestamp = int(time.time() * 1000)
                filename = f"isaac_async_{timestamp}.png"
                filepath = os.path.join(SCREENSHOT_DIR, filename)
                
                viewport_window.capture_viewport_to_file(filepath)
                count += 1
                
                if count % 50 == 0:
                    print(f"📸 Async captured {count} screenshots")
            
            await asyncio.sleep(interval)
            
    except KeyboardInterrupt:
        print(f"\n⏹️ Async service stopped. Total: {count}")


if __name__ == "__main__":
    print("Isaac Sim Screenshot Service")
    print("=" * 30)
    print("Options:")
    print("1. Continuous service (10 FPS)")
    print("2. Single screenshot")
    print("3. Custom FPS service")
    print("4. Async service")
    
    if ISAAC_AVAILABLE:
        choice = input("\nEnter choice (1-4): ").strip()
        
        if choice == "1":
            service = IsaacScreenshotService()
            service.start_service(fps=10)
            
        elif choice == "2":
            save_single_screenshot()
            
        elif choice == "3":
            try:
                fps = int(input("Enter FPS (1-30): "))
                fps = max(1, min(30, fps))
                service = IsaacScreenshotService()
                service.start_service(fps=fps)
            except ValueError:
                print("Invalid FPS, using default 10")
                service = IsaacScreenshotService()
                service.start_service(fps=10)
                
        elif choice == "4":
            try:
                fps = int(input("Enter FPS for async service (1-30): "))
                fps = max(1, min(30, fps))
                asyncio.run(async_screenshot_service(fps))
            except ValueError:
                print("Invalid FPS, using default 10")
                asyncio.run(async_screenshot_service(10))
        else:
            print("Invalid choice")
    else:
        print("\n❌ This script must be run inside Isaac Sim")
        print("Copy this file to your Isaac Sim installation and run it from there")