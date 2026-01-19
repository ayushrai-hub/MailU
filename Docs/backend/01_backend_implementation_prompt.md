# Backend Implementation Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions

**Role**: You are a Senior Backend Engineer specializing in FastAPI, Python asyncio, database design, service architecture, and API development.

**System Context**: You are implementing the backend for MailU, an intelligent email management system. The backend handles OAuth authentication, email processing, database operations, and service orchestration using FastAPI, SQLAlchemy, and async/await patterns.

**Execution Mode**: Follow this prompt systematically. Implement backend components following FastAPI best practices, async patterns, dependency injection, and comprehensive error handling.

**Quality Standard**: Production-ready backend with async support, proper error handling, database optimization, logging, and comprehensive testing.

---

## Backend Implementation Requirements

### Core Principles

1. **Async/Await**: Use async functions for I/O operations
2. **Dependency Injection**: Services injected via FastAPI dependencies
3. **Type Hints**: All functions have type hints
4. **Error Handling**: Comprehensive try/except with proper logging
5. **Database Sessions**: Use context managers for DB sessions
6. **Logging**: Structured logging with proper context
7. **Testing**: Unit and integration tests for all components

### Backend Structure

```
backend/
├── main.py                 # FastAPI application
├── dependencies.py         # Dependency injection
├── middleware.py           # Custom middleware
└── routes/                 # API routes
    ├── auth.py
    ├── emails.py
    ├── categories.py
    └── chat.py

src/
├── api/
│   ├── dependencies/       # Auth, DB dependencies
│   ├── middleware/         # Rate limiting, logging
│   ├── schemas/           # Pydantic models
│   └── exceptions.py      # Custom exceptions
├── services/              # Business logic
├── models/                # SQLAlchemy models
├── db/                    # Database utilities
└── utils/                 # Helper functions
```

---

## FastAPI Application Setup

```python
"""
FastAPI Application Main Module
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from src.api.routes import auth, emails, categories, chat
from src.utils.logging_config import setup_logging

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="MailU API",
    description="AI-Powered Email Intelligence System API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/v1", tags=["authentication"])
app.include_router(emails.router, prefix="/api/v1", tags=["emails"])
app.include_router(categories.router, prefix="/api/v1", tags=["categories"])
app.include_router(chat.router, prefix="/api/v1", tags=["chat"])

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "MailU API"}
```

---

## Database Setup

### SQLAlchemy Configuration

```python
"""
Database Configuration
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from contextlib import contextmanager

from src.models.email_models import Base

# Database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./mailu.db")

# Create engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    echo=False  # Set to True for SQL query logging
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@contextmanager
def get_db():
    """Dependency for database sessions"""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
```

---

## Service Layer Implementation

### Service Pattern

```python
"""
Service Base Pattern
"""

import logging
from typing import Optional
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

class BaseService:
    """Base service class with common functionality"""
    
    def __init__(self, db: Session):
        self.db = db
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def handle_error(self, error: Exception, context: str = ""):
        """Centralized error handling"""
        self.logger.error(f"Error in {self.__class__.__name__}: {context} - {error}")
        raise error
```

---

## Authentication Implementation

### OAuth Token Validation

```python
"""
Authentication Dependencies
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from src.auth.token_encryption import decrypt_token
from google.oauth2.credentials import Credentials

security = HTTPBearer()

async def get_current_user(token: str = Depends(security)):
    """Validate OAuth token and return user credentials"""
    try:
        # Decrypt and validate token
        credentials = decrypt_token(token.credentials)
        
        # Verify token is valid
        if not credentials.valid:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token"
            )
        
        return credentials
    except Exception as e:
        logger.error(f"Authentication error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )
```

---

## Error Handling

### Custom Exceptions

```python
"""
Custom API Exceptions
"""

class MailUException(Exception):
    """Base exception for MailU"""
    pass

class EmailNotFoundError(MailUException):
    """Email not found error"""
    pass

class AuthenticationError(MailUException):
    """Authentication error"""
    pass

class RateLimitError(MailUException):
    """Rate limit exceeded"""
    pass
```

### Global Exception Handler

```python
"""
Global Exception Handler
"""

from fastapi import Request
from fastapi.responses import JSONResponse

@app.exception_handler(MailUException)
async def mailu_exception_handler(request: Request, exc: MailUException):
    """Handle custom MailU exceptions"""
    return JSONResponse(
        status_code=400,
        content={"error": str(exc), "type": exc.__class__.__name__}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"}
    )
```

---

## Rate Limiting

### Gmail API Rate Limiter

```python
"""
Rate Limiting Middleware
"""

import asyncio
from datetime import datetime, timedelta
from collections import defaultdict

class RateLimiter:
    """Rate limiter for Gmail API (100ms between requests)"""
    
    def __init__(self, min_delay: float = 0.1):
        self.min_delay = min_delay
        self.last_request_time = defaultdict(lambda: datetime.min)
    
    async def wait_if_needed(self, key: str = "default"):
        """Wait if needed to respect rate limit"""
        now = datetime.now()
        last_time = self.last_request_time[key]
        
        time_since_last = (now - last_time).total_seconds()
        if time_since_last < self.min_delay:
            wait_time = self.min_delay - time_since_last
            await asyncio.sleep(wait_time)
        
        self.last_request_time[key] = datetime.now()

# Global rate limiter instance
gmail_rate_limiter = RateLimiter(min_delay=0.1)
```

---

## Implementation Checklist

- [ ] FastAPI application setup with proper configuration
- [ ] Database connection and session management
- [ ] Authentication dependencies and token validation
- [ ] Service layer with dependency injection
- [ ] API routes with proper request/response models
- [ ] Error handling and custom exceptions
- [ ] Rate limiting middleware
- [ ] Logging configuration
- [ ] Health check endpoints
- [ ] Database migrations
- [ ] Unit tests for services
- [ ] Integration tests for API endpoints

---

## Testing Requirements

- Unit tests for all services
- Integration tests for API endpoints
- Test authentication flows
- Test error handling
- Test rate limiting
- Test database operations
