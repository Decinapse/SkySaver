@echo off
setlocal
cd /d "%~dp0"
where py.exe >nul 2>nul
if errorlevel 1 (
  python -I install.py
) else (
  py -3 -I install.py
)
if errorlevel 1 (
  echo Setup failed. Check for 64-bit Python 3.11 or newer with Tk.
  pause
  exit /b 1
)
echo SkySaver installed. Use the desktop shortcut to start.
pause
