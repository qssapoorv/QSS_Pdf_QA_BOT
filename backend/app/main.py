from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.core.config import settings
from app.core.security import setup_cors
from app.api.endpoints import chat, sessions, documents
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
    description="RAG-based chatbot using LangChain, Ollama, ChromaDB with MSSQL chat history",
    version="2.1.0",
    lifespan=lifespan
)

# Setup CORS
setup_cors(app)

# Include routers
app.include_router(chat.router, prefix=settings.API_PREFIX, tags=["chat"])
app.include_router(sessions.router, prefix=settings.API_PREFIX, tags=["sessions"])
app.include_router(documents.router, prefix=settings.API_PREFIX, tags=["documents"])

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
