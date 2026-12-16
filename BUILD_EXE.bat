@echo off
setlocal
cd /d "%~dp0"
py -3 -m pip install --upgrade pyinstaller pillow
if errorlevel 1 goto :error
if exist build rmdir /s /q build
if exist "dist\Warriors Library" rmdir /s /q "dist\Warriors Library"
py -3 -m PyInstaller --noconfirm --clean --windowed --onedir --name "Warriors Library" --collect-all PIL warriors_library.py
if errorlevel 1 goto :error
echo Build complete: dist\Warriors Library\Warriors Library.exe
pause
exit /b 0
:error
echo Build failed. Review the error above.
pause
exit /b 1
