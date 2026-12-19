@echo off
chcp 65001 >nul
set "COMFY_DIR=%~dp0..\ComfyUI"
if not exist "%COMFY_DIR%\.venv\Scripts\python.exe" (
    echo [Error] ComfyUI venv not found. Please run setup_windows.bat first.
    pause
    exit /b 1
)
cd /d "%COMFY_DIR%"
"%COMFY_DIR%\.venv\Scripts\python.exe" main.py --auto-launch
pause
