@echo off
echo Installing Isaac Sim viewport capture packages...

pip install pillow
pip install pyautogui
pip install pywin32
pip install numpy

echo.
echo Installation complete!
echo.
echo These packages enable Isaac Sim viewport capture:
echo - pillow: Image processing and screenshot handling
echo - pyautogui: Screen capture fallback method
echo - pywin32: Windows API for precise window/viewport capture
echo - numpy: Array processing for image data
echo.
echo Now you can run: python test_isaac_viewport_capture.py
echo.
pause