@echo off
echo Testing Isaac Sim connection with Isaac Sim's Python...
cd /d "C:\isaac-sim"
python.bat "%~dp0simple_isaac_test.py"
pause