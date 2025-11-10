"""
Message Repository - Data access layer for chat messages
Handles all database operations related to ChatMessage model
"""

from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.models.database import ChatMessage
from typing import List, Optional
from datetime import datetime
import json


class MessageRepository:
    """Repository for ChatMessage data access operations"""

    def __init__(self, db: Session):
        """
        Initialize repository with database session

        Args:
            db: SQLAlchemy database session
        """
        self.db = db

    def create(
        self,
        session_id: str,
        role: str,
        content: str,
        sources: Optional[List[str]] = None
    ) -> ChatMessage:
        """
        Create a new chat message

        Args:
            session_id: Parent session UUID
            role: Message role ('user' or 'assistant')
            content: Message content
            sources: Optional list of source documents (for RAG responses)

        Returns:
            ChatMessage: Created message object
        """
        message = ChatMessage(
            session_id=session_id,
            role=role,
            content=content,
            sources=json.dumps(sources) if sources else None,
            timestamp=datetime.utcnow()
        )
        self.db.add(message)
        self.db.commit()
        self.db.refresh(message)
        return message

    def get_by_id(self, message_id: int) -> Optional[ChatMessage]:
        """
        Get message by ID

        Args:
            message_id: Message ID

        Returns:
            ChatMessage or None if not found
        """
        return self.db.query(ChatMessage).filter(ChatMessage.id == message_id).first()

    def get_by_session(self, session_id: str, limit: int = 100) -> List[ChatMessage]:
        """
        Get all messages for a session in chronological order

        Args:
            session_id: Session UUID
            limit: Maximum number of messages to return

        Returns:
            List of ChatMessage objects
        """
        return self.db.query(ChatMessage)\
            .filter(ChatMessage.session_id == session_id)\
            .order_by(ChatMessage.timestamp)\
            .limit(limit)\
            .all()

    def get_conversation_pairs(
        self,
        session_id: str,
        last_n: int = 10
    ) -> List[tuple]:
        """
        Get conversation history as (question, answer) pairs
        Used for LangChain conversation memory

        Args:
            session_id: Session UUID
            last_n: Number of conversation pairs to return

        Returns:
            List of (user_message, assistant_message) tuples
        """
        messages = self.db.query(ChatMessage)\
            .filter(ChatMessage.session_id == session_id)\
            .order_by(desc(ChatMessage.timestamp))\
            .limit(last_n * 2)\
            .all()

        # Reverse to chronological order
        messages.reverse()

        # Pair user and assistant messages
        history = []
        for i in range(0, len(messages) - 1, 2):
            if messages[i].role == "user" and messages[i + 1].role == "assistant":
                history.append((messages[i].content, messages[i + 1].content))

        return history

    def delete_by_session(self, session_id: str) -> int:
        """
        Delete all messages for a session

        Args:
            session_id: Session UUID

        Returns:
            int: Number of messages deleted
        """
        count = self.db.query(ChatMessage)\
            .filter(ChatMessage.session_id == session_id)\
            .delete()
        self.db.commit()
        return count

    def count_by_session(self, session_id: str) -> int:
        """
        Count messages in a session

        Args:
            session_id: Session UUID

        Returns:
            int: Number of messages
        """
        return self.db.query(ChatMessage)\
            .filter(ChatMessage.session_id == session_id)\
            .count()
