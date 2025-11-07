@echo off
cd /d "%~dp0"
echo Starting Both Backend and Frontend Servers...
echo.

REM Start backend in a new window
echo Starting Backend Server...
start "Backend Server" cmd /k "cd backend && start_backend.bat"

REM Wait a moment for backend to initialize
timeout /t 3 /nobreak >nul

REM Start frontend in a new window
echo Starting Frontend Server...
start "Frontend Server" cmd /k "cd frontend && start_frontend.bat"

echo.
echo Both servers are starting in separate windows:
echo - Backend: http://localhost:5000  (may take 1-2 minutes on first run)
echo - Frontend: http://localhost:3000 (ready in ~10 seconds)
echo.
echo IMPORTANT: Wait for both servers to show "Running on..." before using the UI
echo Check the backend window for "Running on http://127.0.0.1:5000"
echo.
echo To stop all servers, run: stop_servers.bat
pause