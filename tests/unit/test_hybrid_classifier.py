"""
Unit Tests: Hybrid Classifier

Tests against: Day 3 - Phase 3 Requirements
"""

import pytest
from unittest.mock import Mock, patch
from src.classification.hybrid_classifier import HybridClassifier
from src.classification.rule_based_classifier import RuleBasedClassifier
from src.classification.zero_shot_classifier import ZeroShotClassifier


class TestHybridClassifier:
    """Test suite for HybridClassifier class"""
    
    @pytest.fixture
    def rule_classifier(self):
        """Create rule-based classifier for testing"""
        return RuleBasedClassifier()
    
    @pytest.fixture
    def mock_zero_shot(self):
        """Create mock zero-shot classifier"""
        mock = Mock(spec=ZeroShotClassifier)
        mock.classify.return_value = ("general", 0.5)
        return mock
    
    @pytest.fixture
    def hybrid_classifier(self, rule_classifier, mock_zero_shot):
        """Create hybrid classifier for testing"""
        return HybridClassifier(
            rule_classifier=rule_classifier,
            zero_shot_classifier=mock_zero_shot
        )
    
    def test_init(self, rule_classifier, mock_zero_shot):
        """Test hybrid classifier initialization"""
        classifier = HybridClassifier(
            rule_classifier=rule_classifier,
            zero_shot_classifier=mock_zero_shot
        )
        
        assert classifier.rule_classifier is not None
        assert classifier.zero_shot_classifier is not None
    
    def test_init_creates_classifiers(self):
        """Test that classifiers are created if not provided"""
        try:
            classifier = HybridClassifier()
            assert classifier.rule_classifier is not None
            # Zero-shot may not be available, so we check if it's None or not
            assert hasattr(classifier, 'zero_shot_classifier')
        except Exception:
            pytest.skip("Zero-shot model not available")
    
    def test_classify_high_confidence_rule_based(self, hybrid_classifier, mock_zero_shot):
        """Test that high confidence rule-based results are used directly"""
        email = {
            "subject": "Your verification code",
            "body_text": "Your OTP is 123456. Please verify your account.",
            "from_email": "noreply@example.com"
        }
        
        category, confidence = hybrid_classifier.classify(email)
        
        # Should use rule-based result (high confidence > 0.8)
        assert category == "authentication"
        assert confidence >= 0.8
        # Zero-shot should not be called for high confidence
        mock_zero_shot.classify.assert_not_called()
    
    def test_classify_low_confidence_uses_zero_shot(self, hybrid_classifier, mock_zero_shot):
        """Test that low confidence triggers zero-shot classification"""
        email = {
            "subject": "Hello",
            "body_text": "Just wanted to say hi.",
            "from_email": "friend@example.com"
        }
        
        # Mock zero-shot to return specific result
        mock_zero_shot.classify.return_value = ("general", 0.6)
        
        category, confidence = hybrid_classifier.classify(email)
        
        # Zero-shot should be called for low confidence rule-based
        mock_zero_shot.classify.assert_called_once()
        assert 0.0 <= confidence <= 1.0
    
    def test_classify_compares_confidence(self, hybrid_classifier, mock_zero_shot):
        """Test that higher confidence result is used"""
        email = {
            "subject": "Test",
            "body_text": "Test body",
            "from_email": "test@example.com"
        }
        
        # Mock rule-based to return low confidence
        # Mock zero-shot to return higher confidence
        mock_zero_shot.classify.return_value = ("academic", 0.7)
        
        category, confidence = hybrid_classifier.classify(email)
        
        # Should use zero-shot result if higher confidence
        mock_zero_shot.classify.assert_called_once()
        assert confidence >= 0.6
    
    def test_classify_both_low_uses_zero_shot(self, hybrid_classifier, mock_zero_shot):
        """Test that zero-shot is preferred when both have low confidence"""
        email = {
            "subject": "Test",
            "body_text": "Test body",
            "from_email": "test@example.com"
        }
        
        # Mock both to return low confidence
        mock_zero_shot.classify.return_value = ("general", 0.4)
        
        category, confidence = hybrid_classifier.classify(email)
        
        # Should prefer zero-shot when both are low
        mock_zero_shot.classify.assert_called_once()
        assert category == "general"
    
    def test_classify_zero_shot_unavailable(self):
        """Test fallback when zero-shot is unavailable"""
        classifier = HybridClassifier()
        classifier.zero_shot_classifier = None
        
        email = {
            "subject": "Test",
            "body_text": "Test body",
            "from_email": "test@example.com"
        }
        
        category, confidence = classifier.classify(email)
        
        # Should use rule-based result
        assert category is not None
        assert 0.0 <= confidence <= 1.0
    
    def test_classify_zero_shot_error_handling(self, hybrid_classifier, mock_zero_shot):
        """Test error handling when zero-shot fails"""
        email = {
            "subject": "Test",
            "body_text": "Test body",
            "from_email": "test@example.com"
        }
        
        # Mock zero-shot to raise error
        mock_zero_shot.classify.side_effect = Exception("Model error")
        
        category, confidence = hybrid_classifier.classify(email)
        
        # Should fallback to rule-based
        assert category is not None
        assert 0.0 <= confidence <= 1.0
    
    def test_classify_batch(self, hybrid_classifier):
        """Test batch classification"""
        emails = [
            {"subject": "Test 1", "body_text": "Body 1", "from_email": "test1@example.com"},
            {"subject": "Test 2", "body_text": "Body 2", "from_email": "test2@example.com"}
        ]
        
        results = hybrid_classifier.classify_batch(emails)
        
        assert len(results) == 2
        assert all(isinstance(r, tuple) and len(r) == 2 for r in results)
        assert all(0.0 <= r[1] <= 1.0 for r in results)
    
    def test_classify_batch_with_errors(self, hybrid_classifier):
        """Test batch classification with errors"""
        emails = [
            {"subject": "Test", "body_text": "Body", "from_email": "test@example.com"},
            {"invalid": "email"}  # Invalid email structure
        ]
        
        results = hybrid_classifier.classify_batch(emails)
        
        assert len(results) == 2
        # Should handle errors gracefully
        assert all(isinstance(r, tuple) for r in results)
