@echo off
setlocal
cd /d "%~dp0"
if not exist node_modules\ (
  echo Dependencies are missing. Run setup.bat first.
  pause
  exit /b 1
)
call npm run build
if errorlevel 1 (
  echo Frontend build failed. Check the error above.
  pause
  exit /b 1
)
set "APP_PORT="
for /f %%P in ('powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0find_port.ps1"') do set "APP_PORT=%%P"
if not defined APP_PORT (
  echo No free port was found in the range 5555-5565.
  pause
  exit /b 1
)
echo Local: http://127.0.0.1:%APP_PORT%
for /f %%A in ('powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0get_lan_ip.ps1"') do echo Network: http://%%A:%APP_PORT%
echo Allow inbound TCP port %APP_PORT% in Windows Firewall for trusted LAN clients.
python -m uvicorn server:app --host 0.0.0.0 --port %APP_PORT%
set "APP_EXIT=%ERRORLEVEL%"
echo The Spitzenlast server stopped with exit code %APP_EXIT%.
pause
exit /b %APP_EXIT%
