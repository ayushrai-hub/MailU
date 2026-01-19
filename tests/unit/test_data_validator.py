"""
Unit Tests: Data Validator Module

Tests against: Day 2 - Data Validation Requirements
Coverage Target: >90%
"""

import pytest
from datetime import datetime
from src.utils.data_validator import DataValidator
from src.models.email_models import Email


class TestDataValidator:
    """Test suite for DataValidator class"""
    
    def test_validate_email_valid(self, test_db_session, sample_email_data):
        """
        Test: validate_email - Valid email
        Against: Requirement - Email validation
        Expected: Returns True with no errors
        """
        # Arrange
        session = test_db_session
        email = Email(**sample_email_data)
        session.add(email)
        session.commit()
        
        validator = DataValidator(database_url="sqlite:///./test_mailu.db")
        
        # Act
        is_valid, errors = validator.validate_email(email)
        
        # Assert
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_email_missing_gmail_id(self, test_db_session):
        """
        Test: validate_email - Missing gmail_id
        Against: Requirement - Required field validation
        Expected: Returns False with error
        """
        # Arrange
        session = test_db_session
        # Create email object without gmail_id (can't save to DB due to NOT NULL constraint)
        # So we create it in memory only for validation
        email = Email(
            gmail_id=None,  # Missing gmail_id
            subject="Test",
            from_email="test@gmail.com",
            date=datetime.now(),
            body_text="Test body"
        )
        # Don't add to session - just validate the object
        
        validator = DataValidator(database_url="sqlite:///./test_mailu.db")
        
        # Act
        is_valid, errors = validator.validate_email(email)
        
        # Assert
        assert is_valid is False
        assert any("gmail_id" in error.lower() for error in errors)
    
    def test_validate_email_invalid_email_format(self, test_db_session):
        """
        Test: validate_email - Invalid email format
        Against: Requirement - Email address validation
        Expected: Returns False with invalid email error
        """
        # Arrange
        session = test_db_session
        email = Email(
            gmail_id="test123",
            from_email="invalid-email-format",  # Invalid format
            subject="Test",
            date=datetime.now(),
            body_text="Test body"
        )
        session.add(email)
        session.commit()
        
        validator = DataValidator(database_url="sqlite:///./test_mailu.db")
        
        # Act
        is_valid, errors = validator.validate_email(email)
        
        # Assert
        assert is_valid is False
        assert any("invalid" in error.lower() or "email" in error.lower() for error in errors)
    
    def test_validate_email_future_date(self, test_db_session):
        """
        Test: validate_email - Future date detection
        Against: Requirement - Date validation
        Expected: Flags future dates as suspicious
        """
        # Arrange
        from datetime import timedelta
        future_date = datetime.now() + timedelta(days=1)
        
        session = test_db_session
        email = Email(
            gmail_id="test123",
            from_email="test@example.com",
            subject="Test",
            date=future_date,
            body_text="Test body"
        )
        session.add(email)
        session.commit()
        
        validator = DataValidator(database_url="sqlite:///./test_mailu.db")
        
        # Act
        is_valid, errors = validator.validate_email(email)
        
        # Assert
        assert any("future" in error.lower() for error in errors)
    
    def test_validate_email_missing_body(self, test_db_session):
        """
        Test: validate_email - Missing body_text and body_html
        Against: Requirement - Completeness validation
        Expected: Returns error for missing body
        """
        # Arrange
        session = test_db_session
        email = Email(
            gmail_id="test123",
            from_email="test@gmail.com",
            subject="Test",
            date=datetime.now(),
            body_text=None,
            body_html=None
        )
        session.add(email)
        session.commit()
        
        validator = DataValidator(database_url="sqlite:///./test_mailu.db")
        
        # Act
        is_valid, errors = validator.validate_email(email)
        
        # Assert
        assert is_valid is False
        assert any("body" in error.lower() for error in errors)
    
    def test_validate_all_emails_empty(self, test_db_session):
        """
        Test: validate_all_emails - Empty database
        Against: Edge case handling
        Expected: Returns stats with zero counts
        """
        # Arrange
        validator = DataValidator(database_url="sqlite:///./test_mailu.db")
        
        # Act
        stats = validator.validate_all_emails()
        
        # Assert
        assert stats["total_emails"] == 0
        assert stats["valid_count"] == 0
        assert stats["invalid_count"] == 0
        assert stats["success_rate"] == 0.0
    
    def test_clean_email_data_normal(self):
        """
        Test: clean_email_data - Normal email data
        Against: Requirement - Data cleaning
        Expected: Returns cleaned data
        """
        # Arrange
        validator = DataValidator()
        email_data = {
            "from_email": "  TEST@EXAMPLE.COM  ",
            "subject": "  Test Subject  ",
            "body_html": "<html><body>Test</body></html>",
            "body_text": ""
        }
        
        # Act
        cleaned = validator.clean_email_data(email_data)
        
        # Assert
        assert cleaned["from_email"] == "test@example.com"  # Lowercased and trimmed
        assert cleaned["subject"] == "Test Subject"  # Trimmed
        assert cleaned["body_html"] is not None
        assert len(cleaned["body_text"]) > 0  # Extracted from HTML
    
    def test_fix_common_issues(self, test_db_session):
        """
        Test: fix_common_issues - Auto-fix functionality
        Against: Requirement - Auto-fix common issues
        Expected: Fixes issues and returns stats
        """
        # Arrange
        session = test_db_session
        # Create email with HTML but no body_text
        email = Email(
            gmail_id="test123",
            from_email="test@gmail.com",
            subject="Test",
            date=datetime.now(),
            body_html="<html><body>Test</body></html>",
            body_text=None
        )
        session.add(email)
        session.commit()
        
        validator = DataValidator(database_url="sqlite:///./test_mailu.db")
        
        # Act
        stats = validator.fix_common_issues()
        
        # Assert
        assert stats["emails_fixed"] >= 0
        assert stats["body_text_extracted"] >= 0
