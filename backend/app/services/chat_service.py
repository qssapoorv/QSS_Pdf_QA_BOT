"""
Chat Service - Business logic layer for chat operations
Uses repositories for data access
"""

from typing import List, Optional, Dict
from app.core.database import db_manager
from app.repositories.session_repository import SessionRepository
from app.repositories.message_repository import MessageRepository
import json


class ChatService:
    """Service layer for chat-related business logic"""

    # ==================== Session Operations ====================

    def create_session(self, title: Optional[str] = None) -> Optional[str]:
        """
        Create a new chat session

        Args:
            title: Optional session title

        Returns:
            str: Session ID or None if error
        """
        try:
            with db_manager.get_session() as db:
                repo = SessionRepository(db)
                session = repo.create(title)
                print(f"[OK] [ChatService] Created session: {session.id}")
                return session.id
        except Exception as e:
            print(f"[ERROR] [ChatService] Error creating session: {e}")
            return None

    def get_session_by_id(self, session_id: str) -> Optional[Dict]:
        """
        Get session details by ID

        Args:
            session_id: Session UUID

        Returns:
            Dict with session details or None
        """
        try:
            with db_manager.get_session() as db:
                repo = SessionRepository(db)
                session = repo.get_by_id(session_id)

                if session:
                    return {
                        "id": session.id,
                        "title": session.title,
                        "created_at": session.created_at.isoformat(),
                        "updated_at": session.updated_at.isoformat()
                    }
                return None
        except Exception as e:
            print(f"[ERROR] [ChatService] Error getting session: {e}")
            return None

    def get_all_sessions(self, limit: int = 50) -> List[Dict]:
        """
        Get all chat sessions ordered by most recent

        Args:
            limit: Maximum number of sessions to return

        Returns:
            List of session dictionaries
        """
        try:
            with db_manager.get_session() as db:
                session_repo = SessionRepository(db)
                message_repo = MessageRepository(db)
                sessions = session_repo.get_all(limit)

                return [
                    {
                        "id": s.id,
                        "title": s.title,
                        "created_at": s.created_at.isoformat(),
                        "updated_at": s.updated_at.isoformat(),
                        "message_count": message_repo.count_by_session(s.id)
                    }
                    for s in sessions
                ]
        except Exception as e:
            print(f"[ERROR] [ChatService] Error getting sessions: {e}")
            return []

    def update_session_title(self, session_id: str, title: str) -> bool:
        """
        Update session title

        Args:
            session_id: Session UUID
            title: New title

        Returns:
            bool: True if successful
        """
        try:
            with db_manager.get_session() as db:
                repo = SessionRepository(db)
                session = repo.update_title(session_id, title)
                return session is not None
        except Exception as e:
            print(f"[ERROR] [ChatService] Error updating session title: {e}")
            return False

    def delete_session(self, session_id: str) -> bool:
        """
        Delete a chat session and all its messages

        Args:
            session_id: Session UUID

        Returns:
            bool: True if successful
        """
        try:
            with db_manager.get_session() as db:
                repo = SessionRepository(db)
                success = repo.delete(session_id)
                if success:
                    print(f"[OK] [ChatService] Deleted session: {session_id}")
                return success
        except Exception as e:
            print(f"[ERROR] [ChatService] Error deleting session: {e}")
            return False

    # ==================== Message Operations ====================

    def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        sources: Optional[List[str]] = None
    ) -> Optional[int]:
        """
        Add a message to a session

        Args:
            session_id: Session UUID
            role: Message role ('user' or 'assistant')
            content: Message content
            sources: Optional list of source documents (for RAG responses)

        Returns:
            int: Message ID or None if error
        """
        try:
            with db_manager.get_session() as db:
                session_repo = SessionRepository(db)
                message_repo = MessageRepository(db)

                # Verify session exists
                session = session_repo.get_by_id(session_id)
                if not session:
                    print(f"[ERROR] [ChatService] Session not found: {session_id}")
                    return None

                # Create message
                message = message_repo.create(session_id, role, content, sources)

                # Update session timestamp
                session_repo.update_timestamp(session_id)

                # Auto-generate title from first user message
                if role == "user":
                    session_repo.auto_generate_title(session_id, content)

                return message.id
        except Exception as e:
            print(f"[ERROR] [ChatService] Error adding message: {e}")
            return None

    def get_messages(self, session_id: str, limit: int = 100) -> List[Dict]:
        """
        Get all messages for a session

        Args:
            session_id: Session UUID
            limit: Maximum number of messages

        Returns:
            List of message dictionaries
        """
        try:
            with db_manager.get_session() as db:
                repo = MessageRepository(db)
                messages = repo.get_by_session(session_id, limit)

                return [
                    {
                        "id": m.id,
                        "role": m.role,
                        "content": m.content,
                        "sources": json.loads(m.sources) if m.sources else [],
                        "timestamp": m.timestamp.isoformat()
                    }
                    for m in messages
                ]
        except Exception as e:
            print(f"[ERROR] [ChatService] Error getting messages: {e}")
            return []

    def get_conversation_history(
        self,
        session_id: str,
        last_n: int = 10
    ) -> List[tuple]:
        """
        Get conversation history in (question, answer) format

        NOTE: This is used for LangChain conversation memory in RAG pipeline

        Args:
            session_id: Session UUID
            last_n: Number of conversation pairs to return

        Returns:
            List of (user_message, assistant_message) tuples
        """
        try:
            with db_manager.get_session() as db:
                repo = MessageRepository(db)
                return repo.get_conversation_pairs(session_id, last_n)
        except Exception as e:
            print(f"[ERROR] [ChatService] Error getting conversation history: {e}")
            return []


# Global chat service instance
chat_service = ChatService()
