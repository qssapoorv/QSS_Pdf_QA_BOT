"""
Session Repository - Data access layer for chat sessions
Handles all database operations related to ChatSession model
"""

from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.models.database import ChatSession
from typing import List, Optional
from datetime import datetime
import uuid


class SessionRepository:
    """Repository for ChatSession data access operations"""

    def __init__(self, db: Session):
        """
        Initialize repository with database session

        Args:
            db: SQLAlchemy database session
        """
        self.db = db

    def create(self, title: Optional[str] = None) -> ChatSession:
        """
        Create a new chat session

        Args:
            title: Optional session title, defaults to "New Chat"

        Returns:
            ChatSession: Created session object
        """
        session_id = str(uuid.uuid4())
        new_session = ChatSession(
            id=session_id,
            title=title or "New Chat",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        self.db.add(new_session)
        self.db.commit()
        self.db.refresh(new_session)
        return new_session

    def get_by_id(self, session_id: str) -> Optional[ChatSession]:
        """
        Get session by ID

        Args:
            session_id: Session UUID

        Returns:
            ChatSession or None if not found
        """
        return self.db.query(ChatSession).filter(ChatSession.id == session_id).first()

    def get_all(self, limit: int = 50) -> List[ChatSession]:
        """
        Get all sessions ordered by most recent

        Args:
            limit: Maximum number of sessions to return

        Returns:
            List of ChatSession objects
        """
        return self.db.query(ChatSession)\
            .order_by(desc(ChatSession.updated_at))\
            .limit(limit)\
            .all()

    def update_title(self, session_id: str, title: str) -> Optional[ChatSession]:
        """
        Update session title

        Args:
            session_id: Session UUID
            title: New title

        Returns:
            Updated ChatSession or None if not found
        """
        session = self.get_by_id(session_id)
        if session:
            session.title = title
            session.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(session)
        return session

    def update_timestamp(self, session_id: str) -> Optional[ChatSession]:
        """
        Update session's updated_at timestamp

        Args:
            session_id: Session UUID

        Returns:
            Updated ChatSession or None if not found
        """
        session = self.get_by_id(session_id)
        if session:
            session.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(session)
        return session

    def delete(self, session_id: str) -> bool:
        """
        Delete a chat session and all its messages (cascade)

        Args:
            session_id: Session UUID

        Returns:
            bool: True if deleted, False if not found
        """
        session = self.get_by_id(session_id)
        if session:
            self.db.delete(session)
            self.db.commit()
            return True
        return False

    def auto_generate_title(self, session_id: str, content: str) -> Optional[ChatSession]:
        """
        Auto-generate title from first message content

        Args:
            session_id: Session UUID
            content: Message content to generate title from

        Returns:
            Updated ChatSession or None if not found
        """
        session = self.get_by_id(session_id)
        if session and (session.title == "New Chat" or not session.title):
            session.title = content[:50] + ("..." if len(content) > 50 else "")
            session.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(session)
        return session
