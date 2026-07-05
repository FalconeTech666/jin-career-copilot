@echo off
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0launch-desktop.ps1"
if errorlevel 1 (
  echo.
  echo Jin launcher failed. Press any key to close this window.
  pause >nul
)

