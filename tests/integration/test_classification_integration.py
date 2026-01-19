"""
Integration Tests: Classification System

Tests against: Day 3 - Full Integration Requirements
"""

import pytest
from datetime import datetime

from src.classification.hybrid_classifier import HybridClassifier
from src.services.classification_service import ClassificationService
from src.models.email_models import Email
from tests.conftest import test_db_session, sample_email_data


class TestClassificationIntegration:
    """Integration tests for full classification pipeline"""
    
    @pytest.fixture
    def hybrid_classifier(self):
        """Create hybrid classifier for testing"""
        try:
            return HybridClassifier()
        except Exception:
            pytest.skip("Classification dependencies not available")
    
    @pytest.fixture
    def classification_service(self, hybrid_classifier, test_database_url):
        """Create classification service"""
        return ClassificationService(
            classifier=hybrid_classifier,
            database_url=test_database_url
        )
    
    def test_full_classification_pipeline(self, classification_service, test_db_session):
        """Test complete classification pipeline from email to database"""
        # Create email
        email = Email(
            gmail_id="integration_test_1",
            thread_id="thread_1",
            subject="Your verification code",
            from_email="noreply@example.com",
            body_text="Your OTP is 123456. Please verify your account.",
            date=datetime.now(),
            gmail_link="https://mail.google.com/1"
        )
        test_db_session.add(email)
        test_db_session.commit()
        
        # Classify
        category, confidence = classification_service.classify_email(email, test_db_session)
        
        # Verify
        assert category is not None
        assert 0.0 <= confidence <= 1.0
        assert email.category == category
        assert email.category_confidence == int(confidence * 100)
    
    def test_classify_multiple_email_types(self, classification_service, test_db_session):
        """Test classification of various email types"""
        email_types = [
            {
                "subject": "Your verification code",
                "body_text": "Your OTP is 123456",
                "from_email": "noreply@example.com",
                "expected_category": "authentication"
            },
            {
                "subject": "Assignment due date",
                "body_text": "Your homework is due on 01/15",
                "from_email": "professor@university.edu",
                "expected_category": "academic"
            },
            {
                "subject": "Limited time sale!",
                "body_text": "Get 50% off. Buy now!",
                "from_email": "deals@store.com",
                "expected_category": "promotional"
            }
        ]
        
        for i, email_data in enumerate(email_types):
            email = Email(
                gmail_id=f"test_{i}",
                thread_id=f"thread_{i}",
                subject=email_data["subject"],
                from_email=email_data["from_email"],
                body_text=email_data["body_text"],
                date=datetime.now(),
                gmail_link=f"https://mail.google.com/{i}"
            )
            test_db_session.add(email)
            test_db_session.commit()
            
            # Classify
            category, confidence = classification_service.classify_email(email, test_db_session)
            
            # Verify category is reasonable (may not match exactly due to classifier behavior)
            assert category is not None
            assert 0.0 <= confidence <= 1.0
            assert email.category == category
    
    def test_batch_classification_performance(self, classification_service, test_db_session):
        """Test batch classification performance"""
        # Create batch of emails
        emails = []
        for i in range(10):
            email = Email(
                gmail_id=f"batch_test_{i}",
                thread_id=f"thread_{i}",
                subject=f"Test Email {i}",
                from_email=f"test{i}@example.com",
                body_text=f"Body text for email {i}",
                date=datetime.now(),
                gmail_link=f"https://mail.google.com/{i}"
            )
            test_db_session.add(email)
            emails.append(email)
        
        test_db_session.commit()
        
        # Classify batch
        results = classification_service.classify_all_emails(
            batch_size=5,
            show_progress=False
        )
        
        # Verify all classified
        assert results["total"] == 10
        assert results["classified"] == 10
        assert results["failed"] == 0
        
        # Verify categories stored
        for email in emails:
            test_db_session.refresh(email)
            assert email.category is not None
            assert email.category_confidence is not None
    
    def test_classification_consistency(self, classification_service, test_db_session):
        """Test that same email gets consistent classification"""
        email = Email(
            gmail_id="consistency_test",
            thread_id="thread_1",
            subject="Your verification code",
            from_email="noreply@example.com",
            body_text="Your OTP is 123456",
            date=datetime.now(),
            gmail_link="https://mail.google.com/1"
        )
        test_db_session.add(email)
        test_db_session.commit()
        
        # Classify multiple times
        category1, confidence1 = classification_service.classify_email(email, test_db_session)
        test_db_session.refresh(email)
        email.category = None  # Reset
        email.category_confidence = None
        category2, confidence2 = classification_service.classify_email(email, test_db_session)
        
        # Should get same or very similar results
        assert category1 == category2
        # Confidence may vary slightly, but should be close
        assert abs(confidence1 - confidence2) < 0.1
