@echo off
echo ====================================
echo  QSS PDF Chatbot - Frontend Updates
echo  Chat History + Session Management
echo ====================================
echo.

cd langchain-frontend\src

echo [1/3] Backing up original files...
if exist App.jsx copy App.jsx App.backup.jsx >nul
if exist services\api.js copy services\api.js services\api.backup.js >nul
if exist components\ChatContainer.jsx copy components\ChatContainer.jsx components\ChatContainer.backup.jsx >nul
echo     ✓ Backups created

echo.
echo [2/3] Applying updates...
copy App_updated.jsx App.jsx >nul
copy services\api_updated.js services\api.js >nul
copy components\ChatContainer_updated.jsx components\ChatContainer.jsx >nul
echo     ✓ Files updated

echo.
echo [3/3] Cleaning up temporary files...
del App_updated.jsx >nul 2>&1
del services\api_updated.js >nul 2>&1
del components\ChatContainer_updated.jsx >nul 2>&1
echo     ✓ Cleanup complete

echo.
echo ====================================
echo  ✓ FRONTEND UPDATE SUCCESSFUL
echo ====================================
echo.
echo  FILES UPDATED:
echo   - src/App.jsx (added sidebar + PDF upload)
echo   - src/services/api.js (added session endpoints)
echo   - src/components/ChatContainer.jsx (added session support)
echo.
echo  NEW COMPONENTS CREATED:
echo   - src/components/ChatHistorySidebar.jsx
echo   - src/components/PDFUpload.jsx
echo.
echo ====================================
echo  NEXT STEPS:
echo ====================================
echo.
echo 1. Make sure backend is running with MSSQL configured
echo 2. Restart frontend: npm run dev
echo 3. Open http://localhost:3000
echo.
echo NEW FEATURES:
echo  ✓ Chat history sidebar (collapsible)
echo  ✓ Session management
echo  ✓ Conversation memory
echo  ✓ PDF upload button
echo  ✓ New chat button
echo.
echo Press any key to exit...
pause >nul
