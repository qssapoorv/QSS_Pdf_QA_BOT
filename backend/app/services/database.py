from sqlalchemy import create_engine, desc
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError
from app.core.config import settings
from app.models.database import Base, ChatSession, ChatMessage
from typing import List, Optional, Dict
from datetime import datetime
import json
import uuid

class DatabaseService:
    """Service for managing chat history in MSSQL database"""

    def __init__(self):
        """Initialize database connection"""
        self.engine = None
        self.SessionLocal = None
        self._initialize_db()

    def _initialize_db(self):
        """Create engine and session factory"""
        try:
            # Create SQLAlchemy engine
            self.engine = create_engine(
                settings.DATABASE_URL,
                echo=False,  # Set to True for SQL debugging
                pool_pre_ping=True,  # Verify connections before using
                pool_recycle=3600,  # Recycle connections after 1 hour
            )

            # Create session factory
            self.SessionLocal = sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self.engine
            )

            # Create tables if they don't exist
            Base.metadata.create_all(bind=self.engine)
            print("[OK] Database connection established and tables created")

        except Exception as e:
            print(f"[ERROR] Database initialization error: {e}")
            print("[WARNING] Chat history will not be persisted")

    def get_session(self) -> Session:
        """Get a new database session"""
        if self.SessionLocal is None:
            raise Exception("Database not initialized")
        return self.SessionLocal()

    # ==================== Session Management ====================

    def create_session(self, title: Optional[str] = None) -> Optional[str]:
        """Create a new chat session"""
        try:
            db = self.get_session()
            session_id = str(uuid.uuid4())

            new_session = ChatSession(
                id=session_id,
                title=title or "New Chat",
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )

            db.add(new_session)
            db.commit()
            db.close()

            print(f"[OK] Created session: {session_id}")
            return session_id

        except Exception as e:
            print(f"[ERROR] Error creating session: {e}")
            return None

    def get_session_by_id(self, session_id: str) -> Optional[Dict]:
        """Get session details by ID"""
        try:
            db = self.get_session()
            session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
            db.close()

            if session:
                return {
                    "id": session.id,
                    "title": session.title,
                    "created_at": session.created_at.isoformat(),
                    "updated_at": session.updated_at.isoformat()
                }
            return None

        except Exception as e:
            print(f"[ERROR] Error getting session: {e}")
            return None

    def get_all_sessions(self, limit: int = 50) -> List[Dict]:
        """Get all chat sessions, ordered by most recent"""
        try:
            db = self.get_session()
            sessions = db.query(ChatSession)\
                .order_by(desc(ChatSession.updated_at))\
                .limit(limit)\
                .all()
            db.close()

            return [
                {
                    "id": s.id,
                    "title": s.title,
                    "created_at": s.created_at.isoformat(),
                    "updated_at": s.updated_at.isoformat(),
                    "message_count": len(s.messages) if hasattr(s, 'messages') else 0
                }
                for s in sessions
            ]

        except Exception as e:
            print(f"[ERROR] Error getting sessions: {e}")
            return []

    def update_session_title(self, session_id: str, title: str) -> bool:
        """Update session title"""
        try:
            db = self.get_session()
            session = db.query(ChatSession).filter(ChatSession.id == session_id).first()

            if session:
                session.title = title
                session.updated_at = datetime.utcnow()
                db.commit()
                db.close()
                return True

            db.close()
            return False

        except Exception as e:
            print(f"[ERROR] Error updating session title: {e}")
            return False

    def delete_session(self, session_id: str) -> bool:
        """Delete a chat session and all its messages"""
        try:
            db = self.get_session()
            session = db.query(ChatSession).filter(ChatSession.id == session_id).first()

            if session:
                db.delete(session)
                db.commit()
                db.close()
                print(f"[OK] Deleted session: {session_id}")
                return True

            db.close()
            return False

        except Exception as e:
            print(f"[ERROR] Error deleting session: {e}")
            return False

    # ==================== Message Management ====================

    def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        sources: Optional[List[str]] = None
    ) -> Optional[int]:
        """Add a message to a session"""
        try:
            db = self.get_session()

            # Verify session exists
            session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
            if not session:
                db.close()
                print(f"[ERROR] Session not found: {session_id}")
                return None

            # Create message
            message = ChatMessage(
                session_id=session_id,
                role=role,
                content=content,
                sources=json.dumps(sources) if sources else None,
                timestamp=datetime.utcnow()
            )

            db.add(message)

            # Update session's updated_at
            session.updated_at = datetime.utcnow()

            # Auto-generate title from first user message
            if role == "user" and (session.title == "New Chat" or not session.title):
                # Use first 50 chars of first message as title
                session.title = content[:50] + ("..." if len(content) > 50 else "")

            db.commit()
            message_id = message.id
            db.close()

            return message_id

        except Exception as e:
            print(f"[ERROR] Error adding message: {e}")
            return None

    def get_messages(self, session_id: str, limit: int = 100) -> List[Dict]:
        """Get all messages for a session"""
        try:
            db = self.get_session()
            messages = db.query(ChatMessage)\
                .filter(ChatMessage.session_id == session_id)\
                .order_by(ChatMessage.timestamp)\
                .limit(limit)\
                .all()
            db.close()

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
            print(f"[ERROR] Error getting messages: {e}")
            return []

    def get_conversation_history(
        self,
        session_id: str,
        last_n: int = 10
    ) -> List[tuple]:
        """Get conversation history in (question, answer) format for LangChain memory"""
        try:
            db = self.get_session()
            messages = db.query(ChatMessage)\
                .filter(ChatMessage.session_id == session_id)\
                .order_by(desc(ChatMessage.timestamp))\
                .limit(last_n * 2)\
                .all()
            db.close()

            # Reverse to chronological order
            messages.reverse()

            # Pair user and assistant messages
            history = []
            for i in range(0, len(messages) - 1, 2):
                if messages[i].role == "user" and messages[i + 1].role == "assistant":
                    history.append((messages[i].content, messages[i + 1].content))

            return history

        except Exception as e:
            print(f"[ERROR] Error getting conversation history: {e}")
            return []


# Global database service instance
db_service = DatabaseService()
