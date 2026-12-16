@echo off
cd /d "%~dp0"
if not exist engine\tinyasr.dll (
  echo First run: installing everything needed. This can take 10-20 minutes...
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup.ps1"
  if errorlevel 1 (
    echo.
    echo Setup failed. Read the message above, then run start.bat again.
    pause
    exit /b 1
  )
)
python run.py
if errorlevel 1 pause
