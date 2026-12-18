@echo off
setlocal
cd /d "%~dp0"
call tools\windows-env.bat || exit /b 1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File tools\android.ps1 %*
exit /b %errorlevel%
