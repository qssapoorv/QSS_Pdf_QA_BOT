@echo off
echo ========================================
echo QSS PDF Q&A Bot - Startup Script
echo ========================================
echo.
echo This will start both backend and frontend in separate windows
echo.
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
echo API Docs: http://localhost:8000/docs
echo.
echo Press any key to continue...
pause > nul

REM Start backend in new window
echo Starting Backend...
start "QSS Backend (Port 8000)" cmd /k "cd backend && start_backend.bat"

REM Wait 3 seconds for backend to start
timeout /t 3 /nobreak > nul

REM Start frontend in new window
echo Starting Frontend...
start "QSS Frontend (Port 3000)" cmd /k "cd frontend && start_frontend.bat"

echo.
echo ========================================
echo Both servers starting in separate windows!
echo ========================================
echo.
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
echo.
echo Close this window or press any key to exit...
pause > nul
