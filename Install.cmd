@echo off
setlocal
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1"
set "rc=%errorlevel%"
if not "%rc%"=="0" echo Installation failed. See the error above.
if /i not "%~1"=="--no-pause" pause
exit /b %rc%
