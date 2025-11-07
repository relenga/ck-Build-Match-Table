@echo off
echo Stopping Backend and Frontend Servers...
echo.

REM Kill Python processes (Flask backend)
echo Stopping Python/Flask processes...
taskkill /F /IM python.exe >nul 2>&1
taskkill /F /IM pythonw.exe >nul 2>&1

REM Kill Node.js processes (React frontend)
echo Stopping Node.js/React processes...
taskkill /F /IM node.exe >nul 2>&1

REM Kill any processes using ports 3000 and 5000
echo Freeing up ports 3000 and 5000...
for /f "tokens=5" %%a in ('netstat -aon ^| find ":3000" ^| find "LISTENING"') do taskkill /F /PID %%a >nul 2>&1
for /f "tokens=5" %%a in ('netstat -aon ^| find ":5000" ^| find "LISTENING"') do taskkill /F /PID %%a >nul 2>&1

echo.
echo All servers have been stopped.
pause