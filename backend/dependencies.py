"""
Backend dependency injection module.

Provides FastAPI dependencies for database sessions, authentication,
and service initialization.
"""

import os
import logging
from typing import Generator
from contextlib import contextmanager
from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from src.db.database import get_engine, get_session_local
from src.auth.gmail_oauth import get_credentials, refresh_token, save_credentials
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

logger = logging.getLogger(__name__)

# Get database URL from environment
database_url = os.getenv("DATABASE_URL", "sqlite:///./mailu.db")
engine = get_engine(database_url)
SessionLocal = get_session_local(engine)

# HTTP Bearer token scheme
security = HTTPBearer(auto_error=False)


@contextmanager
def get_db() -> Generator[Session, None, None]:
    """
    Context manager for database sessions.
    
    Provides automatic commit/rollback and session cleanup.
    
    Yields:
        Database session
        
    Example:
        ```python
        with get_db() as db:
            email = Email(gmail_id="123", subject="Test")
            db.add(email)
            # Session auto-commits on exit if no exception
        ```
    """
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_db_session() -> Generator[Session, None, None]:
    """
    FastAPI dependency for database sessions.
    
    Yields:
        Database session
    """
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> Credentials:
    """
    Validate OAuth token and return user credentials.
    
    This dependency validates the Bearer token from the Authorization header.
    For MailU, we use the stored OAuth token from token.json file.
    
    Args:
        credentials: HTTP Bearer credentials from Authorization header
        
    Returns:
        Valid Credentials object
        
    Raises:
        HTTPException: If authentication fails
    """
    token_path = os.getenv("TOKEN_PATH", "token.json")
    
    # Get stored credentials
    creds = get_credentials(token_path)
    
    if not creds:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="OAuth token not found. Please authenticate first.",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    # Refresh if expired
    if creds.expired:
        if creds.refresh_token:
            try:
                creds.refresh(Request())
                save_credentials(creds, token_path)
                logger.info("OAuth token refreshed successfully")
            except Exception as e:
                logger.error(f"Failed to refresh token: {e}")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Token expired and refresh failed. Please re-authenticate.",
                    headers={"WWW-Authenticate": "Bearer"}
                )
        else:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token expired and no refresh token available. Please re-authenticate.",
                headers={"WWW-Authenticate": "Bearer"}
            )
    
    return creds