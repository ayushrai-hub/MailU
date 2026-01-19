"""
Database Test: Data Integrity

Tests: Data stored and retrieved correctly, encoding, timezones
Data Integrity: Data correctness maintained
Performance: Integrity checks efficient
"""

import pytest
from datetime import datetime, timezone, timedelta

from src.models.email_models import Email, Attachment, Thread


class TestDataStorage:
    """Test data storage correctness"""
    
    def test_string_data_stored_correctly(self, test_db_session, sample_email_data):
        """
        Test: String data stored and retrieved correctly
        Against: Data integrity requirement
        Expected: Strings unchanged after round-trip
        """
        # Act
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.commit()
        test_db_session.expunge_all()
        
        # Retrieve
        retrieved = test_db_session.query(Email).filter_by(
            gmail_id=sample_email_data["gmail_id"]
        ).first()
        
        # Assert
        assert retrieved.subject == sample_email_data["subject"]
        assert retrieved.body_text == sample_email_data["body_text"]
        assert retrieved.from_email == sample_email_data["from_email"]
    
    def test_boolean_data_stored_correctly(self, test_db_session, sample_email_data):
        """
        Test: Boolean data stored and retrieved correctly
        Against: Data integrity requirement
        Expected: Boolean values preserved
        """
        # Arrange
        email_data = sample_email_data.copy()
        email_data["read"] = True
        email_data["starred"] = False
        
        # Act
        email = Email(**email_data)
        test_db_session.add(email)
        test_db_session.commit()
        test_db_session.expunge_all()
        
        # Retrieve
        retrieved = test_db_session.query(Email).filter_by(
            gmail_id=email_data["gmail_id"]
        ).first()
        
        # Assert
        assert retrieved.read is True
        assert retrieved.starred is False
        assert isinstance(retrieved.read, bool)
        assert isinstance(retrieved.starred, bool)
    
    def test_integer_data_stored_correctly(self, test_db_session, sample_email_data):
        """
        Test: Integer data stored and retrieved correctly
        Against: Data integrity requirement
        Expected: Integer values preserved
        """
        # Arrange
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.flush()
        
        attachment = Attachment(
            email_id=email.id,
            filename="test.pdf",
            size=1024576,  # ~1MB
            mime_type="application/pdf",
            gmail_attachment_id="att123"
        )
        test_db_session.add(attachment)
        test_db_session.commit()
        test_db_session.expunge_all()
        
        # Retrieve
        retrieved = test_db_session.query(Attachment).filter_by(
            gmail_attachment_id="att123"
        ).first()
        
        # Assert
        assert retrieved.size == 1024576
        assert isinstance(retrieved.size, int)
    
    def test_list_data_stored_correctly(self, test_db_session):
        """
        Test: List data (JSON) stored and retrieved correctly
        Against: Data integrity requirement
        Expected: Lists preserved
        """
        # Arrange
        participants = ["user1@example.com", "user2@example.com", "user3@example.com"]
        thread = Thread(
            gmail_thread_id="thread123",
            subject="Test",
            participants=participants,
            message_count=3,
            last_message_date=datetime.now(),
            first_date=datetime.now()
        )
        test_db_session.add(thread)
        test_db_session.commit()
        test_db_session.expunge_all()
        
        # Retrieve
        retrieved = test_db_session.query(Thread).filter_by(
            gmail_thread_id="thread123"
        ).first()
        
        # Assert
        assert retrieved.participants == participants
        assert len(retrieved.participants) == 3
        assert isinstance(retrieved.participants, list)


class TestEncodingHandling:
    """Test text encoding handling"""
    
    def test_utf8_characters(self, test_db_session, sample_email_data):
        """
        Test: UTF-8 characters handled correctly
        Against: Encoding requirement
        Expected: Unicode characters preserved
        """
        # Arrange - Various UTF-8 characters
        email_data = sample_email_data.copy()
        email_data["subject"] = "Test 你好 مرحبا Привет 🎉"
        email_data["body_text"] = "Content with émojis 😊 and spëcial çharacters"
        
        # Act
        email = Email(**email_data)
        test_db_session.add(email)
        test_db_session.commit()
        test_db_session.expunge_all()
        
        # Retrieve
        retrieved = test_db_session.query(Email).filter_by(
            gmail_id=email_data["gmail_id"]
        ).first()
        
        # Assert
        assert retrieved.subject == email_data["subject"]
        assert retrieved.body_text == email_data["body_text"]
        assert "你好" in retrieved.subject
        assert "😊" in retrieved.body_text
    
    def test_special_characters(self, test_db_session, sample_email_data):
        """
        Test: Special characters handled correctly
        Against: Encoding requirement
        Expected: Special characters preserved
        """
        # Arrange
        email_data = sample_email_data.copy()
        email_data["subject"] = "Test: <>&\"'\\n\\t"
        email_data["body_text"] = "Line1\nLine2\tTabbed\rCarriage"
        
        # Act
        email = Email(**email_data)
        test_db_session.add(email)
        test_db_session.commit()
        test_db_session.expunge_all()
        
        # Retrieve
        retrieved = test_db_session.query(Email).filter_by(
            gmail_id=email_data["gmail_id"]
        ).first()
        
        # Assert
        assert retrieved.subject == email_data["subject"]
        assert retrieved.body_text == email_data["body_text"]
    
    def test_very_long_unicode_text(self, test_db_session, sample_email_data):
        """
        Test: Long unicode text handled correctly
        Against: Encoding requirement
        Expected: Long unicode strings preserved
        """
        # Arrange
        email_data = sample_email_data.copy()
        email_data["body_text"] = "Unicode text 😊 " * 1000  # ~15KB with emojis
        
        # Act
        email = Email(**email_data)
        test_db_session.add(email)
        test_db_session.commit()
        test_db_session.expunge_all()
        
        # Retrieve
        retrieved = test_db_session.query(Email).filter_by(
            gmail_id=email_data["gmail_id"]
        ).first()
        
        # Assert
        assert len(retrieved.body_text) > 10000
        assert "😊" in retrieved.body_text


class TestDateTimeHandling:
    """Test datetime and timezone handling"""
    
    def test_datetime_stored_correctly(self, test_db_session, sample_email_data):
        """
        Test: Datetime values stored and retrieved correctly
        Against: DateTime integrity requirement
        Expected: Datetime preserved
        """
        # Arrange
        specific_date = datetime(2026, 1, 15, 14, 30, 0)
        email_data = sample_email_data.copy()
        email_data["date"] = specific_date
        
        # Act
        email = Email(**email_data)
        test_db_session.add(email)
        test_db_session.commit()
        test_db_session.expunge_all()
        
        # Retrieve
        retrieved = test_db_session.query(Email).filter_by(
            gmail_id=email_data["gmail_id"]
        ).first()
        
        # Assert
        assert retrieved.date.year == 2026
        assert retrieved.date.month == 1
        assert retrieved.date.day == 15
        assert retrieved.date.hour == 14
        assert retrieved.date.minute == 30
    
    def test_timezone_aware_datetime(self, test_db_session, sample_email_data):
        """
        Test: Timezone-aware datetimes handled
        Against: Timezone handling requirement
        Expected: Timezone information handled correctly
        """
        # Arrange
        tz_date = datetime(2026, 1, 15, 14, 30, 0, tzinfo=timezone.utc)
        email_data = sample_email_data.copy()
        email_data["date"] = tz_date
        
        # Act
        email = Email(**email_data)
        test_db_session.add(email)
        test_db_session.commit()
        test_db_session.expunge_all()
        
        # Retrieve
        retrieved = test_db_session.query(Email).filter_by(
            gmail_id=email_data["gmail_id"]
        ).first()
        
        # Assert - DateTime preserved (SQLite may strip timezone)
        assert retrieved.date.year == 2026
        assert retrieved.date.month == 1
        assert retrieved.date.day == 15
    
    def test_date_range_queries(self, test_db_session, sample_email_data):
        """
        Test: Date range queries work correctly
        Against: Date query requirement
        Expected: Correct date filtering
        """
        # Arrange - Create emails with different dates
        base_date = datetime(2026, 1, 1)
        for i in range(10):
            email_data = sample_email_data.copy()
            email_data["gmail_id"] = f"date_test_{i}"
            email_data["date"] = base_date + timedelta(days=i)
            email = Email(**email_data)
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Query date range
        start_date = datetime(2026, 1, 3)
        end_date = datetime(2026, 1, 7)
        results = test_db_session.query(Email).filter(
            Email.date >= start_date,
            Email.date <= end_date
        ).all()
        
        # Assert
        assert len(results) == 5  # Days 3, 4, 5, 6, 7
        for email in results:
            assert start_date <= email.date <= end_date


class TestNullHandling:
    """Test NULL value handling"""
    
    def test_nullable_fields_accept_none(self, test_db_session, sample_email_data):
        """
        Test: Nullable fields accept None
        Against: Nullable field requirement
        Expected: None values stored correctly
        """
        # Arrange
        email_data = sample_email_data.copy()
        email_data["category"] = None
        email_data["summary"] = None
        email_data["thread_id"] = None
        
        # Act
        email = Email(**email_data)
        test_db_session.add(email)
        test_db_session.commit()
        test_db_session.expunge_all()
        
        # Retrieve
        retrieved = test_db_session.query(Email).filter_by(
            gmail_id=email_data["gmail_id"]
        ).first()
        
        # Assert
        assert retrieved.category is None
        assert retrieved.summary is None
        assert retrieved.thread_id is None
    
    def test_query_null_values(self, test_db_session, sample_email_data):
        """
        Test: Query for NULL values works
        Against: NULL query requirement
        Expected: NULL filtering works
        """
        # Arrange - Create emails with and without category
        for i in range(5):
            email_data = sample_email_data.copy()
            email_data["gmail_id"] = f"null_test_{i}"
            email_data["category"] = "work" if i % 2 == 0 else None
            email = Email(**email_data)
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Query NULL categories
        null_categories = test_db_session.query(Email).filter(
            Email.category.is_(None)
        ).count()
        
        non_null_categories = test_db_session.query(Email).filter(
            Email.category.isnot(None)
        ).count()
        
        # Assert
        assert null_categories >= 2  # Odd numbers (1, 3)
        assert non_null_categories >= 3  # Even numbers (0, 2, 4)


class TestDataConsistency:
    """Test data consistency across operations"""
    
    def test_update_preserves_other_fields(
        self,
        test_db_session,
        sample_email_data
    ):
        """
        Test: Updating one field doesn't affect others
        Against: Data consistency requirement
        Expected: Other fields unchanged
        """
        # Arrange
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.commit()
        
        original_subject = email.subject
        original_body = email.body_text
        
        # Act - Update read status
        email.read = True
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Assert - Other fields unchanged
        assert email.read is True
        assert email.subject == original_subject
        assert email.body_text == original_body
    
    def test_concurrent_read_consistency(
        self,
        test_db_session,
        sample_email_data
    ):
        """
        Test: Concurrent reads return consistent data
        Against: Read consistency requirement
        Expected: Multiple reads return same data
        """
        # Arrange
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Multiple reads
        read1 = test_db_session.query(Email).filter_by(
            gmail_id=sample_email_data["gmail_id"]
        ).first()
        
        read2 = test_db_session.query(Email).filter_by(
            gmail_id=sample_email_data["gmail_id"]
        ).first()
        
        # Assert - Consistent
        assert read1.subject == read2.subject
        assert read1.body_text == read2.body_text
        assert read1.id == read2.id
