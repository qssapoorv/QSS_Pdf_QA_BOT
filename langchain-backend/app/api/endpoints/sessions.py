from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from typing import List
from app.db.database import get_db
from app.db.models import ChatSession, Message
from app.models.schemas import (
    ChatSessionSchema,
    ChatSessionListSchema,
    CreateSessionRequest
)
import json

router = APIRouter()

@router.get("/sessions", response_model=List[ChatSessionListSchema])
async def get_all_sessions(db: AsyncSession = Depends(get_db)):
    """Get all chat sessions with their last message"""
    result = await db.execute(
        select(ChatSession).order_by(ChatSession.updated_at.desc())
    )
    sessions = result.scalars().all()

    session_list = []
    for session in sessions:
        last_message = None
        if session.messages:
            # Get the last user message
            user_messages = [msg for msg in session.messages if msg.is_user]
            if user_messages:
                last_message = user_messages[-1].content[:50] + "..." if len(user_messages[-1].content) > 50 else user_messages[-1].content

        session_list.append(ChatSessionListSchema(
            id=session.id,
            title=session.title,
            created_at=session.created_at,
            updated_at=session.updated_at,
            last_message=last_message
        ))

    return session_list

@router.get("/sessions/{session_id}", response_model=ChatSessionSchema)
async def get_session(session_id: str, db: AsyncSession = Depends(get_db)):
    """Get a specific chat session with all messages"""
    result = await db.execute(
        select(ChatSession).where(ChatSession.id == session_id)
    )
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Parse sources JSON for each message
    messages_data = []
    for msg in session.messages:
        sources = []
        if msg.sources:
            try:
                sources = json.loads(msg.sources)
            except:
                sources = []

        messages_data.append({
            "id": msg.id,
            "content": msg.content,
            "is_user": msg.is_user,
            "sources": sources,
            "created_at": msg.created_at
        })

    return ChatSessionSchema(
        id=session.id,
        title=session.title,
        created_at=session.created_at,
        updated_at=session.updated_at,
        messages=messages_data
    )

@router.post("/sessions", response_model=ChatSessionSchema)
async def create_session(
    request: CreateSessionRequest,
    db: AsyncSession = Depends(get_db)
):
    """Create a new chat session"""
    new_session = ChatSession(title=request.title)
    db.add(new_session)
    await db.commit()
    await db.refresh(new_session)

    return ChatSessionSchema(
        id=new_session.id,
        title=new_session.title,
        created_at=new_session.created_at,
        updated_at=new_session.updated_at,
        messages=[]
    )

@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str, db: AsyncSession = Depends(get_db)):
    """Delete a chat session and all its messages"""
    result = await db.execute(
        select(ChatSession).where(ChatSession.id == session_id)
    )
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    await db.delete(session)
    await db.commit()

    return {"message": "Session deleted successfully"}

@router.put("/sessions/{session_id}/title")
async def update_session_title(
    session_id: str,
    request: CreateSessionRequest,
    db: AsyncSession = Depends(get_db)
):
    """Update session title"""
    result = await db.execute(
        select(ChatSession).where(ChatSession.id == session_id)
    )
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    session.title = request.title
    await db.commit()

    return {"message": "Title updated successfully", "title": session.title}
