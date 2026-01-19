"""
Database models for Email Intelligence System.

This module defines SQLAlchemy ORM models for storing email metadata,
attachments, conversation threads, and user preferences.
"""

from datetime import datetime, UTC
from typing import Optional, List
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Boolean, 
    JSON, ForeignKey, Index, create_engine
)
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from pydantic import BaseModel, EmailStr
import json
import logging

Base = declarative_base()

logger = logging.getLogger(__name__)


def utc_now():
    """Get current UTC datetime (timezone-aware)."""
    return datetime.now(UTC)


class Email(Base):
    """Email metadata and content storage."""
    
    __tablename__ = "emails"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Gmail identifiers
    gmail_id = Column(String(255), unique=True, nullable=False, index=True)
    thread_id = Column(String(255), index=True)
    
    # Email headers
    subject = Column(Text)
    from_name = Column(String(255))
    from_email = Column(String(255), index=True)
    to_emails = Column(JSON)  # List of {name, email} dicts
    cc_emails = Column(JSON)
    bcc_emails = Column(JSON)
    
    # Content
    body_text = Column(Text)
    body_html = Column(Text)
    
    # Metadata
    date = Column(DateTime, index=True)
    labels = Column(JSON)  # Gmail labels
    has_attachments = Column(Boolean, default=False)
    read = Column(Boolean, default=False)  # Read status
    starred = Column(Boolean, default=False)  # Starred status
    
    # AI-generated fields
    category = Column(String(50), index=True)
    category_confidence = Column(Integer)  # 0-100
    summary = Column(Text)
    
    # Links
    gmail_link = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    
    # Relationships
    attachments = relationship("Attachment", back_populates="email", cascade="all, delete-orphan")
    
    # Indexes for common queries
    __table_args__ = (
        Index('idx_email_category_date', 'category', 'date'),
        Index('idx_email_from_date', 'from_email', 'date'),
        Index('idx_email_thread_date', 'thread_id', 'date'),
    )
    
    def __repr__(self):
        return f"<Email(id={self.id}, subject='{self.subject[:50]}...', from='{self.from_email}')>"
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "gmail_id": self.gmail_id,
            "thread_id": self.thread_id,
            "subject": self.subject,
            "from_name": self.from_name,
            "from_email": self.from_email,
            "to_emails": self.to_emails,
            "cc_emails": self.cc_emails,
            "date": self.date.isoformat() if self.date else None,
            "body_text": self.body_text[:500] if self.body_text else None,  # Truncate for API
            "category": self.category,
            "summary": self.summary,
            "gmail_link": self.gmail_link,
            "has_attachments": self.has_attachments,
            "read": self.read,
            "starred": self.starred,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class Attachment(Base):
    """Email attachment metadata."""
    
    __tablename__ = "attachments"
    
    id = Column(Integer, primary_key=True, index=True)
    email_id = Column(Integer, ForeignKey("emails.id", ondelete="CASCADE"), nullable=False, index=True)
    
    filename = Column(String(255))
    size = Column(Integer)  # bytes
    mime_type = Column(String(100))
    
    # Storage
    gmail_attachment_id = Column(String(255))  # Gmail attachment ID for downloading
    content_id = Column(String(255))  # For inline images
    storage_path = Column(Text)  # Local file path or cloud URL
    
    created_at = Column(DateTime, default=utc_now)
    
    # Relationships
    email = relationship("Email", back_populates="attachments")
    
    def __repr__(self):
        return f"<Attachment(id={self.id}, filename='{self.filename}')>"
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "email_id": self.email_id,
            "filename": self.filename,
            "size": self.size,
            "mime_type": self.mime_type,
            "gmail_attachment_id": self.gmail_attachment_id,
            "content_id": self.content_id,
        }


class Thread(Base):
    """Conversation thread metadata."""
    
    __tablename__ = "threads"
    
    id = Column(Integer, primary_key=True, index=True)
    gmail_thread_id = Column(String(255), unique=True, nullable=False, index=True)
    
    # Thread metadata
    subject = Column(Text)  # Thread subject
    participants = Column(JSON)  # List of participant emails
    message_count = Column(Integer)  # Number of messages in thread
    
    # Date range
    last_message_date = Column(DateTime, index=True)  # Date of last message
    first_date = Column(DateTime)  # Date of first message
    
    # AI-generated
    topic = Column(Text)
    category = Column(String(50))
    
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    
    # Relationships - Note: Email.thread_id references Thread.gmail_thread_id
    
    def __repr__(self):
        return f"<Thread(id={self.id}, gmail_thread_id='{self.gmail_thread_id}', topic='{self.topic[:50] if self.topic else None}...')>"
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "gmail_thread_id": self.gmail_thread_id,
            "subject": self.subject,
            "participants": self.participants,
            "message_count": self.message_count,
            "last_message_date": self.last_message_date.isoformat() if self.last_message_date else None,
            "first_date": self.first_date.isoformat() if self.first_date else None,
            "topic": self.topic,
            "category": self.category,
        }


class Category(Base):
    """Email categories and their rules."""
    
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
    
    # Rules for categorization
    keywords = Column(JSON)  # List of keywords
    sender_domains = Column(JSON)  # List of domain patterns
    patterns = Column(JSON)  # List of regex patterns
    
    # Display
    color = Column(String(7))  # Hex color code
    icon = Column(String(50))  # Icon name
    
    # Stats
    email_count = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=utc_now)
    
    def __repr__(self):
        return f"<Category(name='{self.name}', count={self.email_count})>"


class SearchHistory(Base):
    """Track user search queries for analytics."""
    
    __tablename__ = "search_history"
    
    id = Column(Integer, primary_key=True, index=True)
    query = Column(Text, nullable=False)
    results_count = Column(Integer)
    timestamp = Column(DateTime, default=utc_now, index=True)
    
    def __repr__(self):
        return f"<SearchHistory(query='{self.query[:50]}...')>"


class SavedSearch(Base):
    """Saved search queries for quick access."""
    
    __tablename__ = "saved_searches"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    query_params = Column(JSON, nullable=False)  # Filter parameters dict
    user_id = Column(String(255), index=True)  # User identifier (optional for multi-user)
    
    # Timestamps
    created_at = Column(DateTime, default=utc_now, index=True)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    last_used = Column(DateTime, index=True)  # Track when last used
    
    def __repr__(self):
        return f"<SavedSearch(id={self.id}, name='{self.name}')>"
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "name": self.name,
            "query_params": self.query_params,
            "user_id": self.user_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "last_used": self.last_used.isoformat() if self.last_used else None,
        }


# Pydantic models for API validation
class EmailCreate(BaseModel):
    """Schema for creating new email records."""
    gmail_id: str
    thread_id: str
    subject: Optional[str] = None
    from_name: Optional[str] = None
    from_email: str
    to_emails: List[dict] = []
    cc_emails: List[dict] = []
    body_text: Optional[str] = None
    body_html: Optional[str] = None
    date: datetime
    labels: List[str] = []
    gmail_link: str


class EmailResponse(BaseModel):
    """Schema for email API responses."""
    id: int
    gmail_id: str
    subject: Optional[str]
    from_email: str
    date: datetime
    category: Optional[str]
    summary: Optional[str]
    gmail_link: str
    
    model_config = {"from_attributes": True}


# Database session management
# NOTE: These functions are kept for backward compatibility
# For new code, prefer using src.db.database module
def get_engine(database_url: str = "sqlite:///./mailu.db"):
    """Create database engine."""
    return create_engine(
        database_url,
        connect_args={"check_same_thread": False} if "sqlite" in database_url else {},
        echo=False  # Set to True for SQL debug logging
    )


def get_session_local(engine):
    """Create session factory."""
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_database(engine):
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully")


# Example usage
if __name__ == "__main__":
    # Create database and tables
    engine = get_engine()
    init_database(engine)
    
    # Create a session
    SessionLocal = get_session_local(engine)
    session = SessionLocal()
    
    # Example: Add default categories
    default_categories = [
        {"name": "academic", "color": "#4CAF50", "icon": "📚"},
        {"name": "promotional", "color": "#FF9800", "icon": "🎯"},
        {"name": "authentication", "color": "#2196F3", "icon": "🔐"},
        {"name": "newsletter", "color": "#9C27B0", "icon": "📰"},
        {"name": "meeting", "color": "#F44336", "icon": "📅"},
        {"name": "certification", "color": "#00BCD4", "icon": "🏆"},
        {"name": "transactional", "color": "#8BC34A", "icon": "💳"},
        {"name": "social", "color": "#E91E63", "icon": "👥"},
    ]
    
    for cat_data in default_categories:
        existing = session.query(Category).filter_by(name=cat_data["name"]).first()
        if not existing:
            category = Category(**cat_data)
            session.add(category)
    
    session.commit()
    session.close()
    logger.info("Default categories added")
