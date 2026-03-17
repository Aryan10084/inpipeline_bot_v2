@echo off
echo ========================================
echo Pipeline Robot System Testing
echo ========================================
echo.

echo Step 1: Quick Pi5 Connection Test
echo ----------------------------------------
python test_pi_connection.py
if %errorlevel% neq 0 (
    echo.
    echo ❌ Pi5 connection failed. Fix connection before proceeding.
    pause
    exit /b 1
)

echo.
echo Step 2: Complete System Test
echo ----------------------------------------
python test_complete_system.py
if %errorlevel% neq 0 (
    echo.
    echo ⚠️ Some tests failed. Check output above.
    pause
    exit /b 1
)

echo.
echo Step 3: Start Laptop App
echo ----------------------------------------
echo ✨ All tests passed! Starting laptop app...
echo.
python main.py

pause