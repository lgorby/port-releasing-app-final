@echo off
REM Port Manager - Build Portable Application
REM This script creates a standalone executable using PyInstaller

setlocal enabledelayedexpansion

echo.
echo ========================================
echo Port Manager - Build Portable App
echo ========================================
echo.

REM Check if running from the correct directory
if not exist "main.py" (
    echo Error: main.py not found. Please run this script from the project root directory.
    pause
    exit /b 1
)

REM Check if venv exists
if not exist "venv\Scripts\activate.bat" (
    echo Error: Virtual environment not found. Please set up the venv first.
    echo Run: python -m venv venv
    pause
    exit /b 1
)

REM Activate virtual environment
echo [1/4] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo Error: Failed to activate virtual environment
    pause
    exit /b 1
)

REM Install/update dependencies
echo.
echo [2/4] Installing dependencies...
pip install -q -r requirements.txt
if errorlevel 1 (
    echo Error: Failed to install dependencies
    pause
    exit /b 1
)

REM Clean previous builds
echo.
echo [3/4] Cleaning previous builds...
if exist "build" (
    rmdir /s /q build
    echo   - Removed build directory
)
if exist "dist\PortManager" (
    rmdir /s /q dist\PortManager
    echo   - Removed dist\PortManager directory
)

REM Run PyInstaller
echo.
echo [4/4] Building portable application...
echo   This may take a moment...
pyinstaller PortManager.spec
if errorlevel 1 (
    echo Error: PyInstaller build failed
    pause
    exit /b 1
)

REM Success message
echo.
echo ========================================
echo Build completed successfully!
echo ========================================
echo.
echo Output location:
echo   %CD%\dist\PortManager.exe
echo.
echo The portable application is ready to use.
echo.
pause
exit /b 0
