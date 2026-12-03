@echo off
cd /d "%~dp0"
call npm install
if errorlevel 1 exit /b 1
python -m pip install -r requirements.txt
if errorlevel 1 exit /b 1
call npm run build
if errorlevel 1 exit /b 1
echo Preparacion completada. Inicia el servicio con start.bat
