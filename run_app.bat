@echo off
setlocal ENABLEDELAYEDEXPANSION

REM Change to this script's directory
cd /d "%~dp0"

REM Determine Python launcher
set "PY=py"
where %PY% >nul 2>&1 || set "PY=python"
where %PY% >nul 2>&1 || (
  echo Python is not installed or not on PATH. Please install Python 3.x.
  echo Download: https://www.python.org/downloads/
  pause
  exit /b 1
)

echo Installing dependencies (if needed)...
%PY% -m pip install --upgrade pip >nul 2>&1
%PY% -m pip install -r requirements.txt >nul 2>&1

echo Starting server...
start "Employee DB App" cmd /c "%PY% run.py"

REM Give the server a moment to start
timeout /t 2 /nobreak >nul

echo Opening browser...
start "" http://127.0.0.1:5000/

endlocal
exit /b 0


