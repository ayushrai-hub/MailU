"""
Database session management and connection utilities.

This module provides database engine creation, session factory,
and context managers for database operations.
"""

from contextlib import contextmanager
from typing import Generator
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.engine import Engine

from src.models.email_models import Base


def get_engine(database_url: str = "sqlite:///./mailu.db") -> Engine:
    """
    Create database engine.
    
    Args:
        database_url: Database connection URL (default: SQLite)
        
    Returns:
        SQLAlchemy engine instance
    """
    connect_args = {}
    if "sqlite" in database_url:
        # SQLite-specific settings
        connect_args = {
            "check_same_thread": False,  # Allow multi-threaded access
            "timeout": 20  # Connection timeout in seconds
        }
    
    engine = create_engine(
        database_url,
        connect_args=connect_args,
        echo=False,  # Set to True for SQL debug logging
        pool_pre_ping=True,  # Verify connections before using
        pool_recycle=3600,  # Recycle connections after 1 hour
        pool_size=10,  # Maximum number of connections in the pool
        max_overflow=5,  # Maximum overflow connections
        pool_timeout=30,  # Timeout for getting a connection from the pool (seconds)
    )
    
    # Enable foreign key constraints for SQLite
    if "sqlite" in database_url:
        @event.listens_for(engine, "connect")
        def set_sqlite_pragma(dbapi_conn, connection_record):
            """Enable foreign key constraints for SQLite."""
            cursor = dbapi_conn.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()
    
    return engine


def get_session_local(engine: Engine) -> sessionmaker:
    """
    Create session factory from engine.
    
    Args:
        engine: SQLAlchemy engine instance
        
    Returns:
        Session factory (sessionmaker)
    """
    return sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )


@contextmanager
def get_db_session(database_url: str = "sqlite:///./mailu.db") -> Generator[Session, None, None]:
    """
    Context manager for database sessions.
    
    Provides automatic commit/rollback and session cleanup.
    
    Args:
        database_url: Database connection URL
        
    Yields:
        Database session
        
    Example:
        ```python
        with get_db_session() as session:
            email = Email(gmail_id="123", subject="Test")
            session.add(email)
            # Session auto-commits on exit if no exception
        ```
    """
    engine = get_engine(database_url)
    SessionLocal = get_session_local(engine)
    session = SessionLocal()
    
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def init_database(engine: Engine) -> None:
    """
    Initialize database tables.
    
    Creates all tables defined in models using Base.metadata.
    
    Args:
        engine: SQLAlchemy engine instance
    """
    Base.metadata.create_all(bind=engine)


def drop_database(engine: Engine) -> None:
    """
    Drop all database tables.
    
    ⚠️ WARNING: This will delete all data!
    
    Args:
        engine: SQLAlchemy engine instance
    """
    Base.metadata.drop_all(bind=engine)
