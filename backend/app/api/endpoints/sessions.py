from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from app.services.chat_service import chat_service

router = APIRouter()

class CreateSessionRequest(BaseModel):
    title: Optional[str] = None

class SessionResponse(BaseModel):
    id: str
    title: str
    created_at: str
    updated_at: str
    message_count: Optional[int] = 0

class UpdateTitleRequest(BaseModel):
    title: str

@router.post("/sessions", response_model=dict)
async def create_session(request: CreateSessionRequest = None):
    """Create a new chat session"""
    title = request.title if request else None
    session_id = chat_service.create_session(title)

    if not session_id:
        raise HTTPException(status_code=500, detail="Failed to create session")

    return {"session_id": session_id}

@router.get("/sessions", response_model=List[dict])
async def get_all_sessions(limit: int = 50):
    """Get all chat sessions"""
    sessions = chat_service.get_all_sessions(limit=limit)
    return sessions

@router.get("/sessions/{session_id}", response_model=dict)
async def get_session(session_id: str):
    """Get session details"""
    session = chat_service.get_session_by_id(session_id)

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    return session

@router.put("/sessions/{session_id}/title")
async def update_session_title(session_id: str, request: UpdateTitleRequest):
    """Update session title"""
    success = chat_service.update_session_title(session_id, request.title)

    if not success:
        raise HTTPException(status_code=404, detail="Session not found")

    return {"message": "Title updated successfully"}

@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    """Delete a session"""
    success = chat_service.delete_session(session_id)

    if not success:
        raise HTTPException(status_code=404, detail="Session not found")

    return {"message": "Session deleted successfully"}

@router.get("/sessions/{session_id}/messages")
async def get_session_messages(session_id: str, limit: int = 100):
    """Get all messages for a session"""
    messages = chat_service.get_messages(session_id, limit=limit)
    return {"messages": messages}
