# QSS PDF Q&A Bot - Project Structure

## Overview
This is a full-stack RAG (Retrieval-Augmented Generation) application that allows users to ask questions about PDF documents. The system uses LangChain for RAG functionality, ChromaDB for vector storage, and MSSQL for chat history persistence.

## Technology Stack

### Backend
- **Framework**: FastAPI (Python)
- **RAG Framework**: LangChain
- **Vector Database**: ChromaDB
- **Chat History Database**: Microsoft SQL Server
- **LLM**: Ollama (local LLM)
- **Embeddings**: HuggingFace (sentence-transformers/all-MiniLM-L6-v2)

### Frontend
- **Framework**: React 18
- **Build Tool**: Vite
- **Styling**: TailwindCSS
- **HTTP Client**: Axios
- **Icons**: React Icons

---

## Project Structure

```
QSS_Pdf_QA_BOT/
├── backend/                      # FastAPI Backend
│   ├── app/
│   │   ├── api/
│   │   │   └── endpoints/       # API endpoints
│   │   │       ├── chat.py      # Chat endpoint (handles Q&A)
│   │   │       ├── sessions.py  # Session management
│   │   │       └── documents.py # PDF upload & management
│   │   ├── core/
│   │   │   ├── config.py        # Configuration settings
│   │   │   ├── database.py      # Database connection manager
│   │   │   └── security.py      # CORS configuration
│   │   ├── models/
│   │   │   └── database.py      # SQLAlchemy models (ChatSession, ChatMessage)
│   │   ├── repositories/        # Data Access Layer (Repository Pattern)
│   │   │   ├── session_repository.py   # ChatSession CRUD
│   │   │   ├── message_repository.py   # ChatMessage CRUD
│   │   │   └── vector_repository.py    # Vector store operations
│   │   ├── services/            # Business Logic Layer
│   │   │   ├── chat_service.py         # Chat business logic
│   │   │   ├── pdf_loader.py           # PDF processing (LangChain)
│   │   │   ├── rag_service.py          # RAG pipeline (LangChain)
│   │   │   └── vector_store.py         # Vector store service
│   │   └── main.py              # FastAPI application entry point
│   ├── requirements.txt         # Python dependencies
│   └── .env                     # Environment variables
│
├── frontend/                    # React Frontend
│   ├── src/
│   │   ├── api/
│   │   │   └── api.js           # API client (Axios)
│   │   ├── components/
│   │   │   ├── chat/            # Chat-related components
│   │   │   │   ├── ChatContainer.jsx   # Main chat container
│   │   │   │   ├── ChatInput.jsx       # Chat input field
│   │   │   │   ├── ChatMessage.jsx     # Message display
│   │   │   │   ├── ErrorMessage.jsx    # Error display
│   │   │   │   └── TypingIndicator.jsx # Loading indicator
│   │   │   ├── layout/          # Layout components
│   │   │   │   └── ChatHistorySidebar.jsx  # Session sidebar
│   │   │   └── common/          # Reusable components
│   │   │       └── PDFUpload.jsx       # PDF upload modal
│   │   ├── hooks/               # Custom React hooks (future)
│   │   ├── utils/               # Utility functions (future)
│   │   ├── constants/           # Constants (future)
│   │   ├── App.jsx              # Root component
│   │   └── main.jsx             # React entry point
│   ├── package.json             # Node dependencies
│   └── vite.config.js           # Vite configuration & proxy
│
├── data/
│   └── pdfs/                    # Uploaded PDF storage
│
└── vectordb-langchain/          # ChromaDB vector database storage
```

---

## Architecture Patterns

### Backend Architecture

#### 1. **Repository Pattern**
The backend follows the Repository pattern for clean separation of concerns:

```
API Endpoints → Services (Business Logic) → Repositories (Data Access) → Database
```

**Benefits:**
- **Separation of Concerns**: Data access is isolated from business logic
- **Testability**: Easy to mock repositories for unit testing
- **Maintainability**: Changes to database operations don't affect business logic
- **Extensibility**: Easy to swap databases or add new data sources

**Example Flow:**
```python
# API Endpoint (chat.py)
chat_service.add_message(session_id, "user", content)

# Service Layer (chat_service.py)
with db_manager.get_session() as db:
    repo = MessageRepository(db)
    message = repo.create(session_id, "user", content)

# Repository Layer (message_repository.py)
message = ChatMessage(session_id=session_id, role=role, content=content)
self.db.add(message)
self.db.commit()
```

#### 2. **Service Layer Pattern**
Services contain business logic and orchestrate between repositories:

- `chat_service.py`: Chat session and message management
- `rag_service.py`: RAG pipeline orchestration (LangChain)
- `vector_store.py`: Vector database operations
- `pdf_loader.py`: PDF processing and chunking

#### 3. **Dependency Injection**
Services receive their dependencies (repositories, database sessions) rather than creating them:

```python
with db_manager.get_session() as db:
    session_repo = SessionRepository(db)
    message_repo = MessageRepository(db)
    # Use repositories...
```

### Frontend Architecture

#### 1. **Component Organization**
Components are organized by feature and purpose:

- **chat/**: Chat-specific components
- **layout/**: Layout components (sidebar, header, etc.)
- **common/**: Reusable components

#### 2. **State Management**
- Uses React hooks (`useState`, `useEffect`) for state management
- Parent component (`App.jsx`) manages global state (current session, sidebar state)
- Child components receive props and callbacks

#### 3. **API Layer**
Centralized API client (`api/api.js`) with:
- Axios instance with base configuration
- Request/response interceptors for error handling
- Organized API endpoints (sessionAPI, chatAPI, documentAPI)

---

## Data Flow

### 1. **PDF Upload Flow**
```
User selects PDF → Frontend (PDFUpload.jsx)
    ↓
POST /api/documents/upload → Backend (documents.py)
    ↓
pdf_loader.load_pdf() → PDFLoader Service
    ↓
1. Extract text (PyPDFLoader - LangChain)
2. Chunk text (RecursiveCharacterTextSplitter - LangChain)
3. Generate embeddings (HuggingFace)
4. Store in ChromaDB (VectorRepository)
    ↓
PDF is now searchable!
```

### 2. **Chat Flow with RAG**
```
User sends question → Frontend (ChatContainer.jsx)
    ↓
POST /api/chat → Backend (chat.py)
    ↓
1. Create/get session (ChatService)
2. Check relevance (VectorStore similarity search)
3. Save user message (ChatService → MessageRepository)
4. Get answer (RAGService)
   ├── Retrieve relevant chunks (VectorStore - LangChain retriever)
   ├── Get conversation history (ChatService)
   ├── Build prompt with context + history
   └── Generate answer (Ollama LLM via LangChain)
5. Save assistant message (ChatService → MessageRepository)
    ↓
Response sent to frontend
```

### 3. **Session Management Flow**
```
User clicks "New Chat" → Frontend (App.jsx)
    ↓
Clear currentSession → ChatContainer resets
    ↓
User sends first message
    ↓
Backend creates new session → ChatService.create_session()
    ↓
SessionRepository.create() → Insert into MSSQL
    ↓
Session ID returned → Frontend updates
    ↓
Sidebar refreshes → Displays new session
```

---

## Key Components

### Backend

#### RAG Service (`rag_service.py`)
**Purpose**: Orchestrates the RAG pipeline using LangChain

**LangChain Components:**
- **OllamaLLM**: Local LLM for answer generation
- **PromptTemplate**: Structured prompts with context injection
- **Retriever**: Vector store retriever for fetching relevant chunks
- **LCEL (LangChain Expression Language)**: Chains components together

**Flow:**
1. Convert question to embedding
2. Retrieve top-k relevant chunks from vector store
3. Load conversation history from database
4. Build prompt with: context + history + question
5. Generate answer using LLM
6. Return answer + sources

#### PDF Loader (`pdf_loader.py`)
**Purpose**: Process PDFs for RAG

**LangChain Components:**
- **PyPDFLoader**: Extracts text from PDF
- **RecursiveCharacterTextSplitter**: Chunks text with overlap

**Chunking Strategy:**
- Chunk size: 1000 characters
- Overlap: 200 characters (preserves context at boundaries)

**Why chunking?**
1. LLMs have token limits
2. Smaller chunks = more precise semantic search
3. Overlap prevents losing context

#### Vector Store Service (`vector_store.py`)
**Purpose**: Manage vector database operations

**LangChain Components:**
- **ChromaDB (Chroma)**: Vector database
- **HuggingFaceEmbeddings**: Converts text to 384-dimensional vectors

**Operations:**
- Add documents (converts to embeddings automatically)
- Similarity search (semantic, not keyword-based)
- Get retriever for RAG pipeline

### Frontend

#### ChatContainer (`components/chat/ChatContainer.jsx`)
**Purpose**: Main chat interface

**Responsibilities:**
- Display messages
- Handle user input
- Manage session state
- Load chat history when session selected
- Send messages to backend

#### ChatHistorySidebar (`components/layout/ChatHistorySidebar.jsx`)
**Purpose**: Session management sidebar

**Features:**
- Display all chat sessions
- Create new chat
- Switch between sessions
- Delete sessions
- Collapse/expand sidebar

#### API Client (`api/api.js`)
**Purpose**: Centralized API communication

**Features:**
- Axios instance with base URL
- Request/response interceptors
- Error handling
- Organized endpoints (chat, sessions, documents)

---

## Database Schema

### MSSQL (Chat History)

**ChatSession Table:**
```sql
CREATE TABLE chat_sessions (
    id VARCHAR(36) PRIMARY KEY,
    title VARCHAR(255),
    created_at DATETIME,
    updated_at DATETIME
);
```

**ChatMessage Table:**
```sql
CREATE TABLE chat_messages (
    id INT IDENTITY(1,1) PRIMARY KEY,
    session_id VARCHAR(36) FOREIGN KEY REFERENCES chat_sessions(id),
    role VARCHAR(20),  -- 'user' or 'assistant'
    content TEXT,
    sources TEXT,      -- JSON array of source filenames
    timestamp DATETIME
);
```

### ChromaDB (Vector Store)

**Collections:**
- **pdf_documents**: Stores document chunks with embeddings

**Metadata per chunk:**
- `source`: PDF filename
- `page`: Page number (from PyPDFLoader)

---

## Configuration

### Backend (.env)
```env
# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=MHKetbi/Unsloth_gemma3-1b-it:q4_K_M

# Paths
UPLOAD_DIR=../data/pdfs
VECTOR_DB_DIR=../vectordb-langchain

# Text Processing
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# Embeddings
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# MSSQL Database
MSSQL_SERVER=localhost
MSSQL_DATABASE=QSS_ChatHistory
MSSQL_USERNAME=    # Empty for Windows Auth
MSSQL_PASSWORD=    # Empty for Windows Auth
MSSQL_DRIVER=ODBC Driver 17 for SQL Server
```

### Frontend (vite.config.js)
```javascript
export default defineConfig({
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
})
```

---

## Development Setup

### Prerequisites
1. Python 3.10+
2. Node.js 18+
3. Ollama (with model pulled)
4. Microsoft SQL Server
5. ODBC Driver 17 for SQL Server

### Backend Setup
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
cp .env.example .env    # Configure environment variables
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev  # Runs on port 3000
```

---

## API Documentation

### Chat Endpoints

**POST /api/chat**
- Send a question and get an answer
- Body: `{ "question": "...", "session_id": "..." }`
- Returns: `{ "answer": "...", "sources": [...], "session_id": "..." }`

### Session Endpoints

**POST /api/sessions**
- Create new session
- Body: `{ "title": "..." }` (optional)
- Returns: `{ "session_id": "..." }`

**GET /api/sessions**
- Get all sessions
- Query: `limit` (default: 50)
- Returns: `[{ "id": "...", "title": "...", ... }]`

**GET /api/sessions/{id}**
- Get session details
- Returns: `{ "id": "...", "title": "...", ... }`

**GET /api/sessions/{id}/messages**
- Get session messages
- Query: `limit` (default: 100)
- Returns: `{ "messages": [...] }`

**PUT /api/sessions/{id}/title**
- Update session title
- Body: `{ "title": "..." }`

**DELETE /api/sessions/{id}**
- Delete session and all messages

### Document Endpoints

**POST /api/documents/upload**
- Upload PDF
- Body: FormData with file
- Returns: `{ "message": "...", "filename": "...", "path": "..." }`

**GET /api/documents**
- List all PDFs
- Returns: `{ "count": 0, "documents": [...] }`

**DELETE /api/documents/{filename}**
- Delete PDF (Note: doesn't remove from vector store)

---

## Extension Points

### Adding New Features

#### 1. Adding a New Repository
```python
# backend/app/repositories/your_repository.py
class YourRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data):
        # Implementation
        pass
```

#### 2. Adding a New Service
```python
# backend/app/services/your_service.py
from app.core.database import db_manager
from app.repositories.your_repository import YourRepository

class YourService:
    def your_method(self):
        with db_manager.get_session() as db:
            repo = YourRepository(db)
            # Business logic
```

#### 3. Adding a New Endpoint
```python
# backend/app/api/endpoints/your_endpoint.py
from fastapi import APIRouter
from app.services.your_service import your_service

router = APIRouter()

@router.get("/your-route")
async def your_endpoint():
    return your_service.your_method()
```

Then register in `main.py`:
```python
from app.api.endpoints import your_endpoint
app.include_router(your_endpoint.router, prefix="/api", tags=["your-tag"])
```

#### 4. Adding a New Frontend Component
```jsx
// frontend/src/components/[category]/YourComponent.jsx
import React from 'react';

const YourComponent = ({ props }) => {
  return <div>Your component</div>;
};

export default YourComponent;
```

---

## Troubleshooting

### Common Issues

**1. Backend won't start**
- Check Python version (`python --version`)
- Verify virtual environment is activated
- Check `.env` file exists and is configured
- Verify MSSQL connection (run a test query)

**2. Frontend won't connect to backend**
- Check backend is running on port 8000
- Verify Vite proxy configuration
- Check browser console for CORS errors

**3. PDF upload fails**
- Check `data/pdfs` directory exists
- Verify file permissions
- Check PDF file is not corrupted
- Monitor backend logs for errors

**4. Chat responses are slow**
- Check Ollama is running (`ollama list`)
- Verify model is downloaded
- Consider using a smaller/faster model
- Check system resources (RAM, CPU)

**5. Vector search returns no results**
- Verify PDFs are loaded (check backend startup logs)
- Check `vectordb-langchain` directory has data
- Try re-uploading PDFs
- Check embedding model is loaded

---

## Performance Optimization

### Backend
- Use connection pooling for database (already configured)
- Implement caching for frequently accessed sessions
- Optimize chunk size for your use case
- Consider batch processing for multiple PDFs

### Frontend
- Implement virtual scrolling for long chat histories
- Add pagination for sessions sidebar
- Implement debouncing for search/filter
- Lazy load components

### RAG Pipeline
- Adjust `k` value in retriever (currently 3)
- Tune chunk size and overlap
- Experiment with different embedding models
- Consider re-ranking retrieved chunks

---

## Security Considerations

- Never commit `.env` files
- Use environment variables for sensitive data
- Implement authentication (currently not implemented)
- Sanitize file uploads
- Validate user input
- Implement rate limiting
- Use HTTPS in production
- Secure MSSQL connection (use encryption)

---

## Future Enhancements

- [ ] User authentication and authorization
- [ ] Multi-user support with access control
- [ ] Document collections/folders
- [ ] Advanced search filters
- [ ] Export chat history
- [ ] Support for more document types (DOCX, TXT, etc.)
- [ ] Streaming responses
- [ ] Voice input/output
- [ ] Mobile app
- [ ] Admin dashboard
- [ ] Analytics and usage tracking
- [ ] Vector store management UI
