@echo off
setlocal
cd /d "%~dp0"
set "RULE_NAME=Spitzenlast EMS LAN"

net session >nul 2>&1
if errorlevel 1 (
  echo Este script necesita permisos de administrador.
  echo Haz clic derecho en allow_firewall.bat y selecciona "Ejecutar como administrador".
  pause
  exit /b 1
)

netsh advfirewall firewall delete rule name="%RULE_NAME%" >nul 2>&1
netsh advfirewall firewall add rule name="%RULE_NAME%" dir=in action=allow program="%~dp0Spitzenlast.exe" protocol=TCP localport=5555-5565 profile=private
if errorlevel 1 (
  echo No se pudo crear la regla. Comprueba que la red de Windows este configurada como Privada.
  pause
  exit /b 1
)
echo Regla creada. Reinicia Spitzenlast y prueba la URL "Desde otro PC" de la consola.
pause
