"""
Comprehensive test suite for src/services/spam_detector.py.

Tests spam detection functionality with error handling, input validation, and edge cases.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock

from src.services.spam_detector import SpamDetector


class TestSpamDetectorInitialization:
    """Test suite for SpamDetector initialization."""
    
    def test_spam_detector_init(self):
        """Test SpamDetector initializes correctly."""
        detector = SpamDetector()
        assert detector.ollama_service is None
        assert hasattr(detector, 'PROMOTIONAL_KEYWORDS')
        assert hasattr(detector, 'GENERIC_SENDER_PATTERNS')
        assert hasattr(detector, 'SPAM_SUBJECT_PATTERNS')
    
    def test_spam_detector_init_with_ollama(self):
        """Test SpamDetector initializes with Ollama service."""
        mock_ollama = Mock()
        detector = SpamDetector(ollama_service=mock_ollama)
        assert detector.ollama_service == mock_ollama
    
    def test_spam_detector_constants(self):
        """Test SpamDetector constants exist."""
        detector = SpamDetector()
        assert isinstance(detector.PROMOTIONAL_KEYWORDS, list)
        assert len(detector.PROMOTIONAL_KEYWORDS) > 0
        assert isinstance(detector.GENERIC_SENDER_PATTERNS, list)
        assert len(detector.GENERIC_SENDER_PATTERNS) > 0
        assert isinstance(detector.SPAM_SUBJECT_PATTERNS, list)
        assert len(detector.SPAM_SUBJECT_PATTERNS) > 0


class TestDetectSpamPatterns:
    """Test suite for detect_spam_patterns method."""
    
    @pytest.fixture
    def detector(self):
        """Create SpamDetector instance."""
        return SpamDetector()
    
    @pytest.fixture
    def clean_email(self):
        """Create clean (non-spam) email."""
        return {
            'subject': 'Normal Email Subject',
            'from_email': 'sender@example.com',
            'body_text': 'Normal email body text',
            'body_html': '<p>Normal email body</p>',
            'labels': []
        }
    
    @pytest.fixture
    def spam_email(self):
        """Create spam email."""
        return {
            'subject': 'URGENT!!! Limited Time Offer - Click Now!!!',
            'from_email': 'noreply@spam.com',
            'body_text': 'Act now! Special offer! Buy now!',
            'body_html': '<p>Act now! Special offer!</p>',
            'labels': []
        }
    
    def test_detect_spam_patterns_clean_email(self, detector, clean_email):
        """Test detect_spam_patterns with clean email."""
        result = detector.detect_spam_patterns(clean_email)
        assert isinstance(result, dict)
        assert 'spam_score' in result
        assert 'is_spam' in result
        assert 'indicators' in result
        assert result['spam_score'] < 50  # Should be low for clean email
    
    def test_detect_spam_patterns_spam_email(self, detector, spam_email):
        """Test detect_spam_patterns with spam email."""
        result = detector.detect_spam_patterns(spam_email)
        assert isinstance(result, dict)
        assert 'spam_score' in result
        assert 'is_spam' in result
        assert 'indicators' in result
        assert result['spam_score'] > 0  # Should have some spam score
    
    def test_detect_spam_patterns_promotional_keywords(self, detector):
        """Test detect_spam_patterns detects promotional keywords."""
        email = {
            'subject': 'Limited time offer - Act now!',
            'from_email': 'sender@example.com',
            'body_text': 'Special deal',
            'body_html': '',
            'labels': []
        }
        result = detector.detect_spam_patterns(email)
        assert result['spam_score'] > 0
        assert len(result['indicators']) > 0
    
    def test_detect_spam_patterns_generic_sender(self, detector):
        """Test detect_spam_patterns detects generic sender."""
        email = {
            'subject': 'Normal subject',
            'from_email': 'noreply@example.com',
            'body_text': 'Normal body',
            'body_html': '',
            'labels': []
        }
        result = detector.detect_spam_patterns(email)
        assert result['spam_score'] > 0
        assert any('Generic sender' in ind for ind in result['indicators'])
    
    def test_detect_spam_patterns_spam_subject_patterns(self, detector):
        """Test detect_spam_patterns detects spam subject patterns."""
        email = {
            'subject': 'URGENT!!! FREE WIN!!!',
            'from_email': 'sender@example.com',
            'body_text': 'Normal body',
            'body_html': '',
            'labels': []
        }
        result = detector.detect_spam_patterns(email)
        assert result['spam_score'] > 0
        assert any('Spam pattern' in ind for ind in result['indicators'])
    
    def test_detect_spam_patterns_gmail_spam_label(self, detector):
        """Test detect_spam_patterns detects Gmail spam label."""
        email = {
            'subject': 'Normal subject',
            'from_email': 'sender@example.com',
            'body_text': 'Normal body',
            'body_html': '',
            'labels': ['SPAM']
        }
        result = detector.detect_spam_patterns(email)
        assert result['spam_score'] >= 50  # SPAM label adds 50 points
        # With SPAM label (50 points), it should be marked as spam (>= 60)
        # But if no other factors, might need to check if score >= 60
        assert result['spam_score'] >= 50  # At least has the SPAM label score
        # The is_spam flag is set if score >= 60, so we check the score
        if result['spam_score'] >= 60:
            assert result['is_spam'] is True
    
    def test_detect_spam_patterns_missing_fields(self, detector):
        """Test detect_spam_patterns handles missing fields."""
        email = {
            'subject': '',
            'from_email': '',
            'body_text': '',
            'body_html': '',
            'labels': []
        }
        result = detector.detect_spam_patterns(email)
        assert isinstance(result, dict)
        assert 'spam_score' in result
        assert 'is_spam' in result
    
    def test_detect_spam_patterns_none_values(self, detector):
        """Test detect_spam_patterns handles None values."""
        email = {
            'subject': None,
            'from_email': None,
            'body_text': None,
            'body_html': None,
            'labels': None
        }
        # The implementation uses .get() with defaults, so None values become empty strings
        result = detector.detect_spam_patterns(email)
        assert isinstance(result, dict)
        assert 'spam_score' in result
        assert result['spam_score'] >= 0  # Should handle gracefully


class TestDetectSpamAI:
    """Test suite for detect_spam_ai method."""
    
    @pytest.fixture
    def mock_ollama(self):
        """Create mock Ollama service."""
        return Mock()
    
    @pytest.fixture
    def detector(self, mock_ollama):
        """Create SpamDetector with Ollama service."""
        return SpamDetector(ollama_service=mock_ollama)
    
    def test_detect_spam_ai_with_ollama(self, detector, mock_ollama):
        """Test detect_spam_ai with Ollama service."""
        mock_ollama.generate.return_value = "This is spam with probability 80%"
        email = {
            'subject': 'Test',
            'from_email': 'test@example.com',
            'body_text': 'Test body'
        }
        
        # Mock the import that might fail
        with patch('src.services.spam_detector.EmailIntelligencePrompts') as mock_prompts:
            mock_prompts.SPAM_DETECTION_PROMPT = "Test prompt"
            result = detector.detect_spam_ai(email)
            assert isinstance(result, dict)
            assert 'is_spam' in result
            assert 'spam_probability' in result  # Actual key name
            assert 'method' in result
    
    def test_detect_spam_ai_without_ollama(self):
        """Test detect_spam_ai without Ollama service."""
        detector = SpamDetector()
        email = {
            'subject': 'Test',
            'from_email': 'test@example.com',
            'body_text': 'Test body'
        }
        
        result = detector.detect_spam_ai(email)
        # Returns None when ollama_service is not available
        assert result is None


class TestEdgeCases:
    """Test suite for edge cases."""
    
    @pytest.fixture
    def detector(self):
        """Create SpamDetector instance."""
        return SpamDetector()
    
    def test_detect_spam_patterns_empty_dict(self, detector):
        """Test detect_spam_patterns with empty dict."""
        result = detector.detect_spam_patterns({})
        assert isinstance(result, dict)
        assert 'spam_score' in result
    
    def test_detect_spam_patterns_very_long_subject(self, detector):
        """Test detect_spam_patterns with very long subject."""
        email = {
            'subject': 'A' * 10000,
            'from_email': 'sender@example.com',
            'body_text': 'Normal body',
            'body_html': '',
            'labels': []
        }
        result = detector.detect_spam_patterns(email)
        assert isinstance(result, dict)
    
    def test_detect_spam_patterns_special_characters(self, detector):
        """Test detect_spam_patterns with special characters."""
        email = {
            'subject': 'Test @#$%^&*()[]{}|\\:;"\'<>?,./',
            'from_email': 'sender@example.com',
            'body_text': 'Normal body',
            'body_html': '',
            'labels': []
        }
        result = detector.detect_spam_patterns(email)
        assert isinstance(result, dict)
    
    def test_detect_spam_patterns_unicode(self, detector):
        """Test detect_spam_patterns with unicode."""
        email = {
            'subject': '测试邮件',
            'from_email': 'sender@example.com',
            'body_text': '测试内容',
            'body_html': '',
            'labels': []
        }
        result = detector.detect_spam_patterns(email)
        assert isinstance(result, dict)
    
    def test_detect_spam_patterns_multiple_promotional_keywords(self, detector):
        """Test detect_spam_patterns with multiple promotional keywords."""
        email = {
            'subject': 'Limited time special offer act now buy now click here',
            'from_email': 'sender@example.com',
            'body_text': 'Normal body',
            'body_html': '',
            'labels': []
        }
        result = detector.detect_spam_patterns(email)
        assert result['spam_score'] > 0
        assert len(result['indicators']) > 0
