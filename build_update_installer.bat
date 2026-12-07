@echo off
setlocal
cd /d "%~dp0"

echo Building the React frontend...
call npm run build
if errorlevel 1 goto :failed

echo Creating the self-contained update payload...
python make_patch.py dist release\Spitzenlast-Patch.zip
if errorlevel 1 goto :failed

echo Compiling the Windows GUI update installer...
python -m PyInstaller --noconfirm --clean --onefile --windowed --name Spitzenlast-Update-Installer --distpath release --workpath build\pyinstaller-updater --specpath build --add-data "%CD%\release\Spitzenlast-Patch.zip;." update_installer.py
if errorlevel 1 goto :failed

echo Installer ready: %CD%\release\Spitzenlast-Update-Installer.exe
pause
exit /b 0

:failed
echo.
echo Update installer build failed. Review the error above.
pause
exit /b 1
