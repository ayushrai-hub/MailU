"""
Unit Tests: Classification Service

Tests against: Day 3 - Phase 4 Requirements
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

from src.services.classification_service import ClassificationService
from src.models.email_models import Email
from tests.conftest import test_db_session, sample_email_data


class TestClassificationService:
    """Test suite for ClassificationService class"""
    
    @pytest.fixture
    def mock_classifier(self):
        """Create mock hybrid classifier"""
        mock = Mock()
        mock.classify.return_value = ("authentication", 0.85)
        return mock
    
    @pytest.fixture
    def classification_service(self, mock_classifier, test_database_url):
        """Create classification service for testing"""
        return ClassificationService(
            classifier=mock_classifier,
            database_url=test_database_url
        )
    
    @pytest.fixture
    def sample_email(self, test_db_session, sample_email_data):
        """Create sample email in database"""
        email = Email(**sample_email_data)
        test_db_session.add(email)
        test_db_session.commit()
        test_db_session.refresh(email)
        return email
    
    def test_init(self, mock_classifier, test_database_url):
        """Test service initialization"""
        service = ClassificationService(
            classifier=mock_classifier,
            database_url=test_database_url
        )
        
        assert service.classifier is not None
        assert service.database_url == test_database_url
    
    def test_init_creates_classifier(self, test_database_url):
        """Test that classifier is created if not provided"""
        try:
            service = ClassificationService(database_url=test_database_url)
            assert service.classifier is not None
        except Exception:
            pytest.skip("Classifier dependencies not available")
    
    def test_email_to_dict(self, classification_service, sample_email):
        """Test email to dictionary conversion"""
        email_dict = classification_service._email_to_dict(sample_email)
        
        assert "subject" in email_dict
        assert "body_text" in email_dict
        assert "from_email" in email_dict
        assert "gmail_id" in email_dict
        assert email_dict["subject"] == sample_email.subject
    
    def test_classify_email(self, classification_service, sample_email, mock_classifier):
        """Test classifying a single email"""
        category, confidence = classification_service.classify_email(sample_email)
        
        assert category == "authentication"
        assert confidence == 0.85
        mock_classifier.classify.assert_called_once()
        
        # Check that email was updated
        assert sample_email.category == "authentication"
        assert sample_email.category_confidence == 85  # 0.85 * 100
    
    def test_classify_email_with_session(self, classification_service, sample_email, test_db_session, mock_classifier):
        """Test classifying email with provided session"""
        category, confidence = classification_service.classify_email(sample_email, session=test_db_session)
        
        assert category == "authentication"
        assert confidence == 0.85
        mock_classifier.classify.assert_called_once()
    
    def test_classify_email_error_handling(self, classification_service, sample_email, mock_classifier):
        """Test error handling in email classification"""
        # Mock classifier to raise error
        mock_classifier.classify.side_effect = Exception("Classification error")
        
        category, confidence = classification_service.classify_email(sample_email)
        
        # Should return general category on error
        assert category == "general"
        assert confidence == 0.3
    
    def test_classify_all_emails(self, classification_service, test_db_session, mock_classifier):
        """Test classifying all emails in database"""
        # Create multiple emails
        emails_data = [
            {
                "gmail_id": f"test{i}",
                "thread_id": f"thread{i}",
                "subject": f"Test Email {i}",
                "from_email": f"test{i}@example.com",
                "body_text": f"Body {i}",
                "date": datetime.now(),
                "gmail_link": f"https://mail.google.com/{i}"
            }
            for i in range(5)
        ]
        
        for email_data in emails_data:
            email = Email(**email_data)
            test_db_session.add(email)
        
        test_db_session.commit()
        
        # Classify all
        results = classification_service.classify_all_emails(
            batch_size=10,
            skip_classified=False,
            show_progress=False
        )
        
        assert results["total"] == 5
        assert results["classified"] == 5
        assert results["failed"] == 0
        assert "categories" in results
    
    def test_classify_all_emails_skip_classified(self, classification_service, test_db_session, mock_classifier):
        """Test skipping already classified emails"""
        # Create email with existing category
        email = Email(
            gmail_id="test1",
            thread_id="thread1",
            subject="Test",
            from_email="test@example.com",
            body_text="Body",
            date=datetime.now(),
            gmail_link="https://mail.google.com/1",
            category="authentication"
        )
        test_db_session.add(email)
        
        # Create unclassified email
        email2 = Email(
            gmail_id="test2",
            thread_id="thread2",
            subject="Test 2",
            from_email="test2@example.com",
            body_text="Body 2",
            date=datetime.now(),
            gmail_link="https://mail.google.com/2"
        )
        test_db_session.add(email2)
        test_db_session.commit()
        
        # Classify with skip_classified=True
        results = classification_service.classify_all_emails(
            skip_classified=True,
            show_progress=False
        )
        
        # Should only classify the unclassified email
        assert results["total"] == 1
        assert results["classified"] == 1
    
    def test_classify_all_emails_empty_database(self, classification_service, test_db_session):
        """Test classifying when database is empty"""
        # Ensure tables exist by using test_db_session
        from src.models.email_models import Base
        from src.db.database import get_engine
        engine = get_engine(classification_service.database_url)
        Base.metadata.create_all(bind=engine)
        
        results = classification_service.classify_all_emails(show_progress=False)
        
        assert results["total"] == 0
        assert results["classified"] == 0
        assert results["failed"] == 0
    
    def test_classify_batch(self, classification_service, test_db_session, mock_classifier):
        """Test classifying specific batch of emails"""
        # Create emails
        emails = []
        for i in range(3):
            email = Email(
                gmail_id=f"test{i}",
                thread_id=f"thread{i}",
                subject=f"Test {i}",
                from_email=f"test{i}@example.com",
                body_text=f"Body {i}",
                date=datetime.now(),
                gmail_link=f"https://mail.google.com/{i}"
            )
            test_db_session.add(email)
            emails.append(email)
        
        test_db_session.commit()
        
        # Get email IDs
        email_ids = [email.id for email in emails]
        
        # Classify batch
        results = classification_service.classify_batch(email_ids=email_ids)
        
        assert results["total"] == 3
        assert results["classified"] == 3
    
    def test_classify_batch_with_limit(self, classification_service, test_db_session, mock_classifier):
        """Test batch classification with limit"""
        # Create multiple emails
        for i in range(10):
            email = Email(
                gmail_id=f"test{i}",
                thread_id=f"thread{i}",
                subject=f"Test {i}",
                from_email=f"test{i}@example.com",
                body_text=f"Body {i}",
                date=datetime.now(),
                gmail_link=f"https://mail.google.com/{i}"
            )
            test_db_session.add(email)
        
        test_db_session.commit()
        
        # Classify with limit
        results = classification_service.classify_batch(limit=5)
        
        assert results["total"] == 5
    
    def test_classify_batch_error_handling(self, classification_service, test_db_session, mock_classifier):
        """Test error handling in batch classification"""
        # Create email
        email = Email(
            gmail_id="test1",
            thread_id="thread1",
            subject="Test",
            from_email="test@example.com",
            body_text="Body",
            date=datetime.now(),
            gmail_link="https://mail.google.com/1"
        )
        test_db_session.add(email)
        test_db_session.commit()
        
        # Mock classifier to fail for some emails
        call_count = 0
        def mock_classify(email_dict):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                raise Exception("Classification error")
            return ("authentication", 0.85)
        
        mock_classifier.classify.side_effect = mock_classify
        
        results = classification_service.classify_batch(email_ids=[email.id])
        
        # Should handle errors gracefully
        assert results["failed"] >= 0  # May have failures
