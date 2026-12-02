@echo off
title AgroVision AI - Tomato Leaf Disease Specialist
echo ============================================================
echo   AgroVision AI - Tomato Leaf Disease Diagnostic System
echo ============================================================
echo.

echo.
echo Starting Flask web server on http://127.0.0.1:5000...
echo (Press CTRL+C to stop the server)
echo.

:: Automatically open browser after 2 seconds
start /b cmd /c "timeout /t 2 /nobreak >nul && start http://127.0.0.1:5000"

:: Start the Python application using system Python
python app.py

pause
