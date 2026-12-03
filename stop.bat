@echo off
setlocal DisableDelayedExpansion

REM Stop the TAgent teaching platform (double-click to run).
REM
REM Stops basic-agent (5001), frontend (5173), and the Lite notebook UI (8502)
REM launched by start.bat. Use stop.bat -KeepNotebook to keep the UI running.
REM
REM Keep this file in the project root or in backend.

set "PS1=%~dp0backend\scripts\stop.ps1"
if not exist "%PS1%" set "PS1=%~dp0scripts\stop.ps1"

if not exist "%PS1%" (
  echo [ERROR] Cannot find backend\scripts\stop.ps1 or scripts\stop.ps1 under "%~dp0".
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
