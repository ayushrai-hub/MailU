"""
Database Test: CRUD Operations

Tests: Create, Read, Update, Delete operations for all models
Data Integrity: Verify data stored and retrieved correctly
Performance: CRUD operations complete quickly
"""

import pytest
from datetime import datetime
from sqlalchemy.exc import IntegrityError

from src.models.email_models import Email, Attachment, Thread, Category


class TestEmailCRUD:
    """CRUD tests for Email model"""
    
    def test_create_email(self, test_db_session, sample_email_data):
        """
        Test: Create email in database
        Against: Database schema requirement
        Expected: Email created with all fields
        """
        # Act
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Assert
        assert email.id is not None
        assert email.gmail_id == sample_email_data["gmail_id"]
        assert email.subject == sample_email_data["subject"]
        assert email.from_email == sample_email_data["from_email"]
        assert email.body_text == sample_email_data["body_text"]
    
    def test_read_email_by_id(self, test_db_session, sample_email_data):
        """
        Test: Read email by ID
        Against: Database query requirement
        Expected: Email retrieved with correct data
        """
        # Arrange
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.commit()
        email_id = email.id
        
        # Act
        retrieved = test_db_session.query(Email).filter_by(id=email_id).first()
        
        # Assert
        assert retrieved is not None
        assert retrieved.id == email_id
        assert retrieved.gmail_id == sample_email_data["gmail_id"]
    
    def test_read_email_by_gmail_id(self, test_db_session, sample_email_data):
        """
        Test: Read email by gmail_id
        Against: Database query requirement
        Expected: Email retrieved by gmail_id
        """
        # Arrange
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.commit()
        
        # Act
        retrieved = test_db_session.query(Email).filter_by(
            gmail_id=sample_email_data["gmail_id"]
        ).first()
        
        # Assert
        assert retrieved is not None
        assert retrieved.gmail_id == sample_email_data["gmail_id"]
    
    def test_update_email_fields(self, test_db_session, sample_email_data):
        """
        Test: Update email fields
        Against: Database update requirement
        Expected: Fields updated correctly
        """
        # Arrange
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Update multiple fields
        email.read = True
        email.starred = True
        email.category = "work"
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Assert
        assert email.read is True
        assert email.starred is True
        assert email.category == "work"
    
    def test_delete_email(self, test_db_session, sample_email_data):
        """
        Test: Delete email
        Against: Database delete requirement
        Expected: Email deleted successfully
        """
        # Arrange
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.commit()
        email_id = email.id
        
        # Act
        test_db_session.delete(email)
        test_db_session.commit()
        
        # Assert
        deleted = test_db_session.query(Email).filter_by(id=email_id).first()
        assert deleted is None
    
    def test_bulk_create_emails(self, test_db_session):
        """
        Test: Bulk create multiple emails
        Against: Database batch insert requirement
        Expected: Multiple emails created efficiently
        """
        # Arrange
        emails = [
            Email(
                gmail_id=f"bulk_{i}",
                subject=f"Email {i}",
                from_email=f"sender{i}@example.com",
                body_text=f"Body {i}",
                date=datetime.now()
            )
            for i in range(10)
        ]
        
        # Act
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        # Assert
        count = test_db_session.query(Email).count()
        assert count == 10
    
    def test_read_all_emails(self, test_db_session):
        """
        Test: Read all emails
        Against: Database query requirement
        Expected: All emails retrieved
        """
        # Arrange
        for i in range(5):
            email = Email(
                gmail_id=f"read_all_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now()
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act
        all_emails = test_db_session.query(Email).all()
        
        # Assert
        assert len(all_emails) == 5
    
    def test_update_multiple_emails(self, test_db_session):
        """
        Test: Update multiple emails at once
        Against: Database batch update requirement
        Expected: Multiple emails updated
        """
        # Arrange
        for i in range(3):
            email = Email(
                gmail_id=f"update_bulk_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now(),
                read=False
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act
        test_db_session.query(Email).filter(
            Email.gmail_id.like("update_bulk_%")
        ).update({Email.read: True})
        test_db_session.commit()
        
        # Assert
        updated = test_db_session.query(Email).filter_by(read=True).all()
        assert len(updated) == 3
    
    def test_delete_multiple_emails(self, test_db_session):
        """
        Test: Delete multiple emails
        Against: Database batch delete requirement
        Expected: Multiple emails deleted
        """
        # Arrange
        for i in range(3):
            email = Email(
                gmail_id=f"delete_bulk_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now()
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act
        test_db_session.query(Email).filter(
            Email.gmail_id.like("delete_bulk_%")
        ).delete()
        test_db_session.commit()
        
        # Assert
        remaining = test_db_session.query(Email).filter(
            Email.gmail_id.like("delete_bulk_%")
        ).count()
        assert remaining == 0


class TestAttachmentCRUD:
    """CRUD tests for Attachment model"""
    
    def test_create_attachment(self, test_db_session, sample_email_data):
        """
        Test: Create attachment
        Against: Database schema requirement
        Expected: Attachment created with foreign key
        """
        # Arrange
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.commit()
        
        # Act
        attachment = Attachment(
            email_id=email.id,
            filename="test.pdf",
            size=1024,
            mime_type="application/pdf",
            gmail_attachment_id="att123"
        )
        test_db_session.add(attachment)
        test_db_session.commit()
        test_db_session.refresh(attachment)
        
        # Assert
        assert attachment.id is not None
        assert attachment.email_id == email.id
        assert attachment.filename == "test.pdf"
    
    def test_read_attachment(self, test_db_session, sample_email_data):
        """
        Test: Read attachment by ID
        Against: Database query requirement
        Expected: Attachment retrieved correctly
        """
        # Arrange
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.commit()
        
        attachment = Attachment(
            email_id=email.id,
            filename="test.pdf",
            size=1024,
            mime_type="application/pdf",
            gmail_attachment_id="att123"
        )
        test_db_session.add(attachment)
        test_db_session.commit()
        attachment_id = attachment.id
        
        # Act
        retrieved = test_db_session.query(Attachment).filter_by(
            id=attachment_id
        ).first()
        
        # Assert
        assert retrieved is not None
        assert retrieved.filename == "test.pdf"
    
    def test_update_attachment(self, test_db_session, sample_email_data):
        """
        Test: Update attachment fields
        Against: Database update requirement
        Expected: Attachment updated correctly
        """
        # Arrange
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.commit()
        
        attachment = Attachment(
            email_id=email.id,
            filename="test.pdf",
            size=1024,
            mime_type="application/pdf",
            gmail_attachment_id="att123"
        )
        test_db_session.add(attachment)
        test_db_session.commit()
        
        # Act
        attachment.filename = "updated.pdf"
        attachment.size = 2048
        test_db_session.commit()
        test_db_session.refresh(attachment)
        
        # Assert
        assert attachment.filename == "updated.pdf"
        assert attachment.size == 2048
    
    def test_delete_attachment(self, test_db_session, sample_email_data):
        """
        Test: Delete attachment
        Against: Database delete requirement
        Expected: Attachment deleted successfully
        """
        # Arrange
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.commit()
        
        attachment = Attachment(
            email_id=email.id,
            filename="test.pdf",
            size=1024,
            mime_type="application/pdf",
            gmail_attachment_id="att123"
        )
        test_db_session.add(attachment)
        test_db_session.commit()
        attachment_id = attachment.id
        
        # Act
        test_db_session.delete(attachment)
        test_db_session.commit()
        
        # Assert
        deleted = test_db_session.query(Attachment).filter_by(
            id=attachment_id
        ).first()
        assert deleted is None


class TestThreadCRUD:
    """CRUD tests for Thread model"""
    
    def test_create_thread(self, test_db_session):
        """
        Test: Create thread
        Against: Database schema requirement
        Expected: Thread created with all fields
        """
        # Act
        thread = Thread(
            gmail_thread_id="thread123",
            subject="Test Thread",
            participants=["user1@example.com", "user2@example.com"],
            message_count=2,
            last_message_date=datetime.now(),
            first_date=datetime.now()
        )
        test_db_session.add(thread)
        test_db_session.commit()
        test_db_session.refresh(thread)
        
        # Assert
        assert thread.id is not None
        assert thread.gmail_thread_id == "thread123"
        assert len(thread.participants) == 2
    
    def test_read_thread(self, test_db_session):
        """
        Test: Read thread by ID
        Against: Database query requirement
        Expected: Thread retrieved correctly
        """
        # Arrange
        thread = Thread(
            gmail_thread_id="thread123",
            subject="Test Thread",
            participants=["user1@example.com"],
            message_count=1,
            last_message_date=datetime.now(),
            first_date=datetime.now()
        )
        test_db_session.add(thread)
        test_db_session.commit()
        thread_id = thread.id
        
        # Act
        retrieved = test_db_session.query(Thread).filter_by(
            id=thread_id
        ).first()
        
        # Assert
        assert retrieved is not None
        assert retrieved.gmail_thread_id == "thread123"
    
    def test_update_thread(self, test_db_session):
        """
        Test: Update thread fields
        Against: Database update requirement
        Expected: Thread updated correctly
        """
        # Arrange
        thread = Thread(
            gmail_thread_id="thread123",
            subject="Test Thread",
            participants=["user1@example.com"],
            message_count=1,
            last_message_date=datetime.now(),
            first_date=datetime.now()
        )
        test_db_session.add(thread)
        test_db_session.commit()
        
        # Act
        thread.message_count = 2
        thread.participants = ["user1@example.com", "user2@example.com"]
        test_db_session.commit()
        test_db_session.refresh(thread)
        
        # Assert
        assert thread.message_count == 2
        assert len(thread.participants) == 2
    
    def test_delete_thread(self, test_db_session):
        """
        Test: Delete thread
        Against: Database delete requirement
        Expected: Thread deleted successfully
        """
        # Arrange
        thread = Thread(
            gmail_thread_id="thread123",
            subject="Test Thread",
            participants=["user1@example.com"],
            message_count=1,
            last_message_date=datetime.now(),
            first_date=datetime.now()
        )
        test_db_session.add(thread)
        test_db_session.commit()
        thread_id = thread.id
        
        # Act
        test_db_session.delete(thread)
        test_db_session.commit()
        
        # Assert
        deleted = test_db_session.query(Thread).filter_by(id=thread_id).first()
        assert deleted is None
