"""
Vector Store Service - Business logic for vector database operations
Uses LangChain and ChromaDB for RAG (Retrieval-Augmented Generation)
"""

# LangChain imports for RAG functionality
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from app.core.config import settings
from app.repositories.vector_repository import VectorRepository
from typing import List


class VectorStoreService:
    """
    Service layer for vector store operations

    NOTE: This service uses LangChain for RAG functionality
    - ChromaDB: Vector database for storing document embeddings
    - HuggingFace: Embedding model for converting text to vectors
    """

    def __init__(self):
        """
        Initialize vector store with embeddings and ChromaDB

        LangChain/RAG Components:
        1. HuggingFaceEmbeddings: Converts text to 384-dimensional vectors
        2. Chroma: Vector database for semantic similarity search
        """
        # Initialize HuggingFace embeddings for RAG
        # Model: all-MiniLM-L6-v2 - Lightweight, fast, accurate for semantic search
        self.embeddings = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDING_MODEL,
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )

        # Initialize Chroma vector store (LangChain integration)
        # This is the vector database that stores document embeddings for RAG
        self.vectorstore = Chroma(
            persist_directory=settings.VECTOR_DB_DIR,
            embedding_function=self.embeddings,
            collection_name="pdf_documents"
        )

        # Initialize repository for data access
        self.repository = VectorRepository(self.vectorstore)

    def add_documents(self, documents: List, source: str) -> List[str]:
        """
        Add documents to vector store

        NOTE: LangChain/RAG method
        Converts documents to embeddings and stores in ChromaDB

        Args:
            documents: List of LangChain Document objects
            source: Source identifier (e.g., PDF filename)

        Returns:
            List of document IDs
        """
        return self.repository.add_documents(documents)

    def similarity_search(self, query: str, k: int = 3):
        """
        Search for similar documents using semantic similarity

        NOTE: LangChain/RAG method
        Uses vector embeddings for semantic search (not keyword matching)

        Args:
            query: Search query
            k: Number of results to return

        Returns:
            List of (document, score) tuples
        """
        return self.repository.similarity_search(query, k)

    def has_documents(self, source: str) -> bool:
        """
        Check if documents from a specific source exist

        Args:
            source: Source identifier (e.g., PDF filename)

        Returns:
            bool: True if documents exist
        """
        return self.repository.has_documents_from_source(source)

    def get_retriever(self, k: int = 3):
        """
        Get a LangChain retriever for RAG pipeline

        NOTE: LangChain/RAG method
        Retriever is used in RAG chain to fetch relevant context for LLM

        Args:
            k: Number of documents to retrieve

        Returns:
            LangChain retriever instance
        """
        return self.repository.get_retriever(k)


# Global vector store service instance
vector_store = VectorStoreService()
