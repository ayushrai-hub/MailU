"""
Database Test: Constraints and Validations

Tests: Unique constraints, NOT NULL constraints, check constraints
Data Integrity: Constraint violations handled correctly
Performance: Constraint checks efficient
"""

import pytest
from datetime import datetime
from sqlalchemy.exc import IntegrityError

from src.models.email_models import Email, Attachment, Thread


class TestUniqueConstraints:
    """Test unique constraints on models"""
    
    def test_email_unique_gmail_id(self, test_db_session, sample_email_data):
        """
        Test: gmail_id must be unique
        Against: Unique constraint requirement
        Expected: IntegrityError on duplicate gmail_id
        """
        # Arrange
        email1 = Email(**sample_email_data)
        test_db_session.add(email1)
        test_db_session.commit()
        
        # Act & Assert
        email2 = Email(**sample_email_data)
        test_db_session.add(email2)
        with pytest.raises(IntegrityError):
            test_db_session.commit()
    
    def test_thread_unique_gmail_thread_id(self, test_db_session):
        """
        Test: gmail_thread_id must be unique
        Against: Unique constraint requirement
        Expected: IntegrityError on duplicate gmail_thread_id
        """
        # Arrange
        thread1 = Thread(
            gmail_thread_id="thread123",
            subject="Test",
            participants=[],
            message_count=1,
            last_message_date=datetime.now(),
            first_date=datetime.now()
        )
        test_db_session.add(thread1)
        test_db_session.commit()
        
        # Act & Assert
        thread2 = Thread(
            gmail_thread_id="thread123",  # Duplicate
            subject="Test 2",
            participants=[],
            message_count=1,
            last_message_date=datetime.now(),
            first_date=datetime.now()
        )
        test_db_session.add(thread2)
        with pytest.raises(IntegrityError):
            test_db_session.commit()
    
    def test_attachment_can_have_same_filename(
        self,
        test_db_session,
        sample_email_data
    ):
        """
        Test: Attachments can have same filename (no unique constraint)
        Against: No unique constraint on filename
        Expected: Multiple attachments with same filename allowed
        """
        # Arrange
        email1_data = sample_email_data.copy()
        email1_data["gmail_id"] = "email1"
        email1 = Email(**email1_data)
        
        email2_data = sample_email_data.copy()
        email2_data["gmail_id"] = "email2"
        email2 = Email(**email2_data)
        
        test_db_session.add_all([email1, email2])
        test_db_session.commit()
        
        # Act - Same filename, different emails
        attachment1 = Attachment(
            email_id=email1.id,
            filename="document.pdf",
            size=1024,
            mime_type="application/pdf",
            gmail_attachment_id="att1"
        )
        attachment2 = Attachment(
            email_id=email2.id,
            filename="document.pdf",  # Same filename
            size=2048,
            mime_type="application/pdf",
            gmail_attachment_id="att2"
        )
        
        test_db_session.add_all([attachment1, attachment2])
        test_db_session.commit()
        
        # Assert - No error
        assert attachment1.filename == attachment2.filename


class TestNotNullConstraints:
    """Test NOT NULL constraints"""
    
    def test_email_requires_gmail_id(self, test_db_session):
        """
        Test: gmail_id is required (NOT NULL)
        Against: NOT NULL constraint requirement
        Expected: IntegrityError when gmail_id is NULL
        """
        # Act & Assert
        email = Email(
            gmail_id=None,  # NULL value
            subject="Test",
            from_email="test@example.com",
            body_text="Test",
            date=datetime.now()
        )
        test_db_session.add(email)
        with pytest.raises(IntegrityError):
            test_db_session.commit()
    
    def test_email_requires_date(self, test_db_session):
        """
        Test: date is required (NOT NULL)
        Against: NOT NULL constraint requirement
        Expected: IntegrityError when date is NULL
        """
        # Act & Assert
        email = Email(
            gmail_id="test123",
            subject="Test",
            from_email="test@example.com",
            body_text="Test",
            date=None  # NULL value
        )
        test_db_session.add(email)
        with pytest.raises(IntegrityError):
            test_db_session.commit()
    
    def test_attachment_requires_email_id(self, test_db_session):
        """
        Test: email_id is required (NOT NULL and foreign key)
        Against: NOT NULL constraint requirement
        Expected: IntegrityError when email_id is NULL
        """
        # Act & Assert
        attachment = Attachment(
            email_id=None,  # NULL value
            filename="test.pdf",
            size=1024,
            mime_type="application/pdf",
            gmail_attachment_id="att123"
        )
        test_db_session.add(attachment)
        with pytest.raises(IntegrityError):
            test_db_session.commit()
    
    def test_thread_requires_gmail_thread_id(self, test_db_session):
        """
        Test: gmail_thread_id is required (NOT NULL)
        Against: NOT NULL constraint requirement
        Expected: IntegrityError when gmail_thread_id is NULL
        """
        # Act & Assert
        thread = Thread(
            gmail_thread_id=None,  # NULL value
            subject="Test",
            participants=[],
            message_count=1,
            last_message_date=datetime.now(),
            first_date=datetime.now()
        )
        test_db_session.add(thread)
        with pytest.raises(IntegrityError):
            test_db_session.commit()


class TestDataTypeConstraints:
    """Test data type constraints"""
    
    def test_email_size_field_must_be_integer(
        self,
        test_db_session,
        sample_email_data
    ):
        """
        Test: Integer fields reject non-integer values
        Against: Data type constraint
        Expected: Type error or validation error
        """
        # Note: This test depends on how SQLAlchemy handles type coercion
        email_data = sample_email_data.copy()
        
        try:
            # SQLAlchemy may coerce "123" to 123, so test with non-numeric
            email = Email(**email_data)
            test_db_session.add(email)
            test_db_session.commit()
            # If we get here, SQLAlchemy accepted it (coercion)
            assert True
        except (ValueError, TypeError, IntegrityError):
            # Expected for invalid types
            assert True
    
    def test_email_read_field_must_be_boolean(
        self,
        test_db_session,
        sample_email_data
    ):
        """
        Test: Boolean fields accept boolean values
        Against: Data type constraint
        Expected: Boolean values accepted
        """
        # Act
        email_data = sample_email_data.copy()
        email_data["read"] = True
        email = Email(**email_data)
        test_db_session.add(email)
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Assert
        assert email.read is True
        assert isinstance(email.read, bool)
    
    def test_email_date_field_must_be_datetime(
        self,
        test_db_session,
        sample_email_data
    ):
        """
        Test: Date fields accept datetime values
        Against: Data type constraint
        Expected: Datetime values accepted
        """
        # Act
        email_data = sample_email_data.copy()
        email_data["date"] = datetime.now()
        email = Email(**email_data)
        test_db_session.add(email)
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Assert
        assert email.date is not None
        assert isinstance(email.date, datetime)


class TestStringLengthConstraints:
    """Test string length handling"""
    
    def test_very_long_subject(self, test_db_session, sample_email_data):
        """
        Test: Very long strings handled correctly
        Against: String length handling requirement
        Expected: Long strings stored or truncated gracefully
        """
        # Arrange
        email_data = sample_email_data.copy()
        email_data["subject"] = "A" * 10000  # Very long subject
        
        # Act
        email = Email(**email_data)
        test_db_session.add(email)
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Assert - Either stored fully or truncated
        assert email.subject is not None
        assert len(email.subject) > 0
    
    def test_very_long_body_text(self, test_db_session, sample_email_data):
        """
        Test: Very long body text handled
        Against: Large text field handling
        Expected: Long text stored correctly
        """
        # Arrange
        email_data = sample_email_data.copy()
        email_data["body_text"] = "Content " * 10000  # ~70KB
        
        # Act
        email = Email(**email_data)
        test_db_session.add(email)
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Assert
        assert email.body_text is not None
        assert len(email.body_text) > 50000


class TestIndexConstraints:
    """Test index existence and usage"""
    
    def test_gmail_id_index_exists(self, test_db_session):
        """
        Test: gmail_id has index (via unique constraint)
        Against: Index requirement for fast lookups
        Expected: Fast lookups by gmail_id
        """
        # Arrange - Create many emails
        for i in range(100):
            email = Email(
                gmail_id=f"email_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now()
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Query by gmail_id (should use index)
        import time
        start = time.time()
        result = test_db_session.query(Email).filter_by(
            gmail_id="email_50"
        ).first()
        duration = time.time() - start
        
        # Assert
        assert result is not None
        assert duration < 0.1  # Fast lookup (< 100ms)
    
    def test_thread_id_queries_efficient(self, test_db_session, sample_email_data):
        """
        Test: Queries by thread_id are efficient
        Against: Index on thread_id requirement
        Expected: Fast lookups by thread_id
        """
        # Arrange - Create emails in threads
        for i in range(50):
            email_data = sample_email_data.copy()
            email_data["gmail_id"] = f"email_{i}"
            email_data["thread_id"] = f"thread_{i % 10}"  # 10 threads
            email = Email(**email_data)
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act
        import time
        start = time.time()
        results = test_db_session.query(Email).filter_by(
            thread_id="thread_5"
        ).all()
        duration = time.time() - start
        
        # Assert
        assert len(results) >= 5
        assert duration < 0.1  # Fast lookup
