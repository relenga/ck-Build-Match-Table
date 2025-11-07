@echo off
cd /d "%~dp0"
echo Starting Backend Server...
echo.

REM Check if virtual environment exists and is valid
if exist "venv\Scripts\python.exe" (
    echo Virtual environment exists, checking if it's working...
    venv\Scripts\python.exe -c "import flask, pandas, requests, openpyxl; print('All dependencies available')" >nul 2>&1
    if not errorlevel 1 (
        echo ✅ Virtual environment is ready, skipping setup...
        goto activate_venv
    ) else (
        echo ❌ Virtual environment has missing dependencies, recreating...
        rmdir /s /q venv
    )
) else (
    echo Virtual environment not found, creating new one...
)

echo Creating new virtual environment...
python -m venv venv --upgrade-deps
if errorlevel 1 (
    echo Error: Failed to create virtual environment with 'python'.
    echo Trying alternative Python command...
    py -m venv venv --upgrade-deps
    if errorlevel 1 (
        echo Error: All Python commands failed. Please check Python installation.
        echo Make sure Python 3.7+ is installed and available.
        pause
        exit /b 1
    )
)
echo Virtual environment created successfully.
echo.

:activate_venv
echo Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo Error: Could not activate virtual environment.
    pause
    exit /b 1
)

echo Virtual environment activated successfully.
echo Current Python: %VIRTUAL_ENV%
echo.

REM Only install dependencies if we created a new venv or if requirements changed
if not exist "venv\.deps_installed" (
    echo Installing/updating dependencies...
    venv\Scripts\pip.exe install -r requirements.txt
    if errorlevel 1 (
        echo Error: Failed to install dependencies.
        pause
        exit /b 1
    )
    REM Create marker file to track successful installation
    echo Dependencies installed on %date% %time% > "venv\.deps_installed"
) else (
    echo ✅ Dependencies already installed, skipping...
)

echo.
echo Starting Flask server...
echo Backend will be available at: http://localhost:5000
echo Press Ctrl+C to stop the server
echo.
venv\Scripts\python.exe app.py