@echo off
echo ========================================
echo Starting QSS PDF Q&A Bot Frontend
echo ========================================
echo.

REM Check if node_modules exists
if not exist "node_modules\" (
    echo WARNING: node_modules not found!
    echo Installing dependencies...
    call npm install
)

REM Start frontend
echo.
echo Starting React frontend on http://localhost:3000
echo Make sure backend is running on http://localhost:8000
echo.
echo Press Ctrl+C to stop the server
echo ========================================
echo.

call npm run dev

pause
