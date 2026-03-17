"""
Quick test for your Isaac Sim installation at C:\isaac-sim
"""

import os
import sys
import subprocess

def test_your_isaac_sim():
    """Test your specific Isaac Sim installation"""
    print("🚀 Testing Your Isaac Sim at C:\\isaac-sim")
    print("=" * 50)
    
    isaac_path = "C:/isaac-sim"
    
    # Check if path exists
    if not os.path.exists(isaac_path):
        print(f"❌ Isaac Sim not found at {isaac_path}")
        return False
    
    print(f"✅ Isaac Sim folder found: {isaac_path}")
    
    # Find executable (check .bat files for Isaac Sim)
    exe_files = [
        "isaac-sim.selector.bat",  # The correct launcher
        "isaac-sim.bat",
        "isaac-sim.exe", 
        "isaac_sim.exe", 
        "IsaacSim.exe"
    ]
    
    exe_found = None
    exe_full_path = None
    
    for exe in exe_files:
        exe_path = os.path.join(isaac_path, exe)
        if os.path.exists(exe_path):
            exe_found = exe
            exe_full_path = exe_path
            break
    
    if exe_found:
        print(f"✅ Executable found: {exe_full_path}")
    else:
        print("❌ No Isaac Sim executable found")
        print("Checking common locations...")
        
        # Check apps folder contents
        apps_path = os.path.join(isaac_path, "apps")
        if os.path.exists(apps_path):
            print(f"\nContents of {apps_path}:")
            try:
                files = os.listdir(apps_path)
                for f in files[:10]:
                    print(f"   {f}")
            except:
                pass
        
        # Check for .bat files that might launch Isaac Sim
        print(f"\nBatch files in {isaac_path}:")
        try:
            files = [f for f in os.listdir(isaac_path) if f.endswith('.bat')]
            for f in files:
                print(f"   {f}")
        except:
            pass
        
        return False
    
    # Find Python
    python_paths = [
        os.path.join(isaac_path, "python.exe"),
        os.path.join(isaac_path, "python.bat"),
        os.path.join(isaac_path, "kit", "python", "python.exe"),
    ]
    
    python_found = None
    for py_path in python_paths:
        if os.path.exists(py_path):
            python_found = py_path
            break
    
    if python_found:
        print(f"✅ Python found: {python_found}")
    else:
        print("❌ Python not found")
        return False
    
    # Test Python
    try:
        result = subprocess.run([python_found, "--version"], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f"✅ Python works: {result.stdout.strip()}")
        else:
            print("❌ Python test failed")
            return False
    except Exception as e:
        print(f"❌ Python test error: {e}")
        return False
    
    # Test Isaac Sim imports
    print("\n🔍 Testing Isaac Sim Python packages...")
    test_script = '''
import sys
sys.path.insert(0, "C:/isaac-sim")
try:
    import omni.isaac.core
    print("SUCCESS: Isaac Sim core available")
except ImportError as e:
    print(f"IMPORT_ERROR: {e}")
except Exception as e:
    print(f"OTHER_ERROR: {e}")
'''
    
    try:
        result = subprocess.run([python_found, "-c", test_script],
                              capture_output=True, text=True, timeout=30)
        
        if "SUCCESS" in result.stdout:
            print("✅ Isaac Sim packages work!")
        else:
            print("⚠️  Isaac Sim packages need setup")
            print(f"Output: {result.stdout}")
            print(f"Error: {result.stderr}")
    except Exception as e:
        print(f"❌ Package test failed: {e}")
    
    # Create launch script
    print("\n🔧 Creating launch script...")
    script_content = f'''@echo off
echo Launching Isaac Sim from C:\\isaac-sim...
cd /d "C:\\isaac-sim"
call {exe_found}
echo Isaac Sim started!
echo Keep this window open and wait 2-3 minutes for Isaac Sim to fully load
pause
'''
    
    try:
        with open("launch_isaac_sim.bat", "w") as f:
            f.write(script_content)
        print("✅ Created launch_isaac_sim.bat")
    except Exception as e:
        print(f"❌ Failed to create launch script: {e}")
    
    print("\n🎉 Your Isaac Sim Setup:")
    print(f"📁 Path: {isaac_path}")
    print(f"🚀 Executable: {exe_found}")
    print(f"🐍 Python: {python_found}")
    
    print("\n📋 Next Steps:")
    print("1. Isaac Sim is already running - great!")
    print("2. Wait for it to fully load (2-3 minutes)")
    print("3. Run your GUI: python main.py")
    print("4. Go to Isaac Sim tab")
    print("5. Click 'Connect to Isaac Sim'")
    
    return True

if __name__ == "__main__":
    test_your_isaac_sim()
    input("\nPress Enter to exit...")