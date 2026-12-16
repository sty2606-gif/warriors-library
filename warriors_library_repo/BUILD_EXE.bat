@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python launcher not found. Install Python 3.10+ from https://www.python.org/downloads/windows/
  pause
  exit /b 1
)
py -3 -m pip install --upgrade pip pyinstaller pillow
if errorlevel 1 goto :error
if exist build rmdir /s /q build
if exist "dist\Warriors Library" rmdir /s /q "dist\Warriors Library"
py -3 -m PyInstaller --noconfirm --clean --windowed --onedir --name "Warriors Library" --collect-all PIL warriors_library.py
if errorlevel 1 goto :error
if not exist "dist\Warriors Library\warriors_image_cache" mkdir "dist\Warriors Library\warriors_image_cache"
echo.
echo Built: dist\Warriors Library\Warriors Library.exe
echo Keep the entire output folder together.
pause
exit /b 0
:error
echo Build failed. Review the error above.
pause
exit /b 1
