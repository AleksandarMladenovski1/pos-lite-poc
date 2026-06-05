@echo off
setlocal
cd /d "%~dp0"
title POS Lite - Server

if not exist ".venv\Scripts\python.exe" (
  echo Virtual environment missing. Run install.bat first.
  pause
  exit /b 1
)

call .venv\Scripts\activate.bat
echo ========================================
echo  POS Lite - http://localhost:5002
echo  User manual: /docs/manual
echo  Press Ctrl+C to stop, or run stop.bat
echo ========================================
echo.
python run.py
