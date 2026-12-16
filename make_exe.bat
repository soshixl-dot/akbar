@echo off
rem One-click: installs what is needed (first time only) and builds dist\TinyASRStudio.exe
cd /d "%~dp0"
if not exist engine\tinyasr.dll (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup.ps1"
  if errorlevel 1 ( echo Setup failed. & pause & exit /b 1 )
)
python build_exe.py --bundle en-fa --ffmpeg --name TinyASRStudio
if errorlevel 1 ( echo Build failed. & pause & exit /b 1 )
echo.
echo Done: %~dp0dist\TinyASRStudio.exe
pause
