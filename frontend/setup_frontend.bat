@echo off
cd /d "%~dp0"
echo Setting up Frontend Environment...
echo.

REM Check if Node.js is available
node --version >nul 2>&1
if errorlevel 1 (
    echo Error: Node.js is not installed or not in PATH.
    echo Please install Node.js from https://nodejs.org
    pause
    exit /b 1
)

echo Node.js found:
node --version

REM Check if npm is available
npm --version >nul 2>&1
if errorlevel 1 (
    echo Error: npm is not available.
    echo Please reinstall Node.js from https://nodejs.org
    pause
    exit /b 1
)

echo npm found:
npm --version

echo.
echo Installing dependencies...
if exist "node_modules" (
    echo Removing existing node_modules...
    rmdir /s /q node_modules
)

if exist "package-lock.json" (
    del package-lock.json
)

npm install
if errorlevel 1 (
    echo Error: Failed to install dependencies.
    pause
    exit /b 1
)

echo.
echo Setup complete! You can now run start_frontend.bat
pause