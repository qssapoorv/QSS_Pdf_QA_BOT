"""
Vector Repository - Data access layer for vector store operations
Handles all ChromaDB vector database operations

NOTE: This uses LangChain's ChromaDB integration for RAG (Retrieval-Augmented Generation)
"""

from typing import List, Tuple
from langchain_core.documents import Document


class VectorRepository:
    """Repository for vector store data access operations"""

    def __init__(self, vectorstore):
        """
        Initialize repository with vector store instance

        Args:
            vectorstore: LangChain Chroma vectorstore instance
        """
        self.vectorstore = vectorstore

    def add_documents(self, documents: List[Document]) -> List[str]:
        """
        Add documents to vector store

        NOTE: This is a LangChain/RAG-specific method
        Converts documents to embeddings and stores them in ChromaDB

        Args:
            documents: List of LangChain Document objects with text and metadata

        Returns:
            List of document IDs
        """
        return self.vectorstore.add_documents(documents)

    def similarity_search(
        self,
        query: str,
        k: int = 3
    ) -> List[Tuple[Document, float]]:
        """
        Search for similar documents using semantic similarity

        NOTE: This is a LangChain/RAG-specific method
        Uses vector embeddings to find semantically similar content

        Args:
            query: Search query text
            k: Number of results to return

        Returns:
            List of (Document, similarity_score) tuples
        """
        return self.vectorstore.similarity_search_with_score(query, k=k)

    def has_documents_from_source(self, source: str) -> bool:
        """
        Check if documents from a specific source exist in vector store

        Args:
            source: Source identifier (e.g., filename)

        Returns:
            bool: True if documents exist, False otherwise
        """
        try:
            results = self.vectorstore.get(where={"source": source})
            return len(results['ids']) > 0
        except:
            return False

    def get_retriever(self, k: int = 3):
        """
        Get a LangChain retriever for RAG chain

        NOTE: This is a LangChain/RAG-specific method
        Retriever is used in the RAG pipeline to fetch relevant context

        Args:
            k: Number of documents to retrieve

        Returns:
            LangChain retriever instance
        """
        return self.vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": k}
        )

    def delete_by_source(self, source: str) -> bool:
        """
        Delete all documents from a specific source

        Args:
            source: Source identifier (e.g., filename)

        Returns:
            bool: True if deletion successful
        """
        try:
            results = self.vectorstore.get(where={"source": source})
            if results['ids']:
                self.vectorstore.delete(ids=results['ids'])
            return True
        except Exception as e:
            print(f"[ERROR] Error deleting documents: {e}")
            return False

    def get_document_count(self) -> int:
        """
        Get total number of documents in vector store

        Returns:
            int: Number of documents
        """
        try:
            results = self.vectorstore.get()
            return len(results['ids'])
        except:
            return 0

    def clear_all(self) -> bool:
        """
        Clear all documents from vector store
        WARNING: This deletes all data!

        Returns:
            bool: True if successful
        """
        try:
            results = self.vectorstore.get()
            if results['ids']:
                self.vectorstore.delete(ids=results['ids'])
            return True
        except Exception as e:
            print(f"[ERROR] Error clearing vector store: {e}")
            return False
