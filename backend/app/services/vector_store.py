import chromadb
from chromadb.config import Settings
from typing import List, Dict
from app.core.config import settings
from app.services.embedding_service import embedding_service

class VectorStore:
    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=settings.VECTOR_DB_DIR,
            settings=Settings(anonymized_telemetry=False)
        )
        self.collection = self.client.get_or_create_collection(
            name="pdf_documents",
            metadata={"hnsw:space": "cosine"}
        )

    def add_documents(self, texts: List[str], filename: str) -> int:
        """Add document chunks to vector store"""
        embeddings = embedding_service.embed_texts(texts)

        ids = [f"{filename}_{i}" for i in range(len(texts))]
        metadatas = [{"source": filename, "chunk_id": i} for i in range(len(texts))]

        self.collection.add(
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )

        return len(texts)

    def search(self, query: str, n_results: int = 3) -> Dict:
        """Search for similar documents"""
        query_embedding = embedding_service.embed_query(query)

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            include=["documents", "metadatas", "distances"]
        )

        return results

    def delete_by_source(self, filename: str):
        """Delete all chunks from a specific PDF"""
        self.collection.delete(where={"source": filename})

    def get_all_sources(self) -> List[str]:
        """Get list of all unique PDF sources"""
        all_items = self.collection.get(include=["metadatas"])
        sources = set()
        if all_items['metadatas']:
            sources = {meta['source'] for meta in all_items['metadatas']}
        return list(sources)

vector_store = VectorStore()
