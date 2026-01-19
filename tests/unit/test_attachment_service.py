"""
Test Module: AttachmentService

Tests against: Day 9 Phase 3 - Attachment Handling
Coverage Target: 100%
"""

import pytest
import os
import tempfile
import shutil
from pathlib import Path
from datetime import datetime, UTC
from unittest.mock import Mock, MagicMock, patch, mock_open
from sqlalchemy.orm import Session
import base64

from src.models.email_models import Email, Attachment
from src.services.attachment_service import AttachmentService, AttachmentError
from src.services.gmail_service import GmailService


@pytest.fixture
def temp_storage_dir():
    """Create temporary directory for attachment storage"""
    temp_dir = tempfile.mkdtemp(prefix="test_attachments_")
    yield temp_dir
    # Cleanup
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def sample_email(test_db_session):
    """Create a sample email for testing"""
    email = Email(
        gmail_id="test123",
        subject="Test Email",
        from_email="test@example.com",
        date=datetime.now(UTC),
        category="test"
    )
    test_db_session.add(email)
    test_db_session.commit()
    return email


@pytest.fixture
def mock_gmail_service():
    """Create mock Gmail service"""
    mock_service = Mock(spec=GmailService)
    mock_service.service = Mock()
    mock_service.service.users.return_value.messages.return_value.attachments.return_value.get.return_value.execute.return_value = {
        "data": base64.urlsafe_b64encode(b"test attachment data").decode('utf-8'),
        "size": len(b"test attachment data")
    }
    return mock_service


class TestAttachmentService:
    """Test suite for AttachmentService"""
    
    def test_init(self, test_db_session, temp_storage_dir):
        """Test AttachmentService initialization"""
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        assert service.db_session == test_db_session
        assert service.gmail_service is None
        assert Path(service.storage_base_path).exists()
    
    def test_init_with_gmail_service(self, test_db_session, temp_storage_dir, mock_gmail_service):
        """Test initialization with Gmail service"""
        service = AttachmentService(
            test_db_session,
            gmail_service=mock_gmail_service,
            storage_base_path=temp_storage_dir
        )
        assert service.gmail_service == mock_gmail_service
    
    def test_init_with_none_session(self, temp_storage_dir):
        """Test initialization fails with None session"""
        with pytest.raises(ValueError, match="db_session cannot be None"):
            AttachmentService(None, storage_base_path=temp_storage_dir)
    
    def test_download_attachment_no_gmail_service(self, test_db_session, temp_storage_dir):
        """Test download fails without Gmail service"""
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        with pytest.raises(AttachmentError, match="GmailService is not available"):
            service.download_attachment("msg1", "att1")
    
    def test_download_attachment_empty_message_id(self, test_db_session, temp_storage_dir, mock_gmail_service):
        """Test download with empty message ID"""
        service = AttachmentService(
            test_db_session,
            gmail_service=mock_gmail_service,
            storage_base_path=temp_storage_dir
        )
        with pytest.raises(AttachmentError, match="Message ID cannot be empty"):
            service.download_attachment("", "att1")
    
    def test_download_attachment_empty_attachment_id(self, test_db_session, temp_storage_dir, mock_gmail_service):
        """Test download with empty attachment ID"""
        service = AttachmentService(
            test_db_session,
            gmail_service=mock_gmail_service,
            storage_base_path=temp_storage_dir
        )
        with pytest.raises(AttachmentError, match="Attachment ID cannot be empty"):
            service.download_attachment("msg1", "")
    
    def test_download_attachment_success(self, test_db_session, temp_storage_dir, mock_gmail_service):
        """Test successful attachment download"""
        service = AttachmentService(
            test_db_session,
            gmail_service=mock_gmail_service,
            storage_base_path=temp_storage_dir
        )
        
        data, filename = service.download_attachment("msg1", "att1", filename="test.pdf")
        
        assert data == b"test attachment data"
        assert filename == "test.pdf"
    
    def test_download_attachment_with_default_filename(self, test_db_session, temp_storage_dir, mock_gmail_service):
        """Test download with default filename"""
        service = AttachmentService(
            test_db_session,
            gmail_service=mock_gmail_service,
            storage_base_path=temp_storage_dir
        )
        
        data, filename = service.download_attachment("msg1", "att1")
        
        assert data == b"test attachment data"
        assert "att1" in filename
    
    def test_store_attachment_no_email(self, test_db_session, temp_storage_dir):
        """Test store fails with None email"""
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        with pytest.raises(AttachmentError, match="Email cannot be None"):
            service.store_attachment(None, b"data", "test.pdf", "application/pdf", "att1")
    
    def test_store_attachment_empty_data(self, test_db_session, temp_storage_dir, sample_email):
        """Test store fails with empty data"""
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        with pytest.raises(AttachmentError, match="Attachment data cannot be empty"):
            service.store_attachment(sample_email, b"", "test.pdf", "application/pdf", "att1")
    
    def test_store_attachment_empty_filename(self, test_db_session, temp_storage_dir, sample_email):
        """Test store fails with empty filename"""
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        with pytest.raises(AttachmentError, match="Filename cannot be empty"):
            service.store_attachment(sample_email, b"data", "", "application/pdf", "att1")
    
    def test_store_attachment_success(self, test_db_session, temp_storage_dir, sample_email):
        """Test successful attachment storage"""
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        
        attachment = service.store_attachment(
            sample_email,
            b"test data",
            "test.pdf",
            "application/pdf",
            "att1"
        )
        
        assert attachment is not None
        assert attachment.email_id == sample_email.id
        assert attachment.filename == "test.pdf"
        assert attachment.size == len(b"test data")
        assert attachment.mime_type == "application/pdf"
        assert attachment.storage_path is not None
        
        # Verify file exists
        assert Path(attachment.storage_path).exists()
        with open(attachment.storage_path, 'rb') as f:
            assert f.read() == b"test data"
    
    def test_store_attachment_update_existing(self, test_db_session, temp_storage_dir, sample_email):
        """Test updating existing attachment"""
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        
        # Store initial attachment
        attachment1 = service.store_attachment(
            sample_email,
            b"old data",
            "test.pdf",
            "application/pdf",
            "att1"
        )
        
        # Update with new data
        attachment2 = service.store_attachment(
            sample_email,
            b"new data",
            "test.pdf",
            "application/pdf",
            "att1"
        )
        
        assert attachment1.id == attachment2.id
        assert attachment2.size == len(b"new data")
        with open(attachment2.storage_path, 'rb') as f:
            assert f.read() == b"new data"
    
    def test_download_and_store_attachment(self, test_db_session, temp_storage_dir, sample_email, mock_gmail_service):
        """Test download and store in one operation"""
        service = AttachmentService(
            test_db_session,
            gmail_service=mock_gmail_service,
            storage_base_path=temp_storage_dir
        )
        
        attachment = service.download_and_store_attachment(
            sample_email,
            "msg1",
            "att1",
            filename="test.pdf",
            mime_type="application/pdf"
        )
        
        assert attachment is not None
        assert attachment.filename == "test.pdf"
        assert Path(attachment.storage_path).exists()
    
    def test_download_and_store_existing(self, test_db_session, temp_storage_dir, sample_email, mock_gmail_service):
        """Test download and store returns existing attachment"""
        service = AttachmentService(
            test_db_session,
            gmail_service=mock_gmail_service,
            storage_base_path=temp_storage_dir
        )
        
        # Store attachment first
        attachment1 = service.store_attachment(
            sample_email,
            b"existing data",
            "test.pdf",
            "application/pdf",
            "att1"
        )
        
        # Try to download and store again
        attachment2 = service.download_and_store_attachment(
            sample_email,
            "msg1",
            "att1"
        )
        
        assert attachment1.id == attachment2.id
    
    def test_get_attachment(self, test_db_session, temp_storage_dir, sample_email):
        """Test getting attachment by ID"""
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        
        attachment = service.store_attachment(
            sample_email,
            b"data",
            "test.pdf",
            "application/pdf",
            "att1"
        )
        
        retrieved = service.get_attachment(attachment.id)
        
        assert retrieved is not None
        assert retrieved.id == attachment.id
        assert retrieved.filename == "test.pdf"
    
    def test_get_attachment_nonexistent(self, test_db_session, temp_storage_dir):
        """Test getting nonexistent attachment"""
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        result = service.get_attachment(9999)
        assert result is None
    
    def test_get_email_attachments(self, test_db_session, temp_storage_dir, sample_email):
        """Test getting all attachments for an email"""
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        
        # Create multiple attachments
        service.store_attachment(sample_email, b"data1", "file1.pdf", "application/pdf", "att1")
        service.store_attachment(sample_email, b"data2", "file2.pdf", "application/pdf", "att2")
        
        attachments = service.get_email_attachments(sample_email)
        
        assert len(attachments) == 2
        assert all(att.email_id == sample_email.id for att in attachments)
    
    def test_read_attachment_file(self, test_db_session, temp_storage_dir, sample_email):
        """Test reading attachment file from storage"""
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        
        attachment = service.store_attachment(
            sample_email,
            b"test file data",
            "test.pdf",
            "application/pdf",
            "att1"
        )
        
        data = service.read_attachment_file(attachment)
        
        assert data == b"test file data"
    
    def test_read_attachment_file_nonexistent(self, test_db_session, temp_storage_dir, sample_email):
        """Test reading nonexistent file"""
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        
        attachment = Attachment(
            email_id=sample_email.id,
            filename="nonexistent.pdf",
            storage_path="/nonexistent/path/file.pdf",
            mime_type="application/pdf",
            gmail_attachment_id="att1"
        )
        test_db_session.add(attachment)
        test_db_session.commit()
        
        data = service.read_attachment_file(attachment)
        
        assert data is None
    
    def test_search_emails_by_attachment_filename(self, test_db_session, temp_storage_dir):
        """Test searching emails by attachment filename"""
        email1 = Email(gmail_id="email1", subject="Test", from_email="test@example.com",
                      date=datetime.now(UTC), category="test")
        email2 = Email(gmail_id="email2", subject="Test", from_email="test@example.com",
                      date=datetime.now(UTC), category="test")
        test_db_session.add_all([email1, email2])
        test_db_session.commit()
        
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        service.store_attachment(email1, b"data", "report.pdf", "application/pdf", "att1")
        service.store_attachment(email2, b"data", "image.png", "image/png", "att2")
        
        results = service.search_emails_by_attachment(filename="report")
        
        assert len(results) == 1
        assert results[0].id == email1.id
    
    def test_search_emails_by_attachment_mime_type(self, test_db_session, temp_storage_dir):
        """Test searching emails by MIME type"""
        email1 = Email(gmail_id="email1", subject="Test", from_email="test@example.com",
                      date=datetime.now(UTC), category="test")
        email2 = Email(gmail_id="email2", subject="Test", from_email="test@example.com",
                      date=datetime.now(UTC), category="test")
        test_db_session.add_all([email1, email2])
        test_db_session.commit()
        
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        service.store_attachment(email1, b"data", "file.pdf", "application/pdf", "att1")
        service.store_attachment(email2, b"data", "image.png", "image/png", "att2")
        
        results = service.search_emails_by_attachment(mime_type="application/pdf")
        
        assert len(results) == 1
        assert results[0].id == email1.id
    
    def test_search_emails_by_attachment_size(self, test_db_session, temp_storage_dir):
        """Test searching emails by attachment size"""
        email1 = Email(gmail_id="email1", subject="Test", from_email="test@example.com",
                      date=datetime.now(UTC), category="test")
        email2 = Email(gmail_id="email2", subject="Test", from_email="test@example.com",
                      date=datetime.now(UTC), category="test")
        test_db_session.add_all([email1, email2])
        test_db_session.commit()
        
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        service.store_attachment(email1, b"x" * 1000, "large.pdf", "application/pdf", "att1")
        service.store_attachment(email2, b"x" * 100, "small.pdf", "application/pdf", "att2")
        
        results = service.search_emails_by_attachment(min_size=500)
        
        assert len(results) == 1
        assert results[0].id == email1.id
    
    def test_get_attachment_count_by_type(self, test_db_session, temp_storage_dir, sample_email):
        """Test getting attachment count by MIME type"""
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        
        service.store_attachment(sample_email, b"data", "file1.pdf", "application/pdf", "att1")
        service.store_attachment(sample_email, b"data", "file2.pdf", "application/pdf", "att2")
        service.store_attachment(sample_email, b"data", "image.png", "image/png", "att3")
        
        counts = service.get_attachment_count_by_type()
        
        assert counts.get("application/pdf") == 2
        assert counts.get("image/png") == 1
    
    def test_can_preview(self, test_db_session, temp_storage_dir, sample_email):
        """Test can_preview method"""
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        
        # PDF should be previewable
        pdf_attachment = Attachment(
            email_id=sample_email.id,
            filename="test.pdf",
            mime_type="application/pdf",
            gmail_attachment_id="att1"
        )
        assert service.can_preview(pdf_attachment) is True
        
        # Image should be previewable
        image_attachment = Attachment(
            email_id=sample_email.id,
            filename="test.png",
            mime_type="image/png",
            gmail_attachment_id="att2"
        )
        assert service.can_preview(image_attachment) is True
        
        # Unknown type should not be previewable
        unknown_attachment = Attachment(
            email_id=sample_email.id,
            filename="test.bin",
            mime_type="application/octet-stream",
            gmail_attachment_id="att3"
        )
        assert service.can_preview(unknown_attachment) is False
    
    def test_is_image(self, test_db_session, temp_storage_dir, sample_email):
        """Test is_image method"""
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        
        image_attachment = Attachment(
            email_id=sample_email.id,
            filename="test.png",
            mime_type="image/png",
            gmail_attachment_id="att1"
        )
        assert service.is_image(image_attachment) is True
        
        pdf_attachment = Attachment(
            email_id=sample_email.id,
            filename="test.pdf",
            mime_type="application/pdf",
            gmail_attachment_id="att2"
        )
        assert service.is_image(pdf_attachment) is False
    
    def test_is_pdf(self, test_db_session, temp_storage_dir, sample_email):
        """Test is_pdf method"""
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        
        pdf_attachment = Attachment(
            email_id=sample_email.id,
            filename="test.pdf",
            mime_type="application/pdf",
            gmail_attachment_id="att1"
        )
        assert service.is_pdf(pdf_attachment) is True
        
        image_attachment = Attachment(
            email_id=sample_email.id,
            filename="test.png",
            mime_type="image/png",
            gmail_attachment_id="att2"
        )
        assert service.is_pdf(image_attachment) is False
    
    def test_delete_attachment(self, test_db_session, temp_storage_dir, sample_email):
        """Test deleting attachment"""
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        
        attachment = service.store_attachment(
            sample_email,
            b"data",
            "test.pdf",
            "application/pdf",
            "att1"
        )
        
        file_path = Path(attachment.storage_path)
        assert file_path.exists()
        
        result = service.delete_attachment(attachment.id, delete_file=True)
        
        assert result is True
        assert service.get_attachment(attachment.id) is None
        assert not file_path.exists()
    
    def test_delete_attachment_keep_file(self, test_db_session, temp_storage_dir, sample_email):
        """Test deleting attachment but keeping file"""
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        
        attachment = service.store_attachment(
            sample_email,
            b"data",
            "test.pdf",
            "application/pdf",
            "att1"
        )
        
        file_path = Path(attachment.storage_path)
        
        result = service.delete_attachment(attachment.id, delete_file=False)
        
        assert result is True
        assert service.get_attachment(attachment.id) is None
        assert file_path.exists()  # File should still exist
    
    def test_delete_attachment_nonexistent(self, test_db_session, temp_storage_dir):
        """Test deleting nonexistent attachment"""
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        result = service.delete_attachment(9999)
        assert result is False
    
    def test_guess_mime_type(self, test_db_session, temp_storage_dir):
        """Test MIME type guessing from filename"""
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        
        assert service._guess_mime_type("test.pdf") == "application/pdf"
        assert service._guess_mime_type("test.png") == "image/png"
        assert service._guess_mime_type("test.jpg") == "image/jpeg"
        assert service._guess_mime_type("test.txt") == "text/plain"
        assert service._guess_mime_type("test.unknown") == "application/octet-stream"
    
    def test_repr(self, test_db_session, temp_storage_dir):
        """Test string representation"""
        service = AttachmentService(test_db_session, storage_base_path=temp_storage_dir)
        repr_str = repr(service)
        assert "AttachmentService" in repr_str
