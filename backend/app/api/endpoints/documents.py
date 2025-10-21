from fastapi import APIRouter, HTTPException
from app.models.schemas import DocumentListResponse, DocumentInfo
from app.services.vector_store import vector_store
from app.core.config import settings
import os
from datetime import datetime

router = APIRouter()

@router.get("/documents", response_model=DocumentListResponse)
async def list_documents():
    """Get list of uploaded PDFs"""

    try:
        sources = vector_store.get_all_sources()
        documents = []

        for filename in sources:
            file_path = os.path.join(settings.UPLOAD_DIR, filename)
            if os.path.exists(file_path):
                stat = os.stat(file_path)
                documents.append(DocumentInfo(
                    filename=filename,
                    upload_date=datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    size=stat.st_size
                ))

        return DocumentListResponse(documents=documents)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing documents: {str(e)}")

@router.delete("/documents/{filename}")
async def delete_document(filename: str):
    """Delete a PDF and its embeddings"""

    try:
        # Delete from vector store
        vector_store.delete_by_source(filename)

        # Delete file
        file_path = os.path.join(settings.UPLOAD_DIR, filename)
        if os.path.exists(file_path):
            os.remove(file_path)

        return {"message": f"Document {filename} deleted successfully"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting document: {str(e)}")
