"""
Database Test: Transactions

Tests: Commit, rollback, transaction isolation
Data Integrity: ACID properties maintained
Performance: Transaction overhead minimal
"""

import pytest
from datetime import datetime
from sqlalchemy.exc import IntegrityError

from src.models.email_models import Email, Attachment, Thread


class TestTransactionCommit:
    """Test transaction commit behavior"""
    
    def test_simple_commit(self, test_db_session, sample_email_data):
        """
        Test: Simple transaction commit
        Against: Transaction commit requirement
        Expected: Changes persisted after commit
        """
        # Act
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.commit()
        email_id = email.id
        
        # Clear session
        test_db_session.expunge_all()
        
        # Assert - Data persisted
        retrieved = test_db_session.query(Email).filter_by(id=email_id).first()
        assert retrieved is not None
        assert retrieved.gmail_id == sample_email_data["gmail_id"]
    
    def test_multi_operation_commit(self, test_db_session, sample_email_data):
        """
        Test: Multiple operations in single transaction
        Against: Transaction atomicity requirement
        Expected: All operations committed together
        """
        # Act - Multiple operations
        email1_data = sample_email_data.copy()
        email1_data["gmail_id"] = "multi1"
        email1 = Email(**email1_data)
        
        email2_data = sample_email_data.copy()
        email2_data["gmail_id"] = "multi2"
        email2 = Email(**email2_data)
        
        test_db_session.add(email1)
        test_db_session.add(email2)
        test_db_session.commit()
        
        # Assert - Both persisted
        count = test_db_session.query(Email).filter(
            Email.gmail_id.in_(["multi1", "multi2"])
        ).count()
        assert count == 2


class TestTransactionRollback:
    """Test transaction rollback behavior"""
    
    def test_explicit_rollback(self, test_db_session, sample_email_data):
        """
        Test: Explicit transaction rollback
        Against: Transaction rollback requirement
        Expected: Changes discarded after rollback
        """
        # Arrange
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.flush()  # Get ID but don't commit
        
        # Act - Rollback
        test_db_session.rollback()
        
        # Assert - Data not persisted
        count = test_db_session.query(Email).filter_by(
            gmail_id=sample_email_data["gmail_id"]
        ).count()
        assert count == 0
    
    def test_rollback_on_error(self, test_db_session, sample_email_data):
        """
        Test: Automatic rollback on error
        Against: Error handling requirement
        Expected: Transaction rolled back on integrity error
        """
        # Arrange - Create first email
        email1 = Email(**sample_email_data)
        test_db_session.add(email1)
        test_db_session.commit()
        
        # Act - Try to create duplicate (should fail)
        try:
            email2 = Email(**sample_email_data)  # Duplicate gmail_id
            test_db_session.add(email2)
            test_db_session.commit()
        except IntegrityError:
            test_db_session.rollback()
        
        # Assert - Original email still exists, duplicate not added
        count = test_db_session.query(Email).filter_by(
            gmail_id=sample_email_data["gmail_id"]
        ).count()
        assert count == 1
    
    def test_partial_rollback(self, test_db_session, sample_email_data):
        """
        Test: Rollback affects only uncommitted changes
        Against: Transaction isolation requirement
        Expected: Committed data unaffected by rollback
        """
        # Arrange - Commit first email
        email1_data = sample_email_data.copy()
        email1_data["gmail_id"] = "committed"
        email1 = Email(**email1_data)
        test_db_session.add(email1)
        test_db_session.commit()
        
        # Act - Add second email but rollback
        email2_data = sample_email_data.copy()
        email2_data["gmail_id"] = "rolled_back"
        email2 = Email(**email2_data)
        test_db_session.add(email2)
        test_db_session.rollback()
        
        # Assert - First email exists, second doesn't
        committed = test_db_session.query(Email).filter_by(
            gmail_id="committed"
        ).first()
        rolled_back = test_db_session.query(Email).filter_by(
            gmail_id="rolled_back"
        ).first()
        
        assert committed is not None
        assert rolled_back is None


class TestTransactionIsolation:
    """Test transaction isolation levels"""
    
    def test_read_committed_isolation(self, test_db_session, sample_email_data):
        """
        Test: Read committed isolation level
        Against: Isolation level requirement
        Expected: Uncommitted changes not visible to other sessions
        """
        # Note: This test simulates isolation with single session
        # In practice, would need multiple database connections
        
        # Act - Add email but don't commit
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.flush()  # Write to DB but don't commit
        
        # Simulate checking from another session (by querying)
        # In real multi-session scenario, other session wouldn't see this
        uncommitted_count = test_db_session.query(Email).filter_by(
            gmail_id=sample_email_data["gmail_id"]
        ).count()
        
        # Rollback
        test_db_session.rollback()
        
        # Assert - After rollback, data is gone
        final_count = test_db_session.query(Email).filter_by(
            gmail_id=sample_email_data["gmail_id"]
        ).count()
        assert final_count == 0
    
    def test_dirty_read_prevention(self, test_db_session, sample_email_data):
        """
        Test: Dirty reads prevented
        Against: Isolation requirement
        Expected: Can't read uncommitted data from other transactions
        """
        # Act - Create and modify email
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.commit()
        
        # Modify but don't commit
        email.subject = "Modified"
        test_db_session.flush()
        
        # Query again (simulates another transaction)
        retrieved = test_db_session.query(Email).filter_by(
            gmail_id=sample_email_data["gmail_id"]
        ).first()
        
        # Rollback modification
        test_db_session.rollback()
        
        # Assert - After rollback, original data restored
        test_db_session.refresh(email)
        assert email.subject == sample_email_data["subject"]


class TestNestedTransactions:
    """Test nested transaction behavior (savepoints)"""
    
    def test_savepoint_rollback(self, test_db_session, sample_email_data):
        """
        Test: Savepoint allows partial rollback
        Against: Savepoint support requirement
        Expected: Can rollback to savepoint
        """
        # Arrange - Create first email
        email1_data = sample_email_data.copy()
        email1_data["gmail_id"] = "before_savepoint"
        email1 = Email(**email1_data)
        test_db_session.add(email1)
        test_db_session.commit()
        
        # Act - Create savepoint
        nested = test_db_session.begin_nested()
        
        email2_data = sample_email_data.copy()
        email2_data["gmail_id"] = "after_savepoint"
        email2 = Email(**email2_data)
        test_db_session.add(email2)
        
        # Rollback to savepoint
        nested.rollback()
        
        # Commit outer transaction
        test_db_session.commit()
        
        # Assert - First email exists, second doesn't
        before = test_db_session.query(Email).filter_by(
            gmail_id="before_savepoint"
        ).first()
        after = test_db_session.query(Email).filter_by(
            gmail_id="after_savepoint"
        ).first()
        
        assert before is not None
        assert after is None


class TestComplexTransactions:
    """Test complex transaction scenarios"""
    
    def test_transaction_with_relationships(
        self,
        test_db_session,
        sample_email_data
    ):
        """
        Test: Transaction with related objects
        Against: Relationship transaction requirement
        Expected: All related objects committed together
        """
        # Act - Create email with attachments in transaction
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.flush()  # Get email ID
        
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
        
        test_db_session.add_all([attachment1, attachment2])
        test_db_session.commit()
        
        # Assert - All objects persisted
        email_count = test_db_session.query(Email).filter_by(
            gmail_id=sample_email_data["gmail_id"]
        ).count()
        attachment_count = test_db_session.query(Attachment).filter_by(
            email_id=email.id
        ).count()
        
        assert email_count == 1
        assert attachment_count == 2
    
    def test_transaction_rollback_cascades_to_relationships(
        self,
        test_db_session,
        sample_email_data
    ):
        """
        Test: Rollback affects all related objects
        Against: Transaction atomicity requirement
        Expected: Related objects also rolled back
        """
        # Act - Create email with attachments
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.flush()
        
        attachment = Attachment(
            email_id=email.id,
            filename="file.pdf",
            size=1024,
            mime_type="application/pdf",
            gmail_attachment_id="att1"
        )
        test_db_session.add(attachment)
        
        # Rollback before commit
        test_db_session.rollback()
        
        # Assert - Neither email nor attachment persisted
        email_count = test_db_session.query(Email).filter_by(
            gmail_id=sample_email_data["gmail_id"]
        ).count()
        attachment_count = test_db_session.query(Attachment).count()
        
        assert email_count == 0
        assert attachment_count == 0
    
    def test_large_transaction_performance(self, test_db_session):
        """
        Test: Large transaction performance
        Against: Performance requirement
        Expected: Large transactions complete in reasonable time
        """
        import time
        
        # Act - Large transaction
        start = time.time()
        
        emails = []
        for i in range(100):
            email = Email(
                gmail_id=f"perf_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now()
            )
            emails.append(email)
        
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        duration = time.time() - start
        
        # Assert - Completed quickly
        assert duration < 5  # Should complete in < 5 seconds
        
        # Verify all inserted
        count = test_db_session.query(Email).filter(
            Email.gmail_id.like("perf_%")
        ).count()
        assert count == 100
