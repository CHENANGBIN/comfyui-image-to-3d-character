@echo off
chcp 65001 >nul
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup_windows.ps1" %*
set "status=%errorlevel%"
if not "%status%"=="0" echo [Error] Setup failed. See the message above.
pause
exit /b %status%
