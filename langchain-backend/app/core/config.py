from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    # Ollama Configuration
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "MHKetbi/Unsloth_gemma3-1b-it:q4_K_M"

    # Paths
    UPLOAD_DIR: str = "../data/pdfs"
    VECTOR_DB_DIR: str = "../vectordb-langchain"

    # Text Processing
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200

    # Embeddings
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"

    # API Settings
    API_PREFIX: str = "/api"
    PORT: int = 8000

    # Database Configuration
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/qss_chatbot"

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

# Ensure directories exist
Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
Path(settings.VECTOR_DB_DIR).mkdir(parents=True, exist_ok=True)
