from pydantic_settings import BaseSettings
from pathlib import Path
from urllib.parse import quote_plus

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

    # MSSQL Database Configuration
    MSSQL_SERVER: str = "localhost"
    MSSQL_DATABASE: str = "QSS_ChatHistory"
    MSSQL_USERNAME: str = ""  # Empty for Windows Authentication
    MSSQL_PASSWORD: str = ""  # Empty for Windows Authentication
    MSSQL_DRIVER: str = "ODBC Driver 17 for SQL Server"

    @property
    def DATABASE_URL(self) -> str:
        """Generate MSSQL connection string for SQLAlchemy"""
        # Use Windows Authentication if username is empty, otherwise use SQL Server Authentication
        if not self.MSSQL_USERNAME or self.MSSQL_USERNAME == "":
            # Windows Authentication (Trusted Connection)
            params = quote_plus(
                f"DRIVER={{{self.MSSQL_DRIVER}}};"
                f"SERVER={self.MSSQL_SERVER};"
                f"DATABASE={self.MSSQL_DATABASE};"
                f"Trusted_Connection=yes;"
                f"TrustServerCertificate=yes;"
            )
        else:
            # SQL Server Authentication
            params = quote_plus(
                f"DRIVER={{{self.MSSQL_DRIVER}}};"
                f"SERVER={self.MSSQL_SERVER};"
                f"DATABASE={self.MSSQL_DATABASE};"
                f"UID={self.MSSQL_USERNAME};"
                f"PWD={self.MSSQL_PASSWORD};"
                f"TrustServerCertificate=yes;"
            )
        return f"mssql+pyodbc:///?odbc_connect={params}"

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

# Ensure directories exist
Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
Path(settings.VECTOR_DB_DIR).mkdir(parents=True, exist_ok=True)
