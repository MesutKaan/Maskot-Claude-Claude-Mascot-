@echo off
cd /d "%~dp0"
py -m pip install --upgrade pyinstaller PySide6-Essentials || goto :error
py -m PyInstaller --noconfirm --clean --onefile --windowed --name ClaudeBuddy run.pyw || goto :error
echo.
echo Hazir: dist\ClaudeBuddy.exe
pause
exit /b 0
:error
echo Derleme basarisiz oldu.
pause
exit /b 1
