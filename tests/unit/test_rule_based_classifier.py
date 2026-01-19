"""
Unit Tests: Rule-Based Classifier

Tests against: Day 3 - Phase 1 Requirements
"""

import pytest
from src.classification.rule_based_classifier import RuleBasedClassifier


class TestRuleBasedClassifier:
    """Test suite for RuleBasedClassifier class"""
    
    @pytest.fixture
    def classifier(self):
        """Create classifier instance for testing"""
        return RuleBasedClassifier()
    
    def test_init(self, classifier):
        """Test classifier initialization"""
        assert classifier is not None
        assert hasattr(classifier, 'category_keywords')
        assert hasattr(classifier, 'domain_patterns')
        assert hasattr(classifier, 'regex_patterns')
    
    def test_classify_authentication_email(self, classifier):
        """Test classification of authentication email"""
        email = {
            "subject": "Your verification code",
            "body_text": "Your OTP is 123456. Please enter this code to verify your account.",
            "from_email": "noreply@example.com"
        }
        
        category, confidence = classifier.classify(email)
        
        assert category == "authentication"
        assert confidence >= 0.6
    
    def test_classify_academic_email(self, classifier):
        """Test classification of academic email"""
        email = {
            "subject": "Assignment due date",
            "body_text": "Your homework assignment is due on 01/15. Please submit before the deadline.",
            "from_email": "professor@university.edu"
        }
        
        category, confidence = classifier.classify(email)
        
        assert category == "academic"
        assert confidence >= 0.6
    
    def test_classify_promotional_email(self, classifier):
        """Test classification of promotional email"""
        email = {
            "subject": "Limited time sale!",
            "body_text": "Get 50% off on all items. Buy now! Unsubscribe here.",
            "from_email": "deals@store.com"
        }
        
        category, confidence = classifier.classify(email)
        
        assert category == "promotional"
        assert confidence >= 0.6
    
    def test_classify_newsletter_email(self, classifier):
        """Test classification of newsletter email"""
        email = {
            "subject": "Weekly newsletter",
            "body_text": "Here's your weekly digest of news and updates.",
            "from_email": "newsletter@example.com"
        }
        
        category, confidence = classifier.classify(email)
        
        assert category == "newsletter"
        assert confidence >= 0.6
    
    def test_classify_meeting_email(self, classifier):
        """Test classification of meeting email"""
        email = {
            "subject": "Meeting invitation",
            "body_text": "You have a calendar invite for a Zoom meeting tomorrow.",
            "from_email": "calendar@example.com"
        }
        
        category, confidence = classifier.classify(email)
        
        assert category == "meeting"
        assert confidence >= 0.6
    
    def test_classify_transactional_email(self, classifier):
        """Test classification of transactional email"""
        email = {
            "subject": "Order confirmation",
            "body_text": "Your order #12345 has been confirmed. Receipt attached.",
            "from_email": "noreply@store.com"
        }
        
        category, confidence = classifier.classify(email)
        
        assert category == "transactional"
        assert confidence >= 0.6
    
    def test_classify_certification_email(self, classifier):
        """Test classification of certification email"""
        email = {
            "subject": "Course completion certificate",
            "body_text": "Congratulations! You have completed the course. Your certificate is attached.",
            "from_email": "certificates@platform.com"
        }
        
        category, confidence = classifier.classify(email)
        
        assert category == "certification"
        assert confidence >= 0.6
    
    def test_classify_spam_email(self, classifier):
        """Test classification of spam email"""
        email = {
            "subject": "Congratulations! You won!",
            "body_text": "Click here to claim your prize! Act now! Limited offer!",
            "from_email": "spam@example.com"
        }
        
        category, confidence = classifier.classify(email)
        
        assert category == "spam"
        assert confidence >= 0.6
    
    def test_classify_empty_email(self, classifier):
        """Test classification of empty email"""
        email = {
            "subject": "",
            "body_text": "",
            "from_email": ""
        }
        
        category, confidence = classifier.classify(email)
        
        assert category == "general"
        assert confidence == 0.3
    
    def test_classify_short_email(self, classifier):
        """Test classification of very short email"""
        email = {
            "subject": "Hi",
            "body_text": "OK",
            "from_email": "test@example.com"
        }
        
        category, confidence = classifier.classify(email)
        
        assert category == "general"
        assert confidence == 0.3
    
    def test_classify_general_email(self, classifier):
        """Test classification of general email"""
        email = {
            "subject": "Hello",
            "body_text": "Just wanted to say hi. How are you doing?",
            "from_email": "friend@example.com"
        }
        
        category, confidence = classifier.classify(email)
        
        # Should default to general if no strong matches
        assert category in ["general", "spam", "newsletter"]  # May match weakly
        assert confidence >= 0.3
    
    def test_check_keywords(self, classifier):
        """Test keyword checking method"""
        text = "Your verification code is 123456"
        keywords = ["verification code", "otp", "two-factor"]
        
        confidence = classifier._check_keywords(text, keywords)
        
        assert 0.0 <= confidence <= 1.0
        assert confidence > 0.0  # Should find matches
    
    def test_check_domain(self, classifier):
        """Test domain checking method"""
        email = "student@university.edu"
        domains = [".edu"]
        
        result = classifier._check_domain(email, domains)
        
        assert result is True
    
    def test_check_domain_no_match(self, classifier):
        """Test domain checking with no match"""
        email = "user@example.com"
        domains = [".edu"]
        
        result = classifier._check_domain(email, domains)
        
        assert result is False
    
    def test_check_regex(self, classifier):
        """Test regex pattern checking"""
        text = "Your order #12345 has been confirmed"
        patterns = [r"ORDER\s*#?\s*\d+"]
        
        result = classifier._check_regex(text, patterns)
        
        assert result is True
    
    def test_check_regex_no_match(self, classifier):
        """Test regex pattern checking with no match"""
        text = "Hello world"
        patterns = [r"ORDER\s*#?\s*\d+"]
        
        result = classifier._check_regex(text, patterns)
        
        assert result is False
    
    def test_high_confidence_multiple_matches(self, classifier):
        """Test high confidence with multiple keyword matches"""
        email = {
            "subject": "Verification code for your account",
            "body_text": "Your OTP is 123456. Please verify your account with this security code.",
            "from_email": "security@example.com"
        }
        
        category, confidence = classifier.classify(email)
        
        assert category == "authentication"
        assert confidence >= 0.8  # High confidence with multiple matches
    
    def test_domain_boost_confidence(self, classifier):
        """Test that domain match boosts confidence"""
        email = {
            "subject": "Course update",
            "body_text": "Your course materials are available.",
            "from_email": "professor@university.edu"
        }
        
        category, confidence = classifier.classify(email)
        
        # Should have higher confidence due to .edu domain
        assert category == "academic"
        assert confidence >= 0.4
    
    def test_regex_pattern_matching(self, classifier):
        """Test regex pattern matching for OTP codes"""
        email = {
            "subject": "Your code",
            "body_text": "Your verification code: 123456",
            "from_email": "noreply@example.com"
        }
        
        category, confidence = classifier.classify(email)
        
        assert category == "authentication"
        assert confidence >= 0.6
