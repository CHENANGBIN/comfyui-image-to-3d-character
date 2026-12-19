@echo off
chcp 65001 >nul
python "%~dp0setup_windows.py" --launch
set "status=%errorlevel%"
pause
exit /b %status%
