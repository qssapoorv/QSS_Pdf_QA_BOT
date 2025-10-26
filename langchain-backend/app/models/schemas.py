from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class ChatRequest(BaseModel):
    question: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    answer: str
    sources: List[str] = []
    session_id: str

class MessageSchema(BaseModel):
    id: str
    content: str
    is_user: bool
    sources: Optional[List[str]] = []
    created_at: datetime

    class Config:
        from_attributes = True

class ChatSessionSchema(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime
    messages: List[MessageSchema] = []

    class Config:
        from_attributes = True

class ChatSessionListSchema(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime
    last_message: Optional[str] = None

class CreateSessionRequest(BaseModel):
    title: Optional[str] = "New Chat"
