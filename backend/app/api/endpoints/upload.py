from fastapi import APIRouter, UploadFile, File, HTTPException
from app.models.schemas import UploadResponse
from app.services.pdf_processor import pdf_processor
from app.services.vector_store import vector_store
from app.core.config import settings
import os
from pathlib import Path

router = APIRouter()

@router.post("/upload", response_model=UploadResponse)
async def upload_pdf(file: UploadFile = File(...)):
    """Upload and process a PDF file"""

    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    # Save file
    file_path = os.path.join(settings.UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    try:
        # Process PDF
        chunks = pdf_processor.process_pdf(file_path)

        # Store in vector database
        chunks_created = vector_store.add_documents(chunks, file.filename)

        return UploadResponse(
            filename=file.filename,
            message="PDF processed successfully",
            chunks_created=chunks_created
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")
