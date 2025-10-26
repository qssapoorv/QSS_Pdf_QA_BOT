from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from app.core.config import settings
from typing import List

class VectorStoreService:
    def __init__(self):
        # Initialize HuggingFace embeddings
        self.embeddings = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDING_MODEL,
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )

        # Initialize Chroma vector store
        self.vectorstore = Chroma(
            persist_directory=settings.VECTOR_DB_DIR,
            embedding_function=self.embeddings,
            collection_name="pdf_documents"
        )

    def add_documents(self, documents: List, source: str):
        """Add documents to vector store"""
        self.vectorstore.add_documents(documents)
        # Note: ChromaDB automatically persists data in newer versions

    def similarity_search(self, query: str, k: int = 3):
        """Search for similar documents"""
        results = self.vectorstore.similarity_search_with_score(query, k=k)
        return results

    def has_documents(self, source: str) -> bool:
        """Check if documents from source already exist"""
        try:
            results = self.vectorstore.get(where={"source": source})
            return len(results['ids']) > 0
        except:
            return False

    def get_retriever(self, k: int = 3):
        """Get retriever for RAG chain"""
        return self.vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": k}
        )

vector_store = VectorStoreService()
