"""
Database Test: Relationships and Foreign Keys

Tests: Email-Attachment, Email-Thread relationships
Data Integrity: Foreign keys, cascade deletes, orphan prevention
Performance: Relationship queries efficient
"""

import pytest
from datetime import datetime
from sqlalchemy.exc import IntegrityError

from src.models.email_models import Email, Attachment, Thread


class TestEmailAttachmentRelationship:
    """Test Email-Attachment one-to-many relationship"""
    
    def test_email_has_attachments(self, test_db_session, sample_email_data):
        """
        Test: Email can have multiple attachments
        Against: One-to-many relationship requirement
        Expected: Email.attachments returns all attachments
        """
        # Arrange
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.commit()
        
        # Add attachments
        for i in range(3):
            attachment = Attachment(
                email_id=email.id,
                filename=f"file{i}.pdf",
                size=1024 * (i + 1),
                mime_type="application/pdf",
                gmail_attachment_id=f"att{i}"
            )
            test_db_session.add(attachment)
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Assert
        assert len(email.attachments) == 3
        assert all(att.email_id == email.id for att in email.attachments)
    
    def test_attachment_references_email(self, test_db_session, sample_email_data):
        """
        Test: Attachment references parent email
        Against: Foreign key relationship requirement
        Expected: Attachment.email returns parent email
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
        test_db_session.refresh(attachment)
        
        # Assert
        assert attachment.email is not None
        assert attachment.email.id == email.id
        assert attachment.email.gmail_id == email.gmail_id
    
    def test_cascade_delete_attachments(self, test_db_session, sample_email_data):
        """
        Test: Deleting email cascades to attachments
        Against: Cascade delete requirement
        Expected: Attachments deleted when email deleted
        """
        # Arrange
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.commit()
        
        attachment1 = Attachment(
            email_id=email.id,
            filename="file1.pdf",
            size=1024,
            mime_type="application/pdf",
            gmail_attachment_id="att1"
        )
        attachment2 = Attachment(
            email_id=email.id,
            filename="file2.pdf",
            size=2048,
            mime_type="application/pdf",
            gmail_attachment_id="att2"
        )
        test_db_session.add(attachment1)
        test_db_session.add(attachment2)
        test_db_session.commit()
        
        attachment_ids = [attachment1.id, attachment2.id]
        
        # Act - Delete email
        test_db_session.delete(email)
        test_db_session.commit()
        
        # Assert - Attachments should be deleted
        remaining_attachments = test_db_session.query(Attachment).filter(
            Attachment.id.in_(attachment_ids)
        ).all()
        assert len(remaining_attachments) == 0
    
    def test_invalid_foreign_key(self, test_db_session):
        """
        Test: Cannot create attachment with invalid email_id
        Against: Foreign key constraint requirement
        Expected: IntegrityError raised
        """
        # Act & Assert
        attachment = Attachment(
            email_id=99999,  # Non-existent email ID
            filename="invalid.pdf",
            size=1024,
            mime_type="application/pdf",
            gmail_attachment_id="att_invalid"
        )
        test_db_session.add(attachment)
        
        with pytest.raises(IntegrityError):
            test_db_session.commit()
    
    def test_orphaned_attachments_prevented(self, test_db_session, sample_email_data):
        """
        Test: Attachments cannot exist without parent email
        Against: Orphan prevention requirement
        Expected: All attachments have valid email_id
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
        
        # Act - Try to delete email (should cascade to attachment)
        test_db_session.delete(email)
        test_db_session.commit()
        
        # Assert - No orphaned attachments
        orphans = test_db_session.query(Attachment).filter(
            Attachment.email_id == email.id
        ).all()
        assert len(orphans) == 0


class TestEmailThreadRelationship:
    """Test Email-Thread many-to-one relationship"""
    
    def test_emails_belong_to_thread(self, test_db_session, sample_email_data):
        """
        Test: Multiple emails can belong to same thread
        Against: Many-to-one relationship requirement
        Expected: Thread has multiple emails
        """
        # Arrange - Create thread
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
        
        # Create emails in thread
        for i in range(3):
            email_data = sample_email_data.copy()
            email_data["gmail_id"] = f"email_{i}"
            email_data["thread_id"] = "thread123"
            email = Email(**email_data)
            test_db_session.add(email)
        test_db_session.commit()
        
        # Assert
        emails_in_thread = test_db_session.query(Email).filter_by(
            thread_id="thread123"
        ).all()
        assert len(emails_in_thread) == 3
    
    def test_email_can_exist_without_thread(self, test_db_session, sample_email_data):
        """
        Test: Email can exist without thread_id (nullable)
        Against: Nullable foreign key requirement
        Expected: Email created with NULL thread_id
        """
        # Arrange
        email_data = sample_email_data.copy()
        email_data["thread_id"] = None
        
        # Act
        email = Email(**email_data)
        test_db_session.add(email)
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Assert
        assert email.id is not None
        assert email.thread_id is None
    
    def test_thread_deletion_not_cascade_to_emails(
        self,
        test_db_session,
        sample_email_data
    ):
        """
        Test: Deleting thread does not delete emails
        Against: No cascade delete on thread requirement
        Expected: Emails remain after thread deleted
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
        
        email_data = sample_email_data.copy()
        email_data["thread_id"] = "thread123"
        email = Email(**email_data)
        test_db_session.add(email)
        test_db_session.commit()
        email_id = email.id
        
        # Act - Delete thread
        test_db_session.delete(thread)
        test_db_session.commit()
        
        # Assert - Email still exists
        remaining_email = test_db_session.query(Email).filter_by(
            id=email_id
        ).first()
        assert remaining_email is not None
        # thread_id might be NULL or still reference deleted thread
    
    def test_query_emails_with_thread_join(self, test_db_session, sample_email_data):
        """
        Test: Join query between emails and threads
        Against: Relationship query requirement
        Expected: Efficient join queries work
        """
        # Arrange
        thread = Thread(
            gmail_thread_id="thread123",
            subject="Test Thread",
            participants=["user1@example.com"],
            message_count=2,
            last_message_date=datetime.now(),
            first_date=datetime.now()
        )
        test_db_session.add(thread)
        test_db_session.commit()
        
        for i in range(2):
            email_data = sample_email_data.copy()
            email_data["gmail_id"] = f"email_{i}"
            email_data["thread_id"] = "thread123"
            email = Email(**email_data)
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Join query
        results = test_db_session.query(Email, Thread).join(
            Thread,
            Email.thread_id == Thread.gmail_thread_id
        ).all()
        
        # Assert
        assert len(results) == 2
        for email, thread in results:
            assert email.thread_id == thread.gmail_thread_id


class TestComplexRelationships:
    """Test complex relationship scenarios"""
    
    def test_email_with_attachments_and_thread(
        self,
        test_db_session,
        sample_email_data
    ):
        """
        Test: Email with both attachments and thread
        Against: Multiple relationship requirement
        Expected: All relationships work together
        """
        # Arrange - Create thread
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
        
        # Create email with thread
        email_data = sample_email_data.copy()
        email_data["thread_id"] = "thread123"
        email = Email(**email_data)
        test_db_session.add(email)
        test_db_session.commit()
        
        # Add attachments
        for i in range(2):
            attachment = Attachment(
                email_id=email.id,
                filename=f"file{i}.pdf",
                size=1024,
                mime_type="application/pdf",
                gmail_attachment_id=f"att{i}"
            )
            test_db_session.add(attachment)
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Assert
        assert email.thread_id == "thread123"
        assert len(email.attachments) == 2
    
    def test_bulk_relationship_query(self, test_db_session, sample_email_data):
        """
        Test: Bulk query with relationships
        Against: Performance requirement
        Expected: Efficient bulk queries with joins
        """
        # Arrange - Create multiple emails with attachments
        for i in range(5):
            email_data = sample_email_data.copy()
            email_data["gmail_id"] = f"bulk_email_{i}"
            email = Email(**email_data)
            test_db_session.add(email)
            test_db_session.commit()
            
            # Add 2 attachments per email
            for j in range(2):
                attachment = Attachment(
                    email_id=email.id,
                    filename=f"file_{i}_{j}.pdf",
                    size=1024,
                    mime_type="application/pdf",
                    gmail_attachment_id=f"att_{i}_{j}"
                )
                test_db_session.add(attachment)
        test_db_session.commit()
        
        # Act - Query all emails with attachments
        emails_with_attachments = test_db_session.query(Email).filter(
            Email.has_attachments == True
        ).all()
        
        # Assert
        assert len(emails_with_attachments) >= 5
        for email in emails_with_attachments:
            assert len(email.attachments) > 0
    
    def test_relationship_integrity_on_update(
        self,
        test_db_session,
        sample_email_data
    ):
        """
        Test: Relationships maintained during updates
        Against: Data integrity requirement
        Expected: Relationships stay valid after updates
        """
        # Arrange
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.commit()
        
        attachment = Attachment(
            email_id=email.id,
            filename="original.pdf",
            size=1024,
            mime_type="application/pdf",
            gmail_attachment_id="att_orig"
        )
        test_db_session.add(attachment)
        test_db_session.commit()
        
        # Act - Update email
        email.subject = "Updated Subject"
        test_db_session.commit()
        test_db_session.refresh(attachment)
        
        # Assert - Relationship still valid
        assert attachment.email_id == email.id
        assert attachment.email.subject == "Updated Subject"
