@echo off
cd /d "%~dp0"
echo ==============================================
echo   Buylist Data Processor - Complete Setup
echo ==============================================
echo.

echo Checking system requirements...
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH.
    echo Please install Python from https://python.org
    echo.
    goto :nodejs_check
) else (
    echo ✅ Python found:
    python --version
)

:nodejs_check
REM Check Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js is not installed or not in PATH.
    echo Please install Node.js from https://nodejs.org
    echo.
    goto :setup_choice
) else (
    echo ✅ Node.js found:
    node --version
    echo ✅ npm found:
    npm --version
)

:setup_choice
echo.
echo What would you like to setup?
echo 1. Backend only
echo 2. Frontend only  
echo 3. Both (recommended)
echo 4. Exit
echo.
set /p choice="Enter your choice (1-4): "

if "%choice%"=="1" goto :setup_backend
if "%choice%"=="2" goto :setup_frontend
if "%choice%"=="3" goto :setup_both
if "%choice%"=="4" goto :exit
echo Invalid choice. Please try again.
goto :setup_choice

:setup_backend
echo.
echo Setting up Backend...
cd backend
call setup_backend.bat
cd ..
goto :complete

:setup_frontend
echo.
echo Setting up Frontend...
cd frontend
call setup_frontend.bat
cd ..
goto :complete

:setup_both
echo.
echo Setting up Backend...
cd backend
call setup_backend.bat
cd ..

echo.
echo Setting up Frontend...
cd frontend
call setup_frontend.bat
cd ..
goto :complete

:complete
echo.
echo ==============================================
echo           Setup Complete!
echo ==============================================
echo.
echo You can now start the servers:
echo • Double-click start_all.bat (starts both)
echo • Double-click backend\start_backend.bat (backend only)
echo • Double-click frontend\start_frontend.bat (frontend only)
echo.
pause
goto :exit

:exit