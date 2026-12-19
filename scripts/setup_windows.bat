@echo off
chcp 65001 >nul
echo [Image-to-3D Pipeline] Launching Windows one-click setup...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup_windows.ps1"
echo.
pause
