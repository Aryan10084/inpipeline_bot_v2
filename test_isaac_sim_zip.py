"""
Auto-detection test script for Isaac Sim ZIP installation
Finds Isaac Sim installation and tests integration
"""

import os
import sys
import subprocess
from pathlib import Path

def find_isaac_sim_installation():
    """Auto-detect Isaac Sim ZIP installation on C drive"""
    print("🔍 Searching for Isaac Sim installation...")
    
    # Common ZIP installation patterns
    search_patterns = [
        "C:/isaac-sim",           # Your exact path
        "C:/isaac-sim-*",
        "C:/isaac_sim_*", 
        "C:/IsaacSim-*",
        "C:/NVIDIA/isaac-sim-*",
        "C:/Program Files/isaac-sim-*",
        "C:/isaac-sim*",
    ]
    
    found_paths = []
    
    # Search for Isaac Sim folders
    for pattern in search_patterns:
        try:
            import glob
            matches = glob.glob(pattern)
            for match in matches:
                if os.path.isdir(match):
                    # Check if it contains Isaac Sim files
                    exe_files = [
                        "isaac-sim.exe",
                        "isaac_sim.exe", 
                        "IsaacSim.exe",
                        "kit/isaac-sim.exe"
                    ]
                    
                    for exe in exe_files:
                        if os.path.exists(os.path.join(match, exe)):
                            found_paths.append((match, exe))
                            break
        except:
            continue
    
    if found_paths:
        print(f"✅ Found Isaac Sim installations:")
        for i, (path, exe) in enumerate(found_paths):
            print(f"   {i+1}. {path} (executable: {exe})")
        return found_paths[0]  # Return first found
    else:
        print("❌ No Isaac Sim installation found")
        print("\n💡 Manual search:")
        print("1. Open File Explorer")
        print("2. Go to C:\\ drive") 
        print("3. Look for folders like 'isaac-sim-5.1.0'")
        print("4. Check if it contains isaac-sim.exe")
        return None, None

def find_isaac_sim_python(isaac_path):
    """Find Python executable in Isaac Sim installation"""
    print(f"\n🔍 Searching for Python in {isaac_path}...")
    
    python_patterns = [
        "python.exe",
        "python.bat",
        "kit/python/python.exe",
        "_build/windows-x86_64/release/python.exe",
        "python/python.exe"
    ]
    
    for pattern in python_patterns:
        python_path = os.path.join(isaac_path, pattern)
        if os.path.exists(python_path):
            print(f"✅ Found Python: {python_path}")
            return python_path
    
    print("❌ Python not found in Isaac Sim installation")
    return None

def test_isaac_sim_python(python_path):
    """Test Isaac Sim Python environment"""
    print(f"\n🔍 Testing Isaac Sim Python environment...")
    
    try:
        # Test basic Python
        result = subprocess.run([python_path, "--version"], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f"✅ Python version: {result.stdout.strip()}")
        else:
            print("❌ Python test failed")
            return False
        
        # Test Isaac Sim imports
        test_script = '''
try:
    import omni.isaac.core
    print("SUCCESS: Isaac Sim core imported")
except ImportError as e:
    print(f"FAILED: {e}")
'''
        
        result = subprocess.run([python_path, "-c", test_script],
                              capture_output=True, text=True, timeout=30)
        
        if "SUCCESS" in result.stdout:
            print("✅ Isaac Sim Python packages available")
            return True
        else:
            print("❌ Isaac Sim packages not available")
            print(f"Error: {result.stdout + result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Python test failed: {e}")
        return False

def install_required_packages(python_path):
    """Install required packages in Isaac Sim Python"""
    print(f"\n🔧 Installing required packages...")
    
    packages = ["websocket-client", "numpy", "PySide6"]
    
    for package in packages:
        try:
            print(f"Installing {package}...")
            result = subprocess.run([python_path, "-m", "pip", "install", package],
                                  capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                print(f"✅ {package} installed successfully")
            else:
                print(f"⚠️  {package} installation warning: {result.stderr}")
                
        except Exception as e:
            print(f"❌ Failed to install {package}: {e}")

def test_urdf_file():
    """Test URDF file exists and is valid"""
    print("\n🔍 Testing URDF file...")
    
    urdf_path = "sony urdf/sony urdf/urdf/sony_robot_fixed.urdf"
    
    if not os.path.exists(urdf_path):
        print(f"❌ URDF file not found: {urdf_path}")
        return False
    
    print(f"✅ URDF file found: {urdf_path}")
    
    try:
        with open(urdf_path, 'r') as f:
            content = f.read()
        
        if '<robot' in content and '</robot>' in content:
            print("✅ URDF file structure valid")
        
        if 'lower="-1.57"' in content:
            print("✅ Joint limits are fixed")
        else:
            print("⚠️  Joint limits may need fixing")
        
        return True
        
    except Exception as e:
        print(f"❌ Error reading URDF: {e}")
        return False

def create_launch_script(isaac_path, exe_name):
    """Create convenient launch script"""
    print(f"\n🔧 Creating launch script...")
    
    script_content = f'''@echo off
echo Launching Isaac Sim 5.1.0...
cd /d "{isaac_path}"
start {exe_name}
echo Isaac Sim started!
pause
'''
    
    try:
        with open("launch_isaac_sim.bat", "w") as f:
            f.write(script_content)
        print("✅ Created launch_isaac_sim.bat")
        print("   Double-click this file to launch Isaac Sim easily!")
    except Exception as e:
        print(f"❌ Failed to create launch script: {e}")

def main():
    """Main test function"""
    print("🚀 Isaac Sim ZIP Installation Detection & Test")
    print("=" * 60)
    
    # Step 1: Find Isaac Sim installation
    isaac_path, exe_name = find_isaac_sim_installation()
    if not isaac_path:
        print("\n❌ Cannot proceed without Isaac Sim installation")
        input("Press Enter to exit...")
        return False
    
    # Step 2: Find Python
    python_path = find_isaac_sim_python(isaac_path)
    if not python_path:
        print("\n❌ Cannot proceed without Isaac Sim Python")
        input("Press Enter to exit...")
        return False
    
    # Step 3: Test Python environment
    if not test_isaac_sim_python(python_path):
        print("\n⚠️  Isaac Sim Python environment has issues")
        print("Trying to install required packages...")
        install_required_packages(python_path)
    
    # Step 4: Test URDF
    if not test_urdf_file():
        print("\n❌ URDF file issues detected")
    
    # Step 5: Create launch script
    create_launch_script(isaac_path, exe_name)
    
    # Step 6: Final instructions
    print("\n🎉 Setup Analysis Complete!")
    print("\nYour Isaac Sim Installation:")
    print(f"📁 Path: {isaac_path}")
    print(f"🐍 Python: {python_path}")
    print(f"🚀 Executable: {exe_name}")
    
    print("\n📋 Next Steps:")
    print("1. Launch Isaac Sim:")
    print(f'   - Double-click: launch_isaac_sim.bat')
    print(f'   - Or manually: cd "{isaac_path}" && {exe_name}')
    print("2. Wait for Isaac Sim to fully load (2-3 minutes)")
    print("3. Run your GUI: python main.py")
    print("4. Go to Isaac Sim tab and click 'Connect'")
    
    print("\n⚠️  Important:")
    print("- Keep Isaac Sim running while using the GUI")
    print("- First launch takes longer (shader compilation)")
    print("- Make sure GPU drivers are updated")
    
    input("\nPress Enter to exit...")
    return True

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        input("Press Enter to exit...")