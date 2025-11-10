"""
Database Manager - Handles database connections and provides repository instances
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.core.config import settings
from app.models.database import Base
from contextlib import contextmanager


class DatabaseManager:
    """Manages database connections and session lifecycle"""

    def __init__(self):
        """Initialize database connection and session factory"""
        self.engine = None
        self.SessionLocal = None
        self._initialize()

    def _initialize(self):
        """Create engine, session factory, and database tables"""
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
            print("[OK] [Database] Connection established and tables created")

        except Exception as e:
            print(f"[ERROR] [Database] Initialization error: {e}")
            print("[WARNING] [Database] Chat history will not be persisted")

    @contextmanager
    def get_session(self):
        """
        Get a database session with automatic cleanup

        Usage:
            with db_manager.get_session() as session:
                # Use session here
                pass

        Yields:
            Session: SQLAlchemy database session
        """
        if self.SessionLocal is None:
            raise Exception("Database not initialized")

        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def create_session(self) -> Session:
        """
        Create a new database session (manual management)

        Warning: Must call session.close() when done!
        Prefer using get_session() context manager instead.

        Returns:
            Session: SQLAlchemy database session
        """
        if self.SessionLocal is None:
            raise Exception("Database not initialized")
        return self.SessionLocal()


# Global database manager instance
db_manager = DatabaseManager()
