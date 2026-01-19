"""
Database session dependency for API endpoints.
"""

import os
import logging
from typing import Generator
from sqlalchemy.orm import Session

from src.db.database import get_engine, get_session_local

logger = logging.getLogger(__name__)

# Get database URL from environment
database_url = os.getenv("DATABASE_URL", "sqlite:///./mailu.db")
engine = get_engine(database_url)
SessionLocal = get_session_local(engine)


def get_db_session() -> Generator[Session, None, None]:
    """
    Database session dependency for FastAPI.
    
    Yields:
        Database session
    """
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()