@echo off
setlocal
cd /d "%~dp0"

if not exist "%~dp0Spitzenlast.exe" (
  echo Bitte entpacke diesen Patch direkt in den vorhandenen Spitzenlast-Ordner neben Spitzenlast.exe.
  pause
  exit /b 1
)
if not exist "%~dp0patch\dist\index.html" (
  echo Patch-Dateien fehlen. Entpacke das ZIP erneut vollstaendig in den Spitzenlast-Ordner.
  pause
  exit /b 1
)
if not exist "%~dp0_internal\dist" (
  echo Installationsordner _internal\dist nicht gefunden. Dieser Patch ist fuer das Portable-Paket.
  pause
  exit /b 1
)

echo Warte darauf, dass Spitzenlast geschlossen wird. Deine Daten bleiben erhalten.
:wait_for_app
tasklist /FI "IMAGENAME eq Spitzenlast.exe" /NH | find /I "Spitzenlast.exe" >nul
if not errorlevel 1 (
  timeout /t 2 /nobreak >nul
  goto wait_for_app
)

robocopy "%~dp0patch\dist" "%~dp0_internal\dist" /E /NFL /NDL /NJH /NJS /NC /NS
if errorlevel 8 (
  echo Patch konnte nicht kopiert werden. Pruefe Schreibrechte und entpacke den Patch erneut.
  pause
  exit /b 1
)
echo Patch installiert. Spitzenlast wird neu gestartet.
start "Spitzenlast" "%~dp0Spitzenlast.exe"
exit /b 0
