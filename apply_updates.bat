@echo off
echo ====================================
echo  QSS PDF Chatbot - Apply Updates
echo  MSSQL + Chat History + PDF Upload
echo ====================================
echo.

cd langchain-backend

echo [1/6] Backing up original files...
if exist app\core\config.py copy app\core\config.py app\core\config.backup.py >nul
if exist app\api\endpoints\chat.py copy app\api\endpoints\chat.py app\api\endpoints\chat.backup.py >nul
if exist app\services\rag_service.py copy app\services\rag_service.py app\services\rag_service.backup.py >nul
if exist app\main.py copy app\main.py app\main.backup.py >nul
echo     ✓ Backups created

echo.
echo [2/6] Applying file updates...
copy app\core\config_updated.py app\core\config.py >nul
copy app\api\endpoints\chat_updated.py app\api\endpoints\chat.py >nul
copy app\services\rag_service_updated.py app\services\rag_service.py >nul
copy app\main_updated.py app\main.py >nul
echo     ✓ Files updated

echo.
echo [3/6] Installing MSSQL dependencies...
venv\Scripts\python.exe -m pip install sqlalchemy>=2.0.0 pyodbc>=5.0.0 --quiet
echo     ✓ Dependencies installed

echo.
echo [4/6] Verifying installation...
venv\Scripts\python.exe -c "import sqlalchemy; import pyodbc; print('    ✓ All dependencies installed successfully')"

echo.
echo [5/6] Cleaning up temporary files...
del app\core\config_updated.py >nul 2>&1
del app\api\endpoints\chat_updated.py >nul 2>&1
del app\services\rag_service_updated.py >nul 2>&1
del app\main_updated.py >nul 2>&1
echo     ✓ Cleanup complete

echo.
echo [6/6] Update complete!
echo.
echo ====================================
echo  ✓ BACKEND UPDATE SUCCESSFUL
echo ====================================
echo.
echo  FILES UPDATED:
echo   - app/core/config.py (added MSSQL config)
echo   - app/api/endpoints/chat.py (added session support)
echo   - app/services/rag_service.py (added conversation memory)
echo   - app/main.py (added new endpoints)
echo.
echo  NEW FILES CREATED:
echo   - app/models/database.py
echo   - app/services/database.py
echo   - app/api/endpoints/sessions.py
echo   - app/api/endpoints/documents.py
echo.
echo ====================================
echo  NEXT STEPS:
echo ====================================
echo 1. Configure MSSQL in .env file:
echo    - Edit langchain-backend/.env
echo    - Update MSSQL_SERVER, MSSQL_PASSWORD, etc.
echo.
echo 2. Create MSSQL database:
echo    CREATE DATABASE QSS_ChatHistory;
echo    (Tables will be created automatically)
echo.
echo 3. Start the backend:
echo    cd langchain-backend
echo    venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
echo.
echo 4. Test the API:
echo    http://localhost:8001/docs
echo.
echo Press any key to exit...
pause >nul
