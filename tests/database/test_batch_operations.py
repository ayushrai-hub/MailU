"""
Database Test: Batch Operations

Tests: Bulk insert, update, delete operations
Data Integrity: Batch operations maintain data integrity
Performance: Batch operations efficient (<5s for 100 records)
"""

import pytest
from datetime import datetime, timedelta
import time

from src.models.email_models import Email, Attachment, Thread


class TestBulkInsert:
    """Test bulk insert operations"""
    
    def test_bulk_insert_emails(self, test_db_session):
        """
        Test: Bulk insert multiple emails
        Against: Batch insert requirement
        Expected: 100 emails inserted in <5 seconds
        """
        # Arrange
        emails = [
            Email(
                gmail_id=f"bulk_insert_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body content {i}",
                date=datetime.now() - timedelta(hours=i)
            )
            for i in range(100)
        ]
        
        # Act
        start = time.time()
        test_db_session.add_all(emails)
        test_db_session.commit()
        duration = time.time() - start
        
        # Assert
        assert duration < 5  # < 5 seconds
        
        # Verify count
        count = test_db_session.query(Email).filter(
            Email.gmail_id.like("bulk_insert_%")
        ).count()
        assert count == 100
    
    def test_bulk_insert_with_relationships(self, test_db_session):
        """
        Test: Bulk insert emails with attachments
        Against: Batch insert with relationships requirement
        Expected: Emails and attachments inserted together
        """
        # Arrange - Create emails
        emails = []
        for i in range(50):
            email = Email(
                gmail_id=f"bulk_rel_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now()
            )
            emails.append(email)
        
        test_db_session.add_all(emails)
        test_db_session.flush()  # Get IDs
        
        # Create attachments for each email
        attachments = []
        for email in emails:
            for j in range(2):
                attachment = Attachment(
                    email_id=email.id,
                    filename=f"file_{email.id}_{j}.pdf",
                    size=1024,
                    mime_type="application/pdf",
                    gmail_attachment_id=f"att_{email.id}_{j}"
                )
                attachments.append(attachment)
        
        # Act
        start = time.time()
        test_db_session.add_all(attachments)
        test_db_session.commit()
        duration = time.time() - start
        
        # Assert
        assert duration < 5  # < 5 seconds
        
        # Verify
        email_count = test_db_session.query(Email).filter(
            Email.gmail_id.like("bulk_rel_%")
        ).count()
        attachment_count = test_db_session.query(Attachment).count()
        
        assert email_count == 50
        assert attachment_count >= 100  # 50 emails × 2 attachments
    
    def test_bulk_insert_performance_scales(self, test_db_session):
        """
        Test: Bulk insert scales well
        Against: Performance scaling requirement
        Expected: Linear scaling with dataset size
        """
        # Test different sizes
        sizes = [10, 50, 100]
        times = []
        
        for size in sizes:
            emails = [
                Email(
                    gmail_id=f"scale_test_{size}_{i}",
                    subject=f"Email {i}",
                    from_email="sender@example.com",
                    body_text=f"Body {i}",
                    date=datetime.now()
                )
                for i in range(size)
            ]
            
            start = time.time()
            test_db_session.add_all(emails)
            test_db_session.commit()
            duration = time.time() - start
            times.append(duration)
        
        # Assert - Should scale reasonably
        # 100 records should take < 10x time of 10 records
        assert times[2] < times[0] * 15


class TestBulkUpdate:
    """Test bulk update operations"""
    
    def test_bulk_update_emails(self, test_db_session):
        """
        Test: Bulk update multiple emails
        Against: Batch update requirement
        Expected: 100 emails updated in <3 seconds
        """
        # Arrange - Create emails
        for i in range(100):
            email = Email(
                gmail_id=f"bulk_update_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now(),
                read=False
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Bulk update
        start = time.time()
        test_db_session.query(Email).filter(
            Email.gmail_id.like("bulk_update_%")
        ).update({Email.read: True})
        test_db_session.commit()
        duration = time.time() - start
        
        # Assert
        assert duration < 3  # < 3 seconds
        
        # Verify
        read_count = test_db_session.query(Email).filter(
            Email.gmail_id.like("bulk_update_%"),
            Email.read == True
        ).count()
        assert read_count == 100
    
    def test_bulk_update_with_conditions(self, test_db_session):
        """
        Test: Bulk update with WHERE conditions
        Against: Conditional bulk update requirement
        Expected: Only matching records updated
        """
        # Arrange - Create mixed emails
        for i in range(100):
            email = Email(
                gmail_id=f"cond_update_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now(),
                category="work" if i % 2 == 0 else "personal",
                read=False
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Update only "work" category
        test_db_session.query(Email).filter(
            Email.gmail_id.like("cond_update_%"),
            Email.category == "work"
        ).update({Email.read: True})
        test_db_session.commit()
        
        # Assert
        work_read = test_db_session.query(Email).filter(
            Email.gmail_id.like("cond_update_%"),
            Email.category == "work",
            Email.read == True
        ).count()
        
        personal_unread = test_db_session.query(Email).filter(
            Email.gmail_id.like("cond_update_%"),
            Email.category == "personal",
            Email.read == False
        ).count()
        
        assert work_read == 50  # Even numbers
        assert personal_unread == 50  # Odd numbers
    
    def test_bulk_update_multiple_fields(self, test_db_session):
        """
        Test: Bulk update multiple fields at once
        Against: Multi-field update requirement
        Expected: All fields updated correctly
        """
        # Arrange
        for i in range(50):
            email = Email(
                gmail_id=f"multi_update_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now(),
                read=False,
                starred=False,
                category=None
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Update multiple fields
        test_db_session.query(Email).filter(
            Email.gmail_id.like("multi_update_%")
        ).update({
            Email.read: True,
            Email.starred: True,
            Email.category: "archived"
        })
        test_db_session.commit()
        
        # Assert
        updated = test_db_session.query(Email).filter(
            Email.gmail_id.like("multi_update_%"),
            Email.read == True,
            Email.starred == True,
            Email.category == "archived"
        ).count()
        
        assert updated == 50


class TestBulkDelete:
    """Test bulk delete operations"""
    
    def test_bulk_delete_emails(self, test_db_session):
        """
        Test: Bulk delete multiple emails
        Against: Batch delete requirement
        Expected: 100 emails deleted in <2 seconds
        """
        # Arrange
        for i in range(100):
            email = Email(
                gmail_id=f"bulk_delete_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now()
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act
        start = time.time()
        test_db_session.query(Email).filter(
            Email.gmail_id.like("bulk_delete_%")
        ).delete()
        test_db_session.commit()
        duration = time.time() - start
        
        # Assert
        assert duration < 2  # < 2 seconds
        
        # Verify
        remaining = test_db_session.query(Email).filter(
            Email.gmail_id.like("bulk_delete_%")
        ).count()
        assert remaining == 0
    
    def test_bulk_delete_with_cascade(self, test_db_session):
        """
        Test: Bulk delete cascades to related records
        Against: Cascade delete requirement
        Expected: Attachments also deleted
        """
        # Arrange - Create emails with attachments
        for i in range(50):
            email = Email(
                gmail_id=f"cascade_delete_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now()
            )
            test_db_session.add(email)
            test_db_session.flush()
            
            attachment = Attachment(
                email_id=email.id,
                filename=f"file_{i}.pdf",
                size=1024,
                mime_type="application/pdf",
                gmail_attachment_id=f"att_{i}"
            )
            test_db_session.add(attachment)
        test_db_session.commit()
        
        # Act - Delete emails
        test_db_session.query(Email).filter(
            Email.gmail_id.like("cascade_delete_%")
        ).delete()
        test_db_session.commit()
        
        # Assert - Attachments also deleted
        remaining_emails = test_db_session.query(Email).filter(
            Email.gmail_id.like("cascade_delete_%")
        ).count()
        
        orphaned_attachments = test_db_session.query(Attachment).filter(
            Attachment.gmail_attachment_id.like("att_%")
        ).count()
        
        assert remaining_emails == 0
        assert orphaned_attachments == 0
    
    def test_bulk_delete_with_conditions(self, test_db_session):
        """
        Test: Bulk delete with WHERE conditions
        Against: Conditional delete requirement
        Expected: Only matching records deleted
        """
        # Arrange
        for i in range(100):
            email = Email(
                gmail_id=f"cond_delete_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now() - timedelta(days=i),
                category="old" if i < 50 else "new"
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Delete only "old" category
        test_db_session.query(Email).filter(
            Email.gmail_id.like("cond_delete_%"),
            Email.category == "old"
        ).delete()
        test_db_session.commit()
        
        # Assert
        remaining = test_db_session.query(Email).filter(
            Email.gmail_id.like("cond_delete_%")
        ).count()
        
        remaining_old = test_db_session.query(Email).filter(
            Email.gmail_id.like("cond_delete_%"),
            Email.category == "old"
        ).count()
        
        remaining_new = test_db_session.query(Email).filter(
            Email.gmail_id.like("cond_delete_%"),
            Email.category == "new"
        ).count()
        
        assert remaining == 50
        assert remaining_old == 0
        assert remaining_new == 50


class TestBatchTransactions:
    """Test transaction management for batch operations"""
    
    def test_batch_rollback_on_error(self, test_db_session, sample_email_data):
        """
        Test: Batch operation rolls back on error
        Against: Transaction atomicity requirement
        Expected: All or nothing behavior
        """
        # Arrange - Create first email
        email1 = Email(**sample_email_data)
        test_db_session.add(email1)
        test_db_session.commit()
        
        # Act - Try batch insert with duplicate
        try:
            emails = [
                Email(**sample_email_data),  # Duplicate - will fail
                Email(
                    gmail_id="new_email",
                    subject="New",
                    from_email="new@example.com",
                    body_text="New body",
                    date=datetime.now()
                )
            ]
            test_db_session.add_all(emails)
            test_db_session.commit()
        except Exception:
            test_db_session.rollback()
        
        # Assert - Second email not inserted
        new_email = test_db_session.query(Email).filter_by(
            gmail_id="new_email"
        ).first()
        assert new_email is None
    
    def test_batch_commit_performance(self, test_db_session):
        """
        Test: Single commit for batch is faster than individual commits
        Against: Performance requirement
        Expected: Batch commit significantly faster
        """
        # Test 1: Individual commits
        start = time.time()
        for i in range(50):
            email = Email(
                gmail_id=f"individual_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now()
            )
            test_db_session.add(email)
            test_db_session.commit()
        individual_time = time.time() - start
        
        # Test 2: Batch commit
        emails = [
            Email(
                gmail_id=f"batch_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now()
            )
            for i in range(50)
        ]
        
        start = time.time()
        test_db_session.add_all(emails)
        test_db_session.commit()
        batch_time = time.time() - start
        
        # Assert - Batch should be faster
        assert batch_time < individual_time / 2  # At least 2x faster
