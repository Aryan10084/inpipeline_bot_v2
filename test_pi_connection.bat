@echo off
echo ========================================
echo Testing Raspberry Pi Connection
echo ========================================
echo.

set /p PI_IP="Enter Pi IP address (e.g., 192.168.1.100): "

echo.
echo Testing ping...
ping -n 4 %PI_IP%

if errorlevel 1 (
    echo ERROR: Cannot ping Pi!
    echo Check network connection and Pi IP address.
    pause
    exit /b 1
)

echo.
echo Testing API health endpoint...
curl http://%PI_IP%:8000/health

if errorlevel 1 (
    echo.
    echo ERROR: Cannot connect to API server!
    echo Make sure API server is running on Pi:
    echo   cd ~/pi_bridge
    echo   python3 api_server.py
    pause
    exit /b 1
)

echo.
echo ========================================
echo SUCCESS! Pi is reachable and API is running
echo ========================================
echo.
echo Next steps:
echo 1. Open the laptop control app
echo 2. Go to File -^> Settings
echo 3. Set Pi IP: %PI_IP%
echo 4. Uncheck "Demo Mode"
echo 5. Click Save
echo 6. Click Connection -^> Connect
echo.
pause
