@echo off
setlocal DisableDelayedExpansion

REM TAgent teaching platform one-click start (double-click to run).
REM
REM   basic-agent   127.0.0.1:5001
REM   frontend      127.0.0.1:5173   <- open this in your browser
REM
REM basic-agent also serves the notebook API (5055). The Lite notebook frontend
REM (8502) starts once the API is ready.
REM
REM The first run installs Python and Node dependencies, which takes a while.
REM
REM Keep this file in the project root or in backend.

set "PS1=%~dp0backend\scripts\start.ps1"
if not exist "%PS1%" set "PS1=%~dp0scripts\start.ps1"

if not exist "%PS1%" (
  echo [ERROR] Cannot find backend\scripts\start.ps1 or scripts\start.ps1 under "%~dp0".
  echo Keep this .bat in the project root or in backend.
  echo.
  pause
  exit /b 1
)

powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%PS1%" %*
set "RC=%ERRORLEVEL%"
echo.
pause
exit /b %RC%
