"""
Pytest configuration and shared fixtures for MailU tests.

Tests against: Day 1 & Day 2 Implementation Requirements
"""
import pytest
import os
import tempfile
import shutil
import sys
from pathlib import Path
from datetime import datetime
from unittest.mock import MagicMock
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

# Mock ChromaDB before any imports that use it
# This fixes Python 3.14 compatibility issues with ChromaDB
if 'chromadb' not in sys.modules:
    mock_chromadb = MagicMock()
    mock_chromadb.Client = MagicMock()
    mock_chromadb.PersistentClient = MagicMock()
    sys.modules['chromadb'] = mock_chromadb
    
    # Mock submodules
    mock_config = MagicMock()
    mock_config.Settings = MagicMock()
    sys.modules['chromadb.config'] = mock_config
    
    mock_api = MagicMock()
    sys.modules['chromadb.api'] = mock_api
    sys.modules['chromadb.api.client'] = MagicMock()
    
    # Mock api.types
    mock_types = MagicMock()
    mock_types.Documents = list
    mock_types.Embeddings = list
    mock_types.Metadatas = list
    sys.modules['chromadb.api.types'] = mock_types

from src.models.email_models import Base, Email, Attachment, Thread, Category
from src.db.database import get_engine, get_session_local


@pytest.fixture(scope="session")
def test_database_url():
    """Create a temporary database URL for testing"""
    return "sqlite:///./test_mailu.db"


@pytest.fixture(scope="function")
def test_db_session(test_database_url):
    """
    Create a test database session.
    
    Creates a fresh database for each test and cleans up after.
    """
    # Create test database engine
    engine = create_engine(
        test_database_url,
        connect_args={"check_same_thread": False}
    )
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # Create session
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    
    yield session
    
    # Cleanup
    session.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    
    # Remove test database file if it exists
    db_file = Path("test_mailu.db")
    if db_file.exists():
        db_file.unlink()


@pytest.fixture
def sample_email_data():
    """Sample email data for testing"""
    return {
        "gmail_id": "test123",
        "thread_id": "thread123",
        "subject": "Test Email",
        "from_name": "Test User",
        "from_email": "test@gmail.com",  # Use gmail.com for valid email validation
        "to_emails": ["recipient@example.com"],
        "cc_emails": [],
        "bcc_emails": [],
        "body_text": "This is a test email body",
        "body_html": "<html><body>This is a test email body</body></html>",
        "date": datetime.now(),
        "labels": ["INBOX", "UNREAD"],
        "has_attachments": False,
        "read": False,
        "starred": False,
        "gmail_link": "https://mail.google.com/mail/u/0/#inbox/test123"
    }


@pytest.fixture
def sample_parsed_email():
    """Sample parsed email dict from EmailParser"""
    return {
        "gmail_id": "test_email_123",
        "thread_id": "thread_123",
        "subject": "Test Email Subject",
        "from_email": "sender@gmail.com",
        "from_name": "Test Sender",
        "to_emails": ["recipient@gmail.com"],
        "to_email": "recipient@gmail.com",  # Backward compatibility
        "cc_emails": [],
        "bcc_emails": [],
        "date": "Mon, 17 Jan 2026 10:30:00 +0000",
        "date_parsed": "2026-01-17T10:30:00+00:00",
        "body_text": "Plain text email body",
        "body_html": "<html><body>HTML email body</body></html>",
        "snippet": "Email preview text...",
        "labels": ["INBOX", "UNREAD"],
        "attachments": [
            {
                "filename": "test.pdf",
                "mime_type": "application/pdf",
                "size": 1024,
                "gmail_attachment_id": "att123",
                "content_id": None
            }
        ],
        "headers": {
            "from": "Test Sender <sender@example.com>",
            "to": "recipient@example.com",
            "subject": "Test Email Subject",
            "date": "Mon, 17 Jan 2026 10:30:00 +0000"
        },
        "thread_info": {
            "thread_id": "thread_123",
            "message_id": "test_email_123",
            "in_reply_to": "",
            "references": ""
        }
    }


@pytest.fixture
def sample_gmail_message():
    """Sample Gmail API message structure"""
    return {
        "id": "test_email_123",
        "threadId": "thread_123",
        "labelIds": ["INBOX", "UNREAD"],
        "snippet": "Email preview text...",
        "payload": {
            "mimeType": "multipart/alternative",
            "headers": [
                {"name": "From", "value": "Test Sender <sender@example.com>"},
                {"name": "To", "value": "recipient@example.com"},
                {"name": "Subject", "value": "Test Email Subject"},
                {"name": "Date", "value": "Mon, 17 Jan 2026 10:30:00 +0000"}
            ],
            "parts": [
                {
                    "mimeType": "text/plain",
                    "body": {
                        "data": "UGxhaW4gdGV4dCBlbWFpbCBib2R5"  # Base64: "Plain text email body"
                    }
                },
                {
                    "mimeType": "text/html",
                    "body": {
                        "data": "PGh0bWw+PGJvZHk+SFRNTCBlbWFpbCBib2R5PC9ib2R5PjwvaHRtbD4="  # Base64 HTML
                    }
                }
            ]
        }
    }


@pytest.fixture
def sample_attachment_data():
    """Sample attachment data"""
    return {
        "filename": "test.pdf",
        "mime_type": "application/pdf",
        "size": 1024,
        "gmail_attachment_id": "att123",
        "content_id": None
    }


@pytest.fixture
def mock_gmail_service():
    """Mock Gmail service for testing"""
    from unittest.mock import Mock
    service = Mock()
    service.fetch_all_message_ids.return_value = ["msg1", "msg2", "msg3"]
    service.get_parsed_email.return_value = {
        "gmail_id": "msg1",
        "thread_id": "thread1",
        "subject": "Test",
        "from_email": "test@example.com",
        "body_text": "Test body",
        "date": datetime.now(),
        "labels": []
    }
    return service


@pytest.fixture
def temp_token_file():
    """Create a temporary token file for testing"""
    token_content = {
        "token": "test_token",
        "refresh_token": "test_refresh_token",
        "token_uri": "https://oauth2.googleapis.com/token",
        "client_id": "test_client_id",
        "client_secret": "test_client_secret",
        "scopes": ["https://www.googleapis.com/auth/gmail.readonly"]
    }
    
    import json
    temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
    json.dump(token_content, temp_file)
    temp_file.close()
    
    yield temp_file.name
    
    # Cleanup
    if os.path.exists(temp_file.name):
        os.unlink(temp_file.name)


@pytest.fixture
def temp_chroma_dir():
    """Create a temporary directory for ChromaDB testing"""
    temp_dir = tempfile.mkdtemp(prefix="test_chroma_")
    yield temp_dir
    # Cleanup
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir, ignore_errors=True)
