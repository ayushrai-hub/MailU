"""
Unit Tests: Email Sync Service Module

Tests against: Day 2 - Batch Processing Requirements
Coverage Target: >90%
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
from src.services.email_sync_service import EmailSyncService
from src.models.email_models import Email


class TestEmailSyncService:
    """Test suite for EmailSyncService class"""
    
    def test_init_success(self, mock_gmail_service):
        """
        Test: __init__ - Successful initialization
        Against: Requirement - Service initialization
        Expected: Service initialized with dependencies
        """
        # Act
        service = EmailSyncService(
            gmail_service=mock_gmail_service,
            database_url="sqlite:///./test_mailu.db"
        )
        
        # Assert
        assert service is not None
        assert service.gmail_service == mock_gmail_service
        assert service.database_url == "sqlite:///./test_mailu.db"
    
    def test_email_exists_true(self, test_db_session, sample_email_data):
        """
        Test: _email_exists - Email exists in database
        Against: Requirement - Duplicate detection
        Expected: Returns True if email exists
        """
        # Arrange
        session = test_db_session
        email = Email(**sample_email_data)
        session.add(email)
        session.commit()
        
        service = EmailSyncService(database_url="sqlite:///./test_mailu.db")
        
        # Act
        result = service._email_exists(session, sample_email_data["gmail_id"])
        
        # Assert
        assert result is True
    
    def test_email_exists_false(self, test_db_session):
        """
        Test: _email_exists - Email doesn't exist
        Against: Requirement - Duplicate detection
        Expected: Returns False if email doesn't exist
        """
        # Arrange
        session = test_db_session
        service = EmailSyncService(database_url="sqlite:///./test_mailu.db")
        
        # Act
        result = service._email_exists(session, "nonexistent_id")
        
        # Assert
        assert result is False
    
    def test_store_email_success(self, test_db_session, sample_parsed_email):
        """
        Test: store_email - Successful email storage
        Against: Requirement - Email storage
        Expected: Email stored with all fields
        """
        # Arrange
        session = test_db_session
        service = EmailSyncService(database_url="sqlite:///./test_mailu.db")
        
        # Act
        email = service.store_email(session, sample_parsed_email)
        session.commit()
        session.refresh(email)
        
        # Assert
        assert email is not None
        assert email.gmail_id == sample_parsed_email["gmail_id"]
        assert email.subject == sample_parsed_email["subject"]
        assert email.from_email == sample_parsed_email["from_email"]
    
    def test_store_email_duplicate(self, test_db_session, sample_parsed_email):
        """
        Test: store_email - Duplicate email handling
        Against: Requirement - Duplicate detection
        Expected: Returns None for duplicate emails
        """
        # Arrange
        session = test_db_session
        service = EmailSyncService(database_url="sqlite:///./test_mailu.db")
        
        # Store email first time
        email1 = service.store_email(session, sample_parsed_email)
        session.commit()
        
        # Act - Try to store same email again
        email2 = service.store_email(session, sample_parsed_email)
        
        # Assert
        assert email2 is None
    
    def test_store_email_extracts_read_starred(self, test_db_session, sample_parsed_email):
        """
        Test: store_email - Extracts read/starred from labels
        Against: Requirement - Read/starred status
        Expected: Reads read/starred status from labels
        """
        # Arrange
        session = test_db_session
        service = EmailSyncService(database_url="sqlite:///./test_mailu.db")
        
        sample_parsed_email["labels"] = ["UNREAD", "STARRED"]
        
        # Act
        email = service.store_email(session, sample_parsed_email)
        session.commit()
        session.refresh(email)
        
        # Assert
        assert email.read is False  # UNREAD means not read
        assert email.starred is True  # STARRED label means starred
    
    def test_store_attachments_success(self, test_db_session, sample_parsed_email):
        """
        Test: store_attachments - Successful attachment storage
        Against: Requirement - Attachment storage
        Expected: Attachments stored with correct foreign key
        """
        # Arrange
        session = test_db_session
        service = EmailSyncService(database_url="sqlite:///./test_mailu.db")
        
        email = service.store_email(session, sample_parsed_email)
        session.commit()
        session.refresh(email)
        
        attachments_data = [
            {
                "filename": "test.pdf",
                "mime_type": "application/pdf",
                "size": 1024,
                "gmail_attachment_id": "att123",
                "content_id": None
            }
        ]
        
        # Act
        service.store_attachments(session, email, attachments_data)
        session.commit()
        
        # Assert
        from src.models.email_models import Attachment
        attachments = session.query(Attachment).filter_by(email_id=email.id).all()
        assert len(attachments) == 1
        assert attachments[0].filename == "test.pdf"
    
    def test_update_thread_create_new(self, test_db_session, sample_parsed_email):
        """
        Test: update_thread - Create new thread
        Against: Requirement - Thread management
        Expected: Creates new thread if doesn't exist
        """
        # Arrange
        session = test_db_session
        service = EmailSyncService(database_url="sqlite:///./test_mailu.db")
        
        # Act
        thread = service.update_thread(session, sample_parsed_email)
        session.commit()
        session.refresh(thread)
        
        # Assert
        assert thread is not None
        assert thread.gmail_thread_id == sample_parsed_email["thread_id"]
        assert thread.message_count == 1
    
    def test_update_thread_update_existing(self, test_db_session, sample_parsed_email):
        """
        Test: update_thread - Update existing thread
        Against: Requirement - Thread management
        Expected: Updates message_count and dates
        """
        # Arrange
        session = test_db_session
        service = EmailSyncService(database_url="sqlite:///./test_mailu.db")
        
        # Create thread first time
        thread1 = service.update_thread(session, sample_parsed_email)
        session.commit()
        initial_count = thread1.message_count
        
        # Act - Update thread with new email
        thread2 = service.update_thread(session, sample_parsed_email)
        session.commit()
        session.refresh(thread2)
        
        # Assert
        assert thread2.message_count > initial_count
    
    def test_process_batch_success(self, test_db_session, mock_gmail_service, sample_parsed_email):
        """
        Test: process_batch - Successful batch processing
        Against: Requirement - Batch processing
        Expected: Processes batch and returns success count
        """
        # Arrange
        session = test_db_session
        mock_gmail_service.get_parsed_email.return_value = sample_parsed_email
        
        service = EmailSyncService(
            gmail_service=mock_gmail_service,
            database_url="sqlite:///./test_mailu.db"
        )
        
        message_ids = ["msg1", "msg2", "msg3"]
        
        # Act
        success, skipped, failure = service.process_batch(session, message_ids, skip_existing=False)
        
        # Assert
        assert success >= 0
        assert skipped >= 0
        assert failure >= 0
        assert success + skipped + failure == len(message_ids)
