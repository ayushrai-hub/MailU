"""
Database Tests: Models

Tests against: Day 2 - Database Schema Requirements
Coverage Target: >90%
"""

import pytest
from datetime import datetime
from src.models.email_models import Email, Attachment, Thread, Category


class TestEmailModel:
    """Test suite for Email model"""
    
    def test_create_email_success(self, test_db_session, sample_email_data):
        """
        Test: Create email in database
        Against: Database schema requirement
        Expected: Email created with all fields
        """
        # Arrange
        session = test_db_session
        
        # Act
        email = Email(**sample_email_data)
        session.add(email)
        session.commit()
        session.refresh(email)
        
        # Assert
        assert email.id is not None
        assert email.gmail_id == sample_email_data["gmail_id"]
        assert email.subject == sample_email_data["subject"]
        assert email.from_email == sample_email_data["from_email"]
        assert email.body_text == sample_email_data["body_text"]
        assert email.read == sample_email_data["read"]
        assert email.starred == sample_email_data["starred"]
    
    def test_email_unique_gmail_id(self, test_db_session, sample_email_data):
        """
        Test: Email unique gmail_id constraint
        Against: Database constraint requirement
        Expected: Raises IntegrityError on duplicate gmail_id
        """
        # Arrange
        session = test_db_session
        email1 = Email(**sample_email_data)
        session.add(email1)
        session.commit()
        
        # Act & Assert
        from sqlalchemy.exc import IntegrityError
        email2 = Email(**sample_email_data)
        session.add(email2)
        with pytest.raises(IntegrityError):
            session.commit()
    
    def test_email_to_dict(self, test_db_session, sample_email_data):
        """
        Test: Email to_dict method
        Against: Requirement - Serialization method
        Expected: Returns complete dict representation
        """
        # Arrange
        session = test_db_session
        email = Email(**sample_email_data)
        session.add(email)
        session.commit()
        session.refresh(email)
        
        # Act
        result = email.to_dict()
        
        # Assert
        assert "id" in result
        assert "gmail_id" in result
        assert "subject" in result
        assert "from_email" in result
        assert "read" in result
        assert "starred" in result
        assert result["gmail_id"] == sample_email_data["gmail_id"]
    
    def test_email_repr(self, test_db_session, sample_email_data):
        """
        Test: Email __repr__ method
        Against: Requirement - Debug representation
        Expected: Returns informative string representation
        """
        # Arrange
        session = test_db_session
        email = Email(**sample_email_data)
        session.add(email)
        session.commit()
        
        # Act
        result = repr(email)
        
        # Assert
        assert "Email" in result
        assert str(email.id) in result
        assert email.subject[:50] in result or "..." in result


class TestAttachmentModel:
    """Test suite for Attachment model"""
    
    def test_create_attachment_success(self, test_db_session, sample_email_data):
        """
        Test: Create attachment in database
        Against: Database schema requirement
        Expected: Attachment created with foreign key to email
        """
        # Arrange
        session = test_db_session
        email = Email(**sample_email_data)
        session.add(email)
        session.commit()
        session.refresh(email)
        
        attachment_data = {
            "email_id": email.id,
            "filename": "test.pdf",
            "size": 1024,
            "mime_type": "application/pdf",
            "gmail_attachment_id": "att123",
            "content_id": None
        }
        
        # Act
        attachment = Attachment(**attachment_data)
        session.add(attachment)
        session.commit()
        session.refresh(attachment)
        
        # Assert
        assert attachment.id is not None
        assert attachment.email_id == email.id
        assert attachment.filename == "test.pdf"
        assert attachment.size == 1024
        assert attachment.gmail_attachment_id == "att123"
    
    def test_attachment_cascade_delete(self, test_db_session, sample_email_data):
        """
        Test: Attachment cascade delete
        Against: Requirement - Cascade delete on email deletion
        Expected: Attachments deleted when email deleted
        """
        # Arrange
        session = test_db_session
        email = Email(**sample_email_data)
        session.add(email)
        session.commit()
        session.refresh(email)
        
        attachment = Attachment(
            email_id=email.id,
            filename="test.pdf",
            size=1024,
            mime_type="application/pdf",
            gmail_attachment_id="att123"
        )
        session.add(attachment)
        session.commit()
        attachment_id = attachment.id
        
        # Act
        session.delete(email)
        session.commit()
        
        # Assert
        deleted_attachment = session.query(Attachment).filter_by(id=attachment_id).first()
        assert deleted_attachment is None
    
    def test_attachment_to_dict(self, test_db_session, sample_email_data):
        """
        Test: Attachment to_dict method
        Against: Requirement - Serialization method
        Expected: Returns complete dict representation
        """
        # Arrange
        session = test_db_session
        email = Email(**sample_email_data)
        session.add(email)
        session.commit()
        session.refresh(email)
        
        attachment = Attachment(
            email_id=email.id,
            filename="test.pdf",
            size=1024,
            mime_type="application/pdf",
            gmail_attachment_id="att123"
        )
        session.add(attachment)
        session.commit()
        session.refresh(attachment)
        
        # Act
        result = attachment.to_dict()
        
        # Assert
        assert "id" in result
        assert "email_id" in result
        assert "filename" in result
        assert "gmail_attachment_id" in result
        assert result["filename"] == "test.pdf"


class TestThreadModel:
    """Test suite for Thread model"""
    
    def test_create_thread_success(self, test_db_session):
        """
        Test: Create thread in database
        Against: Database schema requirement
        Expected: Thread created with all fields
        """
        # Arrange
        session = test_db_session
        thread_data = {
            "gmail_thread_id": "thread123",
            "subject": "Test Thread",
            "participants": ["user1@gmail.com", "user2@gmail.com"],
            "message_count": 5,
            "last_message_date": datetime.now(),
            "first_date": datetime.now()
        }
        
        # Act
        thread = Thread(**thread_data)
        session.add(thread)
        session.commit()
        session.refresh(thread)
        
        # Assert
        assert thread.id is not None
        assert thread.gmail_thread_id == "thread123"
        assert thread.subject == "Test Thread"
        assert thread.message_count == 5
        assert len(thread.participants) == 2
    
    def test_thread_unique_gmail_thread_id(self, test_db_session):
        """
        Test: Thread unique gmail_thread_id constraint
        Against: Database constraint requirement
        Expected: Raises IntegrityError on duplicate gmail_thread_id
        """
        # Arrange
        session = test_db_session
        thread1 = Thread(
            gmail_thread_id="thread123",
            subject="Test",
            participants=[],
            message_count=1,
            last_message_date=datetime.now(),
            first_date=datetime.now()
        )
        session.add(thread1)
        session.commit()
        
        # Act & Assert
        from sqlalchemy.exc import IntegrityError
        thread2 = Thread(
            gmail_thread_id="thread123",
            subject="Test",
            participants=[],
            message_count=1,
            last_message_date=datetime.now(),
            first_date=datetime.now()
        )
        session.add(thread2)
        with pytest.raises(IntegrityError):
            session.commit()
    
    def test_thread_to_dict(self, test_db_session):
        """
        Test: Thread to_dict method
        Against: Requirement - Serialization method
        Expected: Returns complete dict representation
        """
        # Arrange
        session = test_db_session
        thread = Thread(
            gmail_thread_id="thread123",
            subject="Test Thread",
            participants=["user1@example.com"],
            message_count=1,
            last_message_date=datetime.now(),
            first_date=datetime.now()
        )
        session.add(thread)
        session.commit()
        session.refresh(thread)
        
        # Act
        result = thread.to_dict()
        
        # Assert
        assert "id" in result
        assert "gmail_thread_id" in result
        assert "subject" in result
        assert "participants" in result
        assert "message_count" in result
        assert result["gmail_thread_id"] == "thread123"


class TestEmailAttachmentRelationship:
    """Test suite for Email-Attachment relationship"""
    
    def test_email_attachment_one_to_many(self, test_db_session, sample_email_data):
        """
        Test: Email-Attachment relationship
        Against: Requirement - One-to-many relationship
        Expected: One email can have multiple attachments
        """
        # Arrange
        session = test_db_session
        email = Email(**sample_email_data)
        session.add(email)
        session.commit()
        session.refresh(email)
        
        # Act
        attachment1 = Attachment(
            email_id=email.id,
            filename="file1.pdf",
            size=1024,
            mime_type="application/pdf",
            gmail_attachment_id="att1"
        )
        attachment2 = Attachment(
            email_id=email.id,
            filename="file2.jpg",
            size=2048,
            mime_type="image/jpeg",
            gmail_attachment_id="att2"
        )
        session.add(attachment1)
        session.add(attachment2)
        session.commit()
        
        # Assert
        assert len(email.attachments) == 2
        assert email.attachments[0].filename == "file1.pdf"
        assert email.attachments[1].filename == "file2.jpg"


class TestEmailThreadRelationship:
    """Test suite for Email-Thread relationship"""
    
    def test_email_thread_many_to_one(self, test_db_session, sample_email_data):
        """
        Test: Email-Thread relationship
        Against: Requirement - Many-to-one relationship
        Expected: Multiple emails can belong to same thread
        """
        # Arrange
        session = test_db_session
        thread = Thread(
            gmail_thread_id="thread123",
            subject="Test Thread",
            participants=["user1@example.com"],
            message_count=2,
            last_message_date=datetime.now(),
            first_date=datetime.now()
        )
        session.add(thread)
        session.commit()
        
        # Act
        email1_data = sample_email_data.copy()
        email1_data["gmail_id"] = "email1"
        email1_data["thread_id"] = "thread123"
        email1_data["from_email"] = "user1@gmail.com"
        email1 = Email(**email1_data)
        
        email2_data = sample_email_data.copy()
        email2_data["gmail_id"] = "email2"
        email2_data["thread_id"] = "thread123"
        email2_data["from_email"] = "user2@gmail.com"
        email2 = Email(**email2_data)
        
        session.add(email1)
        session.add(email2)
        session.commit()
        
        # Assert
        emails_in_thread = session.query(Email).filter_by(thread_id="thread123").all()
        assert len(emails_in_thread) == 2


class TestEmailModelEdgeCases:
    """Test suite for Email model edge cases"""
    
    def test_email_very_long_subject(self, test_db_session, sample_email_data):
        """
        Test: Email with very long subject (>10KB)
        Against: Edge case - Large text fields
        Expected: Successfully stores long subject
        """
        # Arrange
        session = test_db_session
        sample_email_data["subject"] = "A" * 15000  # 15KB subject
        sample_email_data["gmail_id"] = "long_subject_test"
        
        # Act
        email = Email(**sample_email_data)
        session.add(email)
        session.commit()
        session.refresh(email)
        
        # Assert
        assert len(email.subject) == 15000
        assert email.id is not None
    
    def test_email_very_long_body(self, test_db_session, sample_email_data):
        """
        Test: Email with very long body (>100KB)
        Against: Edge case - Large body content
        Expected: Successfully stores large body
        """
        # Arrange
        session = test_db_session
        sample_email_data["body_text"] = "B" * 100000  # 100KB body
        sample_email_data["gmail_id"] = "long_body_test"
        
        # Act
        email = Email(**sample_email_data)
        session.add(email)
        session.commit()
        session.refresh(email)
        
        # Assert
        assert len(email.body_text) == 100000
    
    def test_email_null_optional_fields(self, test_db_session):
        """
        Test: Email with null optional fields
        Against: Edge case - Minimal required fields
        Expected: Creates email with only required fields
        """
        # Arrange
        session = test_db_session
        minimal_data = {
            "gmail_id": "minimal_email",
            "thread_id": "thread_minimal",
            "from_email": "test@example.com",
            "date": datetime.now(),
            "gmail_link": "https://mail.google.com/test"
        }
        
        # Act
        email = Email(**minimal_data)
        session.add(email)
        session.commit()
        session.refresh(email)
        
        # Assert
        assert email.id is not None
        assert email.subject is None
        assert email.body_text is None
        assert email.category is None
    
    def test_email_unicode_content(self, test_db_session, sample_email_data):
        """
        Test: Email with Unicode characters
        Against: Edge case - Unicode support
        Expected: Properly stores Unicode characters
        """
        # Arrange
        session = test_db_session
        sample_email_data["subject"] = "Test 日本語 email with émojis 🎉"
        sample_email_data["body_text"] = "Unicode content: 中文, العربية, עברית"
        sample_email_data["gmail_id"] = "unicode_test"
        
        # Act
        email = Email(**sample_email_data)
        session.add(email)
        session.commit()
        session.refresh(email)
        
        # Assert
        assert "日本語" in email.subject
        assert "🎉" in email.subject
        assert "中文" in email.body_text
    
    def test_email_empty_json_fields(self, test_db_session, sample_email_data):
        """
        Test: Email with empty JSON fields
        Against: Edge case - Empty JSON arrays
        Expected: Handles empty lists properly
        """
        # Arrange
        session = test_db_session
        sample_email_data["to_emails"] = []
        sample_email_data["cc_emails"] = []
        sample_email_data["labels"] = []
        sample_email_data["gmail_id"] = "empty_json_test"
        
        # Act
        email = Email(**sample_email_data)
        session.add(email)
        session.commit()
        session.refresh(email)
        
        # Assert
        assert email.to_emails == []
        assert email.cc_emails == []
        assert email.labels == []
    
    def test_email_complex_json_data(self, test_db_session, sample_email_data):
        """
        Test: Email with complex JSON data
        Against: Edge case - Nested JSON structures
        Expected: Properly stores complex JSON
        """
        # Arrange
        session = test_db_session
        sample_email_data["to_emails"] = [
            {"name": "User One", "email": "user1@example.com"},
            {"name": "User Two", "email": "user2@example.com"}
        ]
        sample_email_data["gmail_id"] = "complex_json_test"
        
        # Act
        email = Email(**sample_email_data)
        session.add(email)
        session.commit()
        session.refresh(email)
        
        # Assert
        assert len(email.to_emails) == 2
        assert email.to_emails[0]["name"] == "User One"
    
    def test_email_to_dict_with_null_date(self, test_db_session, sample_email_data):
        """
        Test: to_dict with null date field
        Against: Edge case - Null datetime handling
        Expected: Returns None for null dates
        """
        # Arrange
        session = test_db_session
        sample_email_data["date"] = None
        sample_email_data["gmail_id"] = "null_date_test"
        email = Email(**sample_email_data)
        session.add(email)
        session.commit()
        session.refresh(email)
        
        # Act
        result = email.to_dict()
        
        # Assert
        assert result["date"] is None
    
    def test_email_category_confidence_range(self, test_db_session, sample_email_data):
        """
        Test: Email with category confidence values
        Against: Edge case - Confidence score range
        Expected: Stores confidence values 0-100
        """
        # Arrange
        session = test_db_session
        for confidence in [0, 50, 100]:
            email_data = sample_email_data.copy()
            email_data["gmail_id"] = f"confidence_{confidence}"
            email_data["category_confidence"] = confidence
            email = Email(**email_data)
            session.add(email)
        session.commit()
        
        # Act
        emails = session.query(Email).filter(Email.gmail_id.like("confidence_%")).all()
        
        # Assert
        assert len(emails) == 3
        confidences = sorted([e.category_confidence for e in emails])
        assert confidences == [0, 50, 100]


class TestCategoryModel:
    """Test suite for Category model"""
    
    def test_create_category_success(self, test_db_session):
        """
        Test: Create category in database
        Against: Database schema requirement
        Expected: Category created with all fields
        """
        # Arrange
        session = test_db_session
        category_data = {
            "name": "academic",
            "keywords": ["university", "course", "assignment"],
            "sender_domains": ["*.edu", "*.ac.uk"],
            "patterns": ["assignment.*due"],
            "color": "#4CAF50",
            "icon": "📚",
            "email_count": 0
        }
        
        # Act
        category = Category(**category_data)
        session.add(category)
        session.commit()
        session.refresh(category)
        
        # Assert
        assert category.id is not None
        assert category.name == "academic"
        assert len(category.keywords) == 3
        assert category.color == "#4CAF50"
    
    def test_category_unique_name_constraint(self, test_db_session):
        """
        Test: Category unique name constraint
        Against: Database constraint requirement
        Expected: Raises IntegrityError on duplicate name
        """
        # Arrange
        session = test_db_session
        category1 = Category(name="test_category")
        session.add(category1)
        session.commit()
        
        # Act & Assert
        from sqlalchemy.exc import IntegrityError
        category2 = Category(name="test_category")
        session.add(category2)
        with pytest.raises(IntegrityError):
            session.commit()
    
    def test_category_repr(self, test_db_session):
        """
        Test: Category __repr__ method
        Against: Requirement - Debug representation
        Expected: Returns informative string representation
        """
        # Arrange
        session = test_db_session
        category = Category(name="test", email_count=42)
        session.add(category)
        session.commit()
        
        # Act
        result = repr(category)
        
        # Assert
        assert "Category" in result
        assert "test" in result
        assert "42" in result


class TestSearchHistoryModel:
    """Test suite for SearchHistory model"""
    
    def test_create_search_history_success(self, test_db_session):
        """
        Test: Create search history entry
        Against: Database schema requirement
        Expected: SearchHistory created with all fields
        """
        # Arrange
        session = test_db_session
        search_data = {
            "query": "find emails from john",
            "results_count": 15
        }
        
        # Act
        search = SearchHistory(**search_data)
        session.add(search)
        session.commit()
        session.refresh(search)
        
        # Assert
        assert search.id is not None
        assert search.query == "find emails from john"
        assert search.results_count == 15
        assert search.timestamp is not None
    
    def test_search_history_very_long_query(self, test_db_session):
        """
        Test: SearchHistory with very long query
        Against: Edge case - Large text query
        Expected: Successfully stores long query
        """
        # Arrange
        session = test_db_session
        long_query = "search " * 1000  # Very long query
        search = SearchHistory(query=long_query, results_count=0)
        
        # Act
        session.add(search)
        session.commit()
        session.refresh(search)
        
        # Assert
        assert search.id is not None
        assert len(search.query) > 5000
    
    def test_search_history_repr(self, test_db_session):
        """
        Test: SearchHistory __repr__ method
        Against: Requirement - Debug representation
        Expected: Returns informative string representation
        """
        # Arrange
        session = test_db_session
        search = SearchHistory(query="test query", results_count=5)
        session.add(search)
        session.commit()
        
        # Act
        result = repr(search)
        
        # Assert
        assert "SearchHistory" in result
        assert "test query" in result


class TestSavedSearchModel:
    """Test suite for SavedSearch model"""
    
    def test_create_saved_search_success(self, test_db_session):
        """
        Test: Create saved search
        Against: Database schema requirement
        Expected: SavedSearch created with all fields
        """
        # Arrange
        session = test_db_session
        saved_search_data = {
            "name": "Important Emails",
            "query_params": {
                "category": "academic",
                "starred": True,
                "date_from": "2026-01-01"
            },
            "user_id": "user123"
        }
        
        # Act
        saved_search = SavedSearch(**saved_search_data)
        session.add(saved_search)
        session.commit()
        session.refresh(saved_search)
        
        # Assert
        assert saved_search.id is not None
        assert saved_search.name == "Important Emails"
        assert saved_search.query_params["category"] == "academic"
        assert saved_search.user_id == "user123"
    
    def test_saved_search_to_dict(self, test_db_session):
        """
        Test: SavedSearch to_dict method
        Against: Requirement - Serialization method
        Expected: Returns complete dict representation
        """
        # Arrange
        session = test_db_session
        saved_search = SavedSearch(
            name="Test Search",
            query_params={"test": "value"},
            user_id="user1"
        )
        session.add(saved_search)
        session.commit()
        session.refresh(saved_search)
        
        # Act
        result = saved_search.to_dict()
        
        # Assert
        assert "id" in result
        assert "name" in result
        assert "query_params" in result
        assert "user_id" in result
        assert result["name"] == "Test Search"
    
    def test_saved_search_complex_query_params(self, test_db_session):
        """
        Test: SavedSearch with complex query parameters
        Against: Edge case - Complex JSON query params
        Expected: Properly stores complex parameters
        """
        # Arrange
        session = test_db_session
        complex_params = {
            "filters": {
                "categories": ["academic", "work"],
                "date_range": {
                    "from": "2026-01-01",
                    "to": "2026-12-31"
                },
                "has_attachments": True,
                "min_confidence": 80
            },
            "sort": {"field": "date", "order": "desc"}
        }
        saved_search = SavedSearch(
            name="Complex Search",
            query_params=complex_params,
            user_id="user1"
        )
        
        # Act
        session.add(saved_search)
        session.commit()
        session.refresh(saved_search)
        
        # Assert
        assert saved_search.query_params["filters"]["categories"] == ["academic", "work"]
        assert saved_search.query_params["sort"]["order"] == "desc"
    
    def test_saved_search_repr(self, test_db_session):
        """
        Test: SavedSearch __repr__ method
        Against: Requirement - Debug representation
        Expected: Returns informative string representation
        """
        # Arrange
        session = test_db_session
        saved_search = SavedSearch(
            name="My Search",
            query_params={"test": "value"},
            user_id="user1"
        )
        session.add(saved_search)
        session.commit()
        
        # Act
        result = repr(saved_search)
        
        # Assert
        assert "SavedSearch" in result
        assert "My Search" in result


class TestDatabaseIndexes:
    """Test suite for database indexes"""
    
    def test_email_indexes_exist(self, test_db_session):
        """
        Test: Email model has required indexes
        Against: Performance requirement - Indexed columns
        Expected: Indexes exist on frequently queried columns
        """
        # Arrange
        session = test_db_session
        
        # Act
        from src.models.email_models import Email
        indexes = [idx.name for idx in Email.__table__.indexes]
        
        # Assert
        assert 'idx_email_category_date' in indexes
        assert 'idx_email_from_date' in indexes
        assert 'idx_email_thread_date' in indexes
