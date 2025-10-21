from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.core.config import settings
from app.core.security import setup_cors
from app.api.endpoints import chat
from app.services.pdf_loader import pdf_loader

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load all PDFs from data folder
    print("🚀 Starting LangChain PDF Chatbot...")
    pdf_loader.load_all_pdfs()
    yield
    # Shutdown
    print("👋 Shutting down...")

app = FastAPI(
    title="LangChain PDF Chatbot API",
    description="RAG-based chatbot using LangChain, Ollama and ChromaDB",
    version="2.0.0",
    lifespan=lifespan
)

# Setup CORS
setup_cors(app)

# Include routers
app.include_router(chat.router, prefix=settings.API_PREFIX, tags=["chat"])

@app.get("/")
async def root():
    return {
        "message": "LangChain PDF Chatbot API",
        "docs": "/docs",
        "version": "2.0.0",
        "framework": "LangChain",
        "ollama_model": settings.OLLAMA_MODEL
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "framework": "LangChain"}
