# QSS PDF Q&A Bot

AI-powered chatbot that answers questions about your PDF documents using RAG (Retrieval-Augmented Generation).

## Features

- 📄 **PDF Upload & Processing**: Upload PDFs and automatically index them for search
- 💬 **Intelligent Q&A**: Ask questions in natural language and get accurate answers
- 🧠 **RAG Pipeline**: Uses LangChain for context-aware responses
- 📚 **Chat History**: Persistent conversation history with session management
- 🔍 **Semantic Search**: Vector-based search using ChromaDB
- 🎯 **Source Attribution**: See which documents were used to answer
- 🚀 **Local LLM**: Runs entirely locally using Ollama

## Technology Stack

**Backend:**
- FastAPI + LangChain
- ChromaDB (Vector Database)
- Microsoft SQL Server (Chat History)
- Ollama (Local LLM)
- HuggingFace Embeddings

**Frontend:**
- React 18 + Vite
- TailwindCSS
- Axios

## Quick Start

### Prerequisites

1. **Python 3.10+**
2. **Node.js 18+**
3. **Ollama** - [Install Ollama](https://ollama.ai/)
   ```bash
   # Pull the model
   ollama pull MHKetbi/Unsloth_gemma3-1b-it:q4_K_M
   ```
4. **Microsoft SQL Server**
5. **ODBC Driver 17 for SQL Server**

### Installation

#### 1. Clone the repository
```bash
git clone <repository-url>
cd QSS_Pdf_QA_BOT
```

#### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Run backend
uvicorn app.main:app --reload --port 8000
```

#### 3. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Run frontend
npm run dev  # Runs on http://localhost:3000
```

#### 4. Database Setup

The application will automatically create the required tables on first run. Ensure your SQL Server is running and accessible with the credentials in `.env`.

### Configuration

Create a `.env` file in the `backend` directory:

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
MSSQL_USERNAME=      # Leave empty for Windows Authentication
MSSQL_PASSWORD=      # Leave empty for Windows Authentication
MSSQL_DRIVER=ODBC Driver 17 for SQL Server

# API Settings
API_PREFIX=/api
PORT=8000
```

## Usage

1. **Start the application**
   - Backend: `http://localhost:8000`
   - Frontend: `http://localhost:3000`
   - API Docs: `http://localhost:8000/docs`

2. **Upload PDFs**
   - Click the "Upload PDF" button in the bottom-right corner
   - Select a PDF file (max 50MB)
   - Wait for processing (will appear in sidebar when ready)

3. **Ask Questions**
   - Type your question in the chat input
   - System will search relevant PDF content
   - Get answers with source attribution

4. **Manage Sessions**
   - Create new chat sessions with "New Chat" button
   - Switch between previous conversations
   - Auto-saved chat history

## Project Structure

```
QSS_Pdf_QA_BOT/
├── backend/          # FastAPI Backend
│   ├── app/
│   │   ├── api/endpoints/     # API routes
│   │   ├── core/              # Configuration & database
│   │   ├── models/            # Database models
│   │   ├── repositories/      # Data access layer
│   │   └── services/          # Business logic & RAG
│   └── requirements.txt
│
├── frontend/         # React Frontend
│   ├── src/
│   │   ├── api/              # API client
│   │   ├── components/       # React components
│   │   │   ├── chat/         # Chat components
│   │   │   ├── layout/       # Layout components
│   │   │   └── common/       # Reusable components
│   │   └── App.jsx
│   └── package.json
│
├── data/pdfs/        # Uploaded PDFs
└── vectordb-langchain/  # ChromaDB storage
```

See [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) for detailed architecture documentation.

## API Endpoints

### Chat
- `POST /api/chat` - Send message and get response
- `GET /api/sessions` - List all chat sessions
- `POST /api/sessions` - Create new session
- `GET /api/sessions/{id}/messages` - Get session messages
- `DELETE /api/sessions/{id}` - Delete session

### Documents
- `POST /api/documents/upload` - Upload PDF
- `GET /api/documents` - List all documents
- `DELETE /api/documents/{filename}` - Delete document

Full API documentation: `http://localhost:8000/docs`

## Architecture

### RAG Pipeline Flow

```
User Question
    ↓
1. Semantic Search (Vector DB)
    ├── Convert question to embedding
    ├── Search similar chunks in ChromaDB
    └── Return top-k relevant chunks
    ↓
2. Context Building
    ├── Retrieve conversation history
    ├── Build prompt with context + history
    └── Add instructions
    ↓
3. LLM Generation
    ├── Send prompt to Ollama
    ├── Generate answer based on context
    └── Return answer + sources
    ↓
Response to User
```

### Repository Pattern

```
API Endpoints (FastAPI)
    ↓
Services (Business Logic)
    ↓
Repositories (Data Access)
    ↓
Database (MSSQL / ChromaDB)
```

**Benefits:**
- Clean separation of concerns
- Easy to test and maintain
- Extensible and scalable

## Development

### Backend Development
```bash
cd backend
venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
```

### Frontend Development
```bash
cd frontend
npm run dev
```

### Running Tests (Future)
```bash
# Backend
pytest

# Frontend
npm test
```

## Troubleshooting

### Backend won't start
- Verify Python version: `python --version`
- Check virtual environment is activated
- Verify `.env` configuration
- Test MSSQL connection

### Frontend can't connect
- Backend must be running on port 8000
- Check Vite proxy configuration
- Clear browser cache

### PDF upload fails
- Check `data/pdfs` directory exists
- Verify file permissions
- Ensure PDF is not corrupted
- Check backend logs for errors

### No search results
- Verify PDFs are loaded (check startup logs)
- Re-upload PDFs if needed
- Check ChromaDB directory has data

### Slow responses
- Check Ollama is running: `ollama list`
- Consider using a faster/smaller model
- Check system resources (RAM/CPU)

## Performance Tips

- **Chunk Size**: Adjust `CHUNK_SIZE` in `.env` for your documents
- **Retrieval Count**: Modify `k=3` in `vector_store.py` to retrieve more/fewer chunks
- **Model Selection**: Use smaller models for faster responses
- **Database Indexing**: Add indexes to frequently queried columns

## Security

- Never commit `.env` files
- Use environment variables for secrets
- Implement authentication (not included)
- Sanitize file uploads
- Validate user input
- Use HTTPS in production

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Write/update tests
5. Submit a pull request

## License

[Your License Here]

## Support

For issues and questions:
- Open an issue on GitHub
- Check [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) for detailed documentation
- Review API docs at `http://localhost:8000/docs`

## Roadmap

- [ ] User authentication
- [ ] Multi-user support
- [ ] Document folders/collections
- [ ] Support for more file types
- [ ] Streaming responses
- [ ] Mobile app
- [ ] Admin dashboard
- [ ] Export functionality
- [ ] Advanced analytics

---

**Built with ❤️ using FastAPI, React, LangChain, and Ollama**
