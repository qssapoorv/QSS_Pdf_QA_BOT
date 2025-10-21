from pydantic import BaseModel
from typing import List, Optional

class ChatRequest(BaseModel):
    question: str

class ChatResponse(BaseModel):
    answer: str
    sources: List[str] = []

class UploadResponse(BaseModel):
    filename: str
    message: str
    chunks_created: int

class DocumentInfo(BaseModel):
    filename: str
    upload_date: str
    size: int

class DocumentListResponse(BaseModel):
    documents: List[DocumentInfo]
