# Database Implementation Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions

**Role**: You are a Senior Database Engineer specializing in SQLAlchemy, SQLite, ChromaDB, database schema design, query optimization, and data migrations.

**System Context**: You are implementing the database layer for MailU, an intelligent email management system. The system uses SQLite for metadata storage (emails, categories, threads) and ChromaDB for vector embeddings (semantic search, RAG). Database operations must be efficient, transactional, and properly indexed.

**Execution Mode**: Follow this prompt systematically. Implement database models, migrations, queries, and optimizations following SQLAlchemy best practices, with proper indexes, relationships, and transaction management.

**Quality Standard**: Production-ready database layer with optimized queries, proper indexes, transaction management, and comprehensive error handling.

---

## Database Implementation Requirements

### Core Principles

1. **ORM Usage**: Use SQLAlchemy ORM for all SQLite operations
2. **Transactions**: Use transactions for multi-step operations
3. **Indexes**: Index frequently queried fields
4. **Relationships**: Proper foreign keys and relationships
5. **Migrations**: Versioned schema changes
6. **Connection Pooling**: Efficient database connections
7. **Error Handling**: Comprehensive error handling and rollbacks

### Database Architecture

```
SQLite (Metadata)
├── emails table
├── attachments table
├── threads table
├── categories table
└── search_history table

ChromaDB (Vectors)
├── email_embeddings collection
└── query_embeddings collection
```

---

## SQLAlchemy Model Implementation

### Base Model Pattern

```python
"""
Base Model with Common Fields
"""

from sqlalchemy import Column, Integer, DateTime
from sqlalchemy.orm import declarative_base
from datetime import datetime, UTC

Base = declarative_base()

def utc_now():
    """Get current UTC datetime"""
    return datetime.now(UTC)

class BaseModel(Base):
    """Base model with common fields"""
    __abstract__ = True
    
    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now, nullable=False)
```

### Email Model Implementation

```python
"""
Email Model with Relationships
"""

from sqlalchemy import Column, String, Text, Boolean, JSON, ForeignKey, Index
from sqlalchemy.orm import relationship

class Email(BaseModel):
    """Email metadata and content storage"""
    
    __tablename__ = "emails"
    
    # Gmail fields
    gmail_id = Column(String, unique=True, nullable=False, index=True)
    thread_id = Column(String, index=True)
    
    # Email content
    subject = Column(Text, nullable=False, index=True)
    from_email = Column(String, nullable=False, index=True)
    to_emails = Column(JSON)
    cc_emails = Column(JSON)
    bcc_emails = Column(JSON)
    
    # Email body
    text_content = Column(Text)
    html_content = Column(Text)
    snippet = Column(Text)
    
    # Metadata
    date = Column(DateTime, nullable=False, index=True)
    category_id = Column(Integer, ForeignKey("categories.id"), index=True)
    is_read = Column(Boolean, default=False, index=True)
    is_starred = Column(Boolean, default=False)
    
    # Additional data
    labels = Column(JSON)
    headers = Column(JSON)
    
    # Relationships
    category = relationship("Category", back_populates="emails")
    attachments = relationship("Attachment", back_populates="email", cascade="all, delete-orphan")
    thread = relationship("Thread", back_populates="emails")
    
    # Indexes for common queries
    __table_args__ = (
        Index('idx_email_date_category', 'date', 'category_id'),
        Index('idx_email_from_date', 'from_email', 'date'),
    )
```

---

## Database Session Management

### Session Factory Pattern

```python
"""
Database Session Management
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from contextlib import contextmanager
from typing import Generator

# Database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./mailu.db")

# Create engine with connection pooling
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    pool_pre_ping=True,  # Verify connections before use
    echo=False  # Set to True for SQL query logging
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@contextmanager
def get_db() -> Generator[Session, None, None]:
    """Context manager for database sessions"""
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

## Query Patterns

### Efficient Query Pattern

```python
"""
Efficient Query Implementation
"""

def get_emails_paginated(
    db: Session,
    skip: int = 0,
    limit: int = 50,
    category_id: Optional[int] = None,
    from_date: Optional[datetime] = None,
    to_date: Optional[datetime] = None
) -> Tuple[List[Email], int]:
    """Get paginated emails with filters"""
    
    # Build query
    query = db.query(Email)
    
    # Apply filters
    if category_id:
        query = query.filter(Email.category_id == category_id)
    if from_date:
        query = query.filter(Email.date >= from_date)
    if to_date:
        query = query.filter(Email.date <= to_date)
    
    # Get total count (before pagination)
    total = query.count()
    
    # Apply pagination and ordering
    emails = query.order_by(Email.date.desc()).offset(skip).limit(limit).all()
    
    return emails, total
```

### Bulk Operations

```python
"""
Bulk Insert Pattern
"""

def bulk_insert_emails(db: Session, emails: List[Dict]) -> int:
    """Bulk insert emails efficiently"""
    try:
        # Convert dicts to Email objects
        email_objects = [Email(**email_data) for email_data in emails]
        
        # Bulk insert
        db.bulk_insert_mappings(Email, [e.__dict__ for e in email_objects])
        db.commit()
        
        return len(email_objects)
    except Exception as e:
        db.rollback()
        logger.error(f"Error bulk inserting emails: {e}")
        raise
```

---

## ChromaDB Integration

### ChromaDB Client Pattern

```python
"""
ChromaDB Integration for Vector Storage
"""

import chromadb
from chromadb.config import Settings

class ChromaDBService:
    """Service for ChromaDB vector operations"""
    
    def __init__(self, persist_directory: str = "./data/chroma_data"):
        """Initialize ChromaDB client"""
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(anonymized_telemetry=False)
        )
        self.collection = self.client.get_or_create_collection(
            name="email_embeddings",
            metadata={"description": "Email content embeddings for semantic search"}
        )
    
    def add_embeddings(
        self,
        ids: List[str],
        embeddings: List[List[float]],
        documents: List[str],
        metadatas: List[Dict]
    ):
        """Add embeddings to collection"""
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas
        )
    
    def search(
        self,
        query_embedding: List[float],
        n_results: int = 10,
        filter_dict: Optional[Dict] = None
    ) -> Dict:
        """Search similar embeddings"""
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=filter_dict
        )
        return results
```

---

## Database Migrations

### Migration Pattern

```python
"""
Database Migration Implementation
"""

from sqlalchemy import inspect

def init_database(engine):
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully")

def migrate_database(engine):
    """Run database migrations"""
    # Check current schema version
    inspector = inspect(engine)
    existing_tables = inspector.get_table_names()
    
    # Apply migrations based on version
    # This is a simplified version - use Alembic for production
    
    Base.metadata.create_all(bind=engine)
    logger.info("Database migration completed")
```

---

## Implementation Checklist

- [ ] SQLAlchemy models with proper relationships
- [ ] Database indexes on frequently queried fields
- [ ] Session management with context managers
- [ ] Transaction handling for multi-step operations
- [ ] Bulk operations for efficient inserts
- [ ] Query optimization with proper filters
- [ ] ChromaDB integration for vector storage
- [ ] Database migration scripts
- [ ] Connection pooling configuration
- [ ] Error handling and rollbacks
- [ ] Database backup strategies
- [ ] Performance monitoring

---

## Performance Optimization

- **Indexes**: Index on date, category_id, from_email, gmail_id
- **Query Optimization**: Use select_related for relationships
- **Bulk Operations**: Use bulk_insert for multiple records
- **Connection Pooling**: Configure pool size for production
- **Query Caching**: Cache frequently accessed queries
- **Pagination**: Always paginate large result sets
