"""
Integration Test: Database → Classification → Database Update

Tests: Integration between database, classification service, and updates
Data Flow: Database → Load Email → Classify → Update Category → Save
State Changes: Email category updated in database
"""

import pytest
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock

from src.models.email_models import Email, Category
from src.classification.hybrid_classifier import HybridClassifier
from src.classification.rule_based_classifier import RuleBasedClassifier
from src.classification.zero_shot_classifier import ZeroShotClassifier
from src.services.classification_service import ClassificationService


class TestDbClassificationIntegration:
    """Integration tests for Database → Classification → Update flow"""
    
    @pytest.fixture
    def classification_service(self):
        """Classification service with mocked classifier"""
        with patch('src.classification.hybrid_classifier.pipeline') as mock_pipeline:
            mock_pipeline.return_value = Mock(return_value={'labels': ['academic'], 'scores': [0.9]})
            service = ClassificationService()
            return service
    
    @pytest.mark.integration
    def test_classify_single_email_flow(
        self,
        test_db_session,
        classification_service
    ):
        """
        Test: Classify single email and update database
        Against: Integration requirement - Single email classification
        Expected: Email loaded, classified, category saved
        """
        # Arrange - Create unclassified email
        email = Email(
            gmail_id="test_classify_1",
            subject="Research Paper on Machine Learning",
            from_email="professor@university.edu",
            body_text="This paper discusses neural networks and deep learning.",
            date=datetime.now(),
            category=None  # Unclassified
        )
        test_db_session.add(email)
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Act - Load email
        loaded_email = test_db_session.query(Email).filter_by(
            gmail_id="test_classify_1"
        ).first()
        
        # Act - Classify
        category = classification_service.classify_email(
            loaded_email.subject,
            loaded_email.body_text
        )
        
        # Act - Update database
        loaded_email.category = category
        test_db_session.commit()
        test_db_session.refresh(loaded_email)
        
        # Assert
        assert loaded_email.category is not None
        assert isinstance(loaded_email.category, str)
        assert len(loaded_email.category) > 0
    
    @pytest.mark.integration
    def test_batch_classification_flow(
        self,
        test_db_session,
        classification_service
    ):
        """
        Test: Batch classification and update
        Against: Integration requirement - Batch processing
        Expected: Multiple emails classified and saved
        """
        # Arrange - Create multiple unclassified emails
        emails = []
        for i in range(5):
            email = Email(
                gmail_id=f"batch_test_{i}",
                subject=f"Email {i}",
                from_email=f"sender{i}@example.com",
                body_text=f"Content for email {i}",
                date=datetime.now(),
                category=None
            )
            test_db_session.add(email)
            emails.append(email)
        test_db_session.commit()
        
        # Act - Load unclassified emails
        unclassified = test_db_session.query(Email).filter_by(
            category=None
        ).all()
        
        # Act - Classify batch
        for email in unclassified:
            category = classification_service.classify_email(
                email.subject,
                email.body_text
            )
            email.category = category
        
        # Act - Save batch
        test_db_session.commit()
        
        # Assert
        classified = test_db_session.query(Email).filter(
            Email.category.isnot(None)
        ).all()
        assert len(classified) >= 5
        for email in classified:
            assert email.category is not None
    
    @pytest.mark.integration
    def test_classification_with_rule_based(self, test_db_session):
        """
        Test: Rule-based classification integration
        Against: Integration requirement - Rule-based classifier
        Expected: Email classified using rules and saved
        """
        # Arrange
        email = Email(
            gmail_id="rule_test_1",
            subject="Meeting Reminder",
            from_email="calendar@company.com",
            body_text="Meeting at 3pm today",
            date=datetime.now(),
            category=None
        )
        test_db_session.add(email)
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Act - Load and classify
        loaded_email = test_db_session.query(Email).filter_by(
            gmail_id="rule_test_1"
        ).first()
        
        rule_classifier = RuleBasedClassifier()
        category = rule_classifier.classify(
            loaded_email.subject,
            loaded_email.body_text,
            loaded_email.from_email
        )
        
        # Act - Update
        loaded_email.category = category
        test_db_session.commit()
        test_db_session.refresh(loaded_email)
        
        # Assert
        assert loaded_email.category is not None
    
    @pytest.mark.integration
    @patch('src.classification.zero_shot_classifier.pipeline')
    def test_classification_with_zero_shot(
        self,
        mock_pipeline,
        test_db_session
    ):
        """
        Test: Zero-shot classification integration
        Against: Integration requirement - ML classifier
        Expected: Email classified using ML model and saved
        """
        # Arrange - Mock classifier
        mock_pipeline.return_value = Mock(
            return_value={'labels': ['promotional'], 'scores': [0.85]}
        )
        
        email = Email(
            gmail_id="zeroshot_test_1",
            subject="Special Offer - 50% Off!",
            from_email="sales@shop.com",
            body_text="Limited time offer on all products",
            date=datetime.now(),
            category=None
        )
        test_db_session.add(email)
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Act
        loaded_email = test_db_session.query(Email).filter_by(
            gmail_id="zeroshot_test_1"
        ).first()
        
        classifier = ZeroShotClassifier()
        category = classifier.classify(
            loaded_email.subject,
            loaded_email.body_text
        )
        
        loaded_email.category = category
        test_db_session.commit()
        test_db_session.refresh(loaded_email)
        
        # Assert
        assert loaded_email.category == "promotional"
    
    @pytest.mark.integration
    def test_reclassification_flow(self, test_db_session, classification_service):
        """
        Test: Reclassification of already classified email
        Against: Integration requirement - Update existing classification
        Expected: Email category updated correctly
        """
        # Arrange - Create classified email
        email = Email(
            gmail_id="reclass_test_1",
            subject="Updated Content",
            from_email="sender@example.com",
            body_text="Original content",
            date=datetime.now(),
            category="personal"
        )
        test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Update content and reclassify
        email.body_text = "Professional work-related content"
        test_db_session.commit()
        
        new_category = classification_service.classify_email(
            email.subject,
            email.body_text
        )
        email.category = new_category
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Assert
        assert email.category is not None
        assert email.category != "personal"  # Should be different
    
    @pytest.mark.integration
    def test_classification_transaction_rollback(self, test_db_session):
        """
        Test: Transaction rollback on classification error
        Against: Integration requirement - Error handling
        Expected: Database unchanged if classification fails
        """
        # Arrange
        email = Email(
            gmail_id="rollback_test_1",
            subject="Test Email",
            from_email="test@example.com",
            body_text="Test content",
            date=datetime.now(),
            category=None
        )
        test_db_session.add(email)
        test_db_session.commit()
        original_category = email.category
        
        # Act - Simulate classification error
        try:
            email.category = "new_category"
            # Simulate error before commit
            raise Exception("Classification service error")
        except Exception:
            test_db_session.rollback()
        
        test_db_session.refresh(email)
        
        # Assert - Category unchanged
        assert email.category == original_category
    
    @pytest.mark.integration
    def test_category_statistics_update(self, test_db_session, classification_service):
        """
        Test: Category statistics after batch classification
        Against: Integration requirement - Analytics
        Expected: Category counts updated correctly
        """
        # Arrange - Create diverse emails
        email_data = [
            ("Academic paper", "professor@edu.com", "Research findings"),
            ("Meeting invite", "calendar@work.com", "Team meeting"),
            ("Sale announcement", "shop@store.com", "50% discount"),
            ("Project update", "manager@company.com", "Status report"),
            ("Newsletter", "news@site.com", "Latest updates")
        ]
        
        for subject, from_email, body in email_data:
            email = Email(
                gmail_id=f"stats_test_{subject}",
                subject=subject,
                from_email=from_email,
                body_text=body,
                date=datetime.now(),
                category=None
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Classify all
        emails = test_db_session.query(Email).filter_by(category=None).all()
        for email in emails:
            category = classification_service.classify_email(
                email.subject,
                email.body_text
            )
            email.category = category
        test_db_session.commit()
        
        # Act - Get statistics
        from sqlalchemy import func
        category_counts = test_db_session.query(
            Email.category,
            func.count(Email.id)
        ).group_by(Email.category).all()
        
        # Assert
        assert len(category_counts) > 0
        total_classified = sum(count for _, count in category_counts)
        assert total_classified >= len(email_data)
    
    @pytest.mark.integration
    def test_classification_with_empty_content(self, test_db_session):
        """
        Test: Classification with empty/minimal content
        Against: Integration requirement - Edge case handling
        Expected: Default category assigned or error handled
        """
        # Arrange
        email = Email(
            gmail_id="empty_test_1",
            subject="",
            from_email="test@example.com",
            body_text="",
            date=datetime.now(),
            category=None
        )
        test_db_session.add(email)
        test_db_session.commit()
        
        # Act
        rule_classifier = RuleBasedClassifier()
        category = rule_classifier.classify(
            email.subject or "",
            email.body_text or "",
            email.from_email
        )
        
        email.category = category or "uncategorized"
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Assert - Should have some category
        assert email.category is not None
