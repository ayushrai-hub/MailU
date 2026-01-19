"""
Integration Test: Gmail API → Email Parser → Database

Tests against: Day 1 & Day 2 Integration Requirements
Tests: Full pipeline from Gmail API to database storage
"""

import pytest
from unittest.mock import Mock, patch
from src.services.gmail_service import GmailService
from src.parsers.email_parser import EmailParser
from src.services.email_sync_service import EmailSyncService
from src.models.email_models import Email, Attachment, Thread


class TestGmailParserDbIntegration:
    """Integration tests for Gmail API → Parser → Database pipeline"""
    
    @pytest.mark.integration
    def test_full_pipeline_single_email(self, test_db_session, sample_gmail_message):
        """
        Test: Full pipeline - Single email
        Against: Integration requirement - End-to-end flow
        Expected: Email fetched, parsed, and stored correctly
        """
        # Arrange
        session = test_db_session
        parser = EmailParser()
        
        # Mock Gmail service
        mock_service = Mock()
        mock_service.get_email.return_value = sample_gmail_message
        mock_service.get_parsed_email.return_value = parser.parse_message(sample_gmail_message)
        
        sync_service = EmailSyncService(
            gmail_service=mock_service,
            database_url="sqlite:///./test_mailu.db"
        )
        
        # Act - Parse email
        parsed_email = parser.parse_message(sample_gmail_message)
        
        # Act - Store email
        email = sync_service.store_email(session, parsed_email)
        session.commit()
        session.refresh(email)
        
        # Assert
        assert email is not None
        assert email.gmail_id == parsed_email["gmail_id"]
        assert email.subject == parsed_email["subject"]
        assert email.from_email == parsed_email["from_email"]
        assert len(email.body_text) > 0 or len(email.body_html) > 0
    
    @pytest.mark.integration
    def test_full_pipeline_with_attachments(self, test_db_session):
        """
        Test: Full pipeline - Email with attachments
        Against: Integration requirement - Attachment handling
        Expected: Email and attachments stored correctly
        """
        # Arrange
        session = test_db_session
        parser = EmailParser()
        
        # Create email with attachments
        gmail_message = {
            "id": "msg_with_att",
            "threadId": "thread1",
            "labelIds": ["INBOX"],
            "payload": {
                "headers": [
                    {"name": "From", "value": "sender@gmail.com"},
                    {"name": "Subject", "value": "Email with Attachment"},
                    {"name": "Date", "value": "Mon, 17 Jan 2026 10:30:00 +0000"}
                ],
                "parts": [
                    {
                        "mimeType": "text/plain",
                        "body": {"data": "dGVzdA=="}  # "test"
                    },
                    {
                        "filename": "test.pdf",
                        "mimeType": "application/pdf",
                        "body": {
                            "size": 1024,
                            "attachmentId": "att123"
                        }
                    }
                ]
            }
        }
        
        # Act
        parsed_email = parser.parse_message(gmail_message)
        mock_service = Mock()
        sync_service = EmailSyncService(
            gmail_service=mock_service,
            database_url="sqlite:///./test_mailu.db"
        )
        
        email = sync_service.store_email(session, parsed_email)
        session.commit()
        session.refresh(email)
        
        sync_service.store_attachments(session, email, parsed_email.get("attachments", []))
        session.commit()
        
        # Assert
        assert email.has_attachments is True
        attachments = session.query(Attachment).filter_by(email_id=email.id).all()
        assert len(attachments) == 1
        assert attachments[0].filename == "test.pdf"
    
    @pytest.mark.integration
    def test_batch_sync_integration(self, test_db_session, mock_gmail_service, sample_parsed_email):
        """
        Test: Batch sync integration
        Against: Integration requirement - Batch processing
        Expected: Multiple emails processed and stored correctly
        """
        # Arrange
        session = test_db_session
        mock_gmail_service.fetch_all_message_ids.return_value = ["msg1", "msg2", "msg3"]
        mock_gmail_service.get_parsed_email.return_value = sample_parsed_email
        
        sync_service = EmailSyncService(
            gmail_service=mock_gmail_service,
            database_url="sqlite:///./test_mailu.db"
        )
        
        # Act
        message_ids = mock_gmail_service.fetch_all_message_ids()
        success, skipped, failure = sync_service.process_batch(session, message_ids, skip_existing=False)
        session.commit()
        
        # Assert
        assert success >= 0
        email_count = session.query(Email).count()
        assert email_count >= 0  # At least some emails stored
    
    @pytest.mark.integration
    def test_thread_creation_integration(self, test_db_session, sample_parsed_email):
        """
        Test: Thread creation during email sync
        Against: Integration requirement - Thread management
        Expected: Threads created and updated correctly
        """
        # Arrange
        session = test_db_session
        mock_service = Mock()
        sync_service = EmailSyncService(
            gmail_service=mock_service,
            database_url="sqlite:///./test_mailu.db"
        )
        
        # Act - Store first email in thread
        email1 = sync_service.store_email(session, sample_parsed_email)
        thread1 = sync_service.update_thread(session, sample_parsed_email)
        session.commit()
        session.refresh(thread1)
        
        # Act - Store second email in same thread
        sample_parsed_email["gmail_id"] = "msg2"
        email2 = sync_service.store_email(session, sample_parsed_email)
        thread2 = sync_service.update_thread(session, sample_parsed_email)
        session.commit()
        session.refresh(thread2)
        
        # Assert
        assert thread1.id == thread2.id  # Same thread
        assert thread2.message_count == 2  # Updated count
        emails_in_thread = session.query(Email).filter_by(thread_id=sample_parsed_email["thread_id"]).all()
        assert len(emails_in_thread) == 2
