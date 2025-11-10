from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
from app.core.config import settings
from app.services.pdf_loader import pdf_loader
from typing import List
import os

router = APIRouter()

@router.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    Upload a PDF document and add it to the vector store
    """
    # Validate file extension
    if not file.filename.endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    try:
        # Save file to upload directory
        file_path = Path(settings.UPLOAD_DIR) / file.filename

        # Check if file already exists
        if file_path.exists():
            raise HTTPException(
                status_code=400,
                detail=f"File '{file.filename}' already exists"
            )

        # Write file
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)

        # Process and add to vector store
        pdf_loader.load_pdf(str(file_path))

        return {
            "message": "Document uploaded and processed successfully",
            "filename": file.filename,
            "path": str(file_path)
        }

    except HTTPException:
        raise
    except Exception as e:
        # Clean up file if processing failed
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(
            status_code=500,
            detail=f"Error processing document: {str(e)}"
        )

@router.get("/documents")
async def list_documents():
    """List all uploaded PDF documents"""
    try:
        pdf_dir = Path(settings.UPLOAD_DIR)
        pdf_files = list(pdf_dir.glob("*.pdf"))

        documents = [
            {
                "filename": f.name,
                "size": f.stat().st_size,
                "modified": f.stat().st_mtime
            }
            for f in pdf_files
        ]

        return {
            "count": len(documents),
            "documents": documents
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error listing documents: {str(e)}"
        )

@router.delete("/documents/{filename}")
async def delete_document(filename: str):
    """Delete a PDF document (Note: does not remove from vector store)"""
    try:
        file_path = Path(settings.UPLOAD_DIR) / filename

        if not file_path.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Document '{filename}' not found"
            )

        if not file_path.suffix == '.pdf':
            raise HTTPException(
                status_code=400,
                detail="Only PDF files can be deleted"
            )

        # Delete file
        file_path.unlink()

        return {
            "message": f"Document '{filename}' deleted successfully",
            "note": "Document removed from filesystem. Vector store still contains embeddings."
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error deleting document: {str(e)}"
        )
