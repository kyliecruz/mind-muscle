@echo off
cd /d "%~dp0"
where py >nul 2>nul && (py server.py) || (python server.py)
if errorlevel 1 (
  echo.
  echo Could not start. Is Python installed? Get it from python.org and tick "Add Python to PATH".
)
pause
