@echo off
echo Installing ROS2 packages in Isaac Sim...
cd /d "C:\isaac-sim"

echo Installing rclpy...
.\python.bat -m pip install rclpy

echo Installing sensor-msgs...
.\python.bat -m pip install sensor-msgs

echo Installing geometry-msgs...
.\python.bat -m pip install geometry-msgs

echo Installing std-msgs...
.\python.bat -m pip install std-msgs

echo Installing tf2-ros...
.\python.bat -m pip install tf2-ros

echo All packages installed!
echo You can now proceed to load the URDF in Isaac Sim.
pause