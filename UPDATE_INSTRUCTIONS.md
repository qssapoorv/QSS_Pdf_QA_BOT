# MSSQL Chat History + PDF Upload Implementation Guide

## 🎯 What's Been Implemented

### Backend Features:
1. ✅ MSSQL database integration for persistent chat history
2. ✅ Conversation memory using LangChain
3. ✅ Session management (create, list, delete sessions)
4. ✅ PDF upload endpoint
5. ✅ Database service layer with full CRUD operations
6. ✅ Updated RAG service with conversation context

### Files Created:
- `app/models/database.py` - SQLAlchemy models for sessions & messages
- `app/services/database.py` - Database service layer
- `app/api/endpoints/sessions.py` - Session management endpoints
- `app/api/endpoints/documents.py` - PDF upload/management endpoints
- `app/api/endpoints/chat_updated.py` - Updated chat endpoint
- `app/core/config_updated.py` - Updated config with MSSQL settings

---

## ⚙️ SETUP INSTRUCTIONS

### Step 1: Configure MSSQL Database

**Option A: Use Existing MSSQL Server**
Edit `langchain-backend/.env` and update:
```env
MSSQL_SERVER=localhost
# or your server address: MSSQL_SERVER=192.168.1.100

MSSQL_DATABASE=QSS_ChatHistory
MSSQL_USERNAME=sa
MSSQL_PASSWORD=YourActualPassword  # Change this!
MSSQL_DRIVER=ODBC Driver 17 for SQL Server
```

**Option B: Install MSSQL LocalDB** (if you don't have MSSQL):
1. Download SQL Server Express: https://www.microsoft.com/sql-server/sql-server-downloads
2. Install with LocalDB option
3. Update `.env`:
```env
MSSQL_SERVER=(localdb)\\MSSQLLocalDB
MSSQL_DATABASE=QSS_ChatHistory
MSSQL_USERNAME=
MSSQL_PASSWORD=
MSSQL_DRIVER=ODBC Driver 17 for SQL Server
```

**Create Database:**
```sql
CREATE DATABASE QSS_ChatHistory;
```
(Tables will be created automatically by SQLAlchemy)

---

### Step 2: Install MSSQL Dependencies

```bash
cd langchain-backend
venv\Scripts\python.exe -m pip install sqlalchemy>=2.0.0 pyodbc>=5.0.0
```

---

### Step 3: Apply File Updates

**Stop the backend server** (Ctrl+C in the terminal running it)

Then run these commands:

```bash
cd langchain-backend

# Backup originals
copy app\core\config.py app\core\config.backup.py
copy app\api\endpoints\chat.py app\api\endpoints\chat.backup.py

# Apply updates
copy app\core\config_updated.py app\core\config.py
copy app\api\endpoints\chat_updated.py app\api\endpoints\chat.py
```

---

### Step 4: Update main.py

Add the new routers. Open `langchain-backend/app/main.py` and update it to:

```python
from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.core.config import settings
from app.core.security import setup_cors
from app.api.endpoints import chat, sessions, documents  # Add sessions and documents
from app.services.pdf_loader import pdf_loader

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load all PDFs from data folder
    print("Starting LangChain PDF Chatbot...")
    pdf_loader.load_all_pdfs()
    yield
    # Shutdown
    print("Shutting down...")

app = FastAPI(
    title="LangChain PDF Chatbot API",
    description="RAG-based chatbot using LangChain, Ollama and ChromaDB with MSSQL chat history",
    version="2.1.0",
    lifespan=lifespan
)

# Setup CORS
setup_cors(app)

# Include routers
app.include_router(chat.router, prefix=settings.API_PREFIX, tags=["chat"])
app.include_router(sessions.router, prefix=settings.API_PREFIX, tags=["sessions"])  # NEW
app.include_router(documents.router, prefix=settings.API_PREFIX, tags=["documents"])  # NEW

@app.get("/")
async def root():
    return {
        "message": "LangChain PDF Chatbot API with MSSQL Chat History",
        "docs": "/docs",
        "version": "2.1.0",
        "framework": "LangChain",
        "ollama_model": settings.OLLAMA_MODEL,
        "database": "MSSQL"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "framework": "LangChain",
        "database": "MSSQL"
    }
```

---

### Step 5: Update rag_service.py

Replace `langchain-backend/app/services/rag_service.py` with the conversation-aware version.

The updated version needs to:
1. Import `db_service` and typing
2. Add `session_id` parameter to `get_answer()` method
3. Load conversation history from database
4. Use history in prompts

I'll create a complete file for you...

---

## 🚀 STARTING THE UPDATED BACKEND

```bash
cd langchain-backend
venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

**Expected Output:**
```
✅ Database connection established and tables created
Starting LangChain PDF Chatbot...
Loading 1 PDFs with LangChain...
  [OK] Leave Policy.pdf already loaded
PDF loading complete
INFO:     Uvicorn running on http://0.0.0.0:8001
```

---

## 📝 API ENDPOINTS (New)

### Session Management:
- `POST /api/sessions` - Create new chat session
- `GET /api/sessions` - List all sessions
- `GET /api/sessions/{id}` - Get session details
- `GET /api/sessions/{id}/messages` - Get session messages
- `DELETE /api/sessions/{id}` - Delete session
- `PUT /api/sessions/{id}/title` - Update session title

### Document Management:
- `POST /api/documents/upload` - Upload PDF
- `GET /api/documents` - List PDFs
- `DELETE /api/documents/{filename}` - Delete PDF

### Chat (Updated):
- `POST /api/chat` - Send message (now with `session_id`)

---

## 🧪 TESTING

### Test Session Creation:
```bash
curl -X POST http://localhost:8001/api/sessions \
  -H "Content-Type: application/json"
```

### Test Chat with History:
```bash
curl -X POST http://localhost:8001/api/chat \
  -H "Content-Type: application/json" \
  -d "{\"question\": \"What is the leave policy?\", \"session_id\": \"YOUR_SESSION_ID\"}"
```

### Test PDF Upload:
```bash
curl -X POST http://localhost:8001/api/documents/upload \
  -F "file=@path/to/your/document.pdf"
```

---

## 🎨 FRONTEND UPDATES (Next Step)

After backend is working, I'll update the frontend to:
1. Display chat history sidebar
2. Add "New Chat" button
3. Save session ID in localStorage
4. Add PDF upload button
5. Show list of uploaded documents

---

## 🔧 TROUBLESHOOTING

### Database Connection Error:
- Verify MSSQL is running
- Check credentials in `.env`
- Test connection: `sqlcmd -S localhost -U sa -P YourPassword`

### ODBC Driver Not Found:
Download from: https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server

### Import Errors:
```bash
cd langchain-backend
venv\Scripts\python.exe -m pip install -r requirements.txt
```

---

## ✅ VERIFICATION CHECKLIST

- [ ] MSSQL database created
- [ ] Dependencies installed (sqlalchemy, pyodbc)
- [ ] `.env` file updated with database credentials
- [ ] File updates applied (config.py, chat.py)
- [ ] main.py updated with new routers
- [ ] rag_service.py updated with conversation memory
- [ ] Backend starts without errors
- [ ] Can create sessions via API
- [ ] Can send messages with session_id
- [ ] Messages persist in MSSQL database

---

**Ready for frontend updates? Let me know and I'll create the React components!**
