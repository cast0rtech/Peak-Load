@echo off
setlocal
cd /d "%~dp0"

echo [1/3] Building the React frontend...
call npm run build
if errorlevel 1 goto :failed

echo [2/3] Packaging the Windows executable...
python -m PyInstaller --noconfirm --clean --onedir --console --name Spitzenlast --distpath release --workpath build\pyinstaller --specpath build --add-data "%CD%\dist;dist" --add-data "%CD%\devices_sample.csv;." portable_launcher.py
if errorlevel 1 goto :failed

echo [3/3] Adding portable instructions and sample configuration...
copy /Y README-PORTABLE.txt release\Spitzenlast\README-PORTABLE.txt >nul
if errorlevel 1 goto :failed
copy /Y devices_sample.csv release\Spitzenlast\devices_sample.csv >nul
if errorlevel 1 goto :failed
copy /Y allow_firewall.bat release\Spitzenlast\allow_firewall.bat >nul
if errorlevel 1 goto :failed
python make_patch.py dist release\Spitzenlast-Patch.zip
if errorlevel 1 goto :failed
echo Creating portable ZIP...
if exist release\Spitzenlast-Portable.zip del /Q release\Spitzenlast-Portable.zip
tar -a -c -f release\Spitzenlast-Portable.zip -C release Spitzenlast
if errorlevel 1 goto :failed
echo.
echo Portable build ready: %CD%\release\Spitzenlast\Spitzenlast.exe
echo Portable archive: %CD%\release\Spitzenlast-Portable.zip
echo Frontend patch: %CD%\release\Spitzenlast-Patch.zip
echo Copy the complete Spitzenlast folder to the Windows PC and run the EXE.
pause
exit /b 0

:failed
echo.
echo Portable build failed. Review the error above.
pause
exit /b 1
