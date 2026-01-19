"""
Comprehensive test suite for src/api/exceptions.py.

Tests all custom exceptions, inheritance, and error handling.
"""

import pytest
from fastapi import status

from src.api.exceptions import (
    MailUException,
    EmailNotFoundError,
    AuthenticationError,
    RateLimitError,
    ValidationError,
    APIException,
    NotFoundError
)


class TestMailUException:
    """Test suite for MailUException base class."""
    
    def test_mailu_exception_creation(self):
        """Test MailUException can be created."""
        exc = MailUException("Test error")
        assert str(exc) == "Test error"
        assert isinstance(exc, Exception)
    
    def test_mailu_exception_inheritance(self):
        """Test MailUException inherits from Exception."""
        exc = MailUException("Test")
        assert isinstance(exc, Exception)
    
    def test_mailu_exception_empty_message(self):
        """Test MailUException with empty message."""
        exc = MailUException("")
        assert str(exc) == ""
    
    def test_mailu_exception_no_message(self):
        """Test MailUException without message."""
        exc = MailUException()
        # Should not raise error
        assert exc is not None


class TestEmailNotFoundError:
    """Test suite for EmailNotFoundError."""
    
    def test_email_not_found_error_creation(self):
        """Test EmailNotFoundError can be created."""
        exc = EmailNotFoundError("Email not found")
        assert str(exc) == "Email not found"
        assert isinstance(exc, MailUException)
        assert isinstance(exc, Exception)
    
    def test_email_not_found_error_inheritance(self):
        """Test EmailNotFoundError inherits from MailUException."""
        exc = EmailNotFoundError("Test")
        assert isinstance(exc, MailUException)
        assert isinstance(exc, Exception)
    
    def test_email_not_found_error_custom_message(self):
        """Test EmailNotFoundError with custom message."""
        exc = EmailNotFoundError("Custom error message")
        assert str(exc) == "Custom error message"


class TestAuthenticationError:
    """Test suite for AuthenticationError."""
    
    def test_authentication_error_creation(self):
        """Test AuthenticationError can be created."""
        exc = AuthenticationError("Authentication failed")
        assert str(exc) == "Authentication failed"
        assert isinstance(exc, MailUException)
        assert isinstance(exc, Exception)
    
    def test_authentication_error_inheritance(self):
        """Test AuthenticationError inherits from MailUException."""
        exc = AuthenticationError("Test")
        assert isinstance(exc, MailUException)
        assert isinstance(exc, Exception)
    
    def test_authentication_error_different_messages(self):
        """Test AuthenticationError with different messages."""
        messages = [
            "Invalid token",
            "Token expired",
            "Unauthorized access"
        ]
        for msg in messages:
            exc = AuthenticationError(msg)
            assert str(exc) == msg


class TestRateLimitError:
    """Test suite for RateLimitError."""
    
    def test_rate_limit_error_creation(self):
        """Test RateLimitError can be created."""
        exc = RateLimitError("Rate limit exceeded")
        assert str(exc) == "Rate limit exceeded"
        assert isinstance(exc, MailUException)
        assert isinstance(exc, Exception)
    
    def test_rate_limit_error_inheritance(self):
        """Test RateLimitError inherits from MailUException."""
        exc = RateLimitError("Test")
        assert isinstance(exc, MailUException)
        assert isinstance(exc, Exception)
    
    def test_rate_limit_error_with_details(self):
        """Test RateLimitError with detailed message."""
        exc = RateLimitError("Rate limit exceeded: 100 requests per minute")
        assert "100 requests per minute" in str(exc)


class TestValidationError:
    """Test suite for ValidationError."""
    
    def test_validation_error_creation(self):
        """Test ValidationError can be created."""
        exc = ValidationError("Validation failed")
        assert str(exc) == "Validation failed"
        assert isinstance(exc, MailUException)
        assert isinstance(exc, Exception)
    
    def test_validation_error_inheritance(self):
        """Test ValidationError inherits from MailUException."""
        exc = ValidationError("Test")
        assert isinstance(exc, MailUException)
        assert isinstance(exc, Exception)
    
    def test_validation_error_field_specific(self):
        """Test ValidationError with field-specific message."""
        exc = ValidationError("Field 'email' is required")
        assert "email" in str(exc)


class TestAPIException:
    """Test suite for APIException (FastAPI-compatible)."""
    
    def test_api_exception_creation(self):
        """Test APIException can be created."""
        exc = APIException(status_code=400, detail="Bad request")
        assert exc.status_code == 400
        assert exc.detail == "Bad request"
        assert isinstance(exc, Exception)
    
    def test_api_exception_inherits_from_httpexception(self):
        """Test APIException inherits from HTTPException."""
        from fastapi import HTTPException
        exc = APIException(status_code=400, detail="Test")
        assert isinstance(exc, HTTPException)
    
    def test_api_exception_different_status_codes(self):
        """Test APIException with different status codes."""
        status_codes = [400, 401, 403, 404, 500]
        for code in status_codes:
            exc = APIException(status_code=code, detail=f"Error {code}")
            assert exc.status_code == code
    
    def test_api_exception_with_headers(self):
        """Test APIException with custom headers."""
        headers = {"X-Custom-Header": "value"}
        exc = APIException(status_code=400, detail="Test", headers=headers)
        assert exc.headers == headers
    
    def test_api_exception_no_headers(self):
        """Test APIException without headers."""
        exc = APIException(status_code=400, detail="Test")
        assert exc.headers is None or exc.headers == {}
    
    def test_api_exception_empty_detail(self):
        """Test APIException with empty detail."""
        exc = APIException(status_code=400, detail="")
        assert exc.detail == ""


class TestNotFoundError:
    """Test suite for NotFoundError."""
    
    def test_not_found_error_creation(self):
        """Test NotFoundError can be created."""
        exc = NotFoundError(resource="Email", identifier="123")
        assert exc.status_code == status.HTTP_404_NOT_FOUND
        assert "Email" in exc.detail
        assert "123" in exc.detail
        assert isinstance(exc, APIException)
    
    def test_not_found_error_inheritance(self):
        """Test NotFoundError inherits from APIException."""
        exc = NotFoundError(resource="Test", identifier="id")
        assert isinstance(exc, APIException)
        from fastapi import HTTPException
        assert isinstance(exc, HTTPException)
    
    def test_not_found_error_different_resources(self):
        """Test NotFoundError with different resources."""
        resources = ["Email", "User", "Category", "Thread"]
        for resource in resources:
            exc = NotFoundError(resource=resource, identifier="123")
            assert resource in exc.detail
            assert exc.status_code == 404
    
    def test_not_found_error_different_identifiers(self):
        """Test NotFoundError with different identifiers."""
        identifiers = ["123", "abc", "test-id", "uuid-here"]
        for identifier in identifiers:
            exc = NotFoundError(resource="Email", identifier=identifier)
            assert identifier in exc.detail
    
    def test_not_found_error_special_characters_in_identifier(self):
        """Test NotFoundError with special characters in identifier."""
        special_ids = ["test@123", "id-with-dashes", "id_with_underscores"]
        for identifier in special_ids:
            exc = NotFoundError(resource="Email", identifier=identifier)
            assert identifier in exc.detail


class TestExceptionHierarchy:
    """Test suite for exception hierarchy and relationships."""
    
    def test_exception_hierarchy(self):
        """Test exception inheritance hierarchy."""
        # MailUException subclasses
        email_exc = EmailNotFoundError("Test")
        auth_exc = AuthenticationError("Test")
        rate_exc = RateLimitError("Test")
        val_exc = ValidationError("Test")
        
        # All should inherit from MailUException
        assert isinstance(email_exc, MailUException)
        assert isinstance(auth_exc, MailUException)
        assert isinstance(rate_exc, MailUException)
        assert isinstance(val_exc, MailUException)
        
        # All should inherit from Exception
        assert isinstance(email_exc, Exception)
        assert isinstance(auth_exc, Exception)
        assert isinstance(rate_exc, Exception)
        assert isinstance(val_exc, Exception)
    
    def test_api_exception_hierarchy(self):
        """Test APIException hierarchy."""
        api_exc = APIException(status_code=400, detail="Test")
        not_found_exc = NotFoundError(resource="Test", identifier="id")
        
        # APIException should inherit from HTTPException
        from fastapi import HTTPException
        assert isinstance(api_exc, HTTPException)
        assert isinstance(not_found_exc, HTTPException)
        
        # NotFoundError should inherit from APIException
        assert isinstance(not_found_exc, APIException)


class TestExceptionMessages:
    """Test suite for exception message handling."""
    
    def test_exception_messages_unicode(self):
        """Test exceptions handle unicode messages."""
        unicode_msg = "错误消息: 测试"
        exc = MailUException(unicode_msg)
        assert str(exc) == unicode_msg
    
    def test_exception_messages_long(self):
        """Test exceptions handle long messages."""
        long_msg = "A" * 1000
        exc = MailUException(long_msg)
        assert len(str(exc)) == 1000
    
    def test_exception_messages_special_characters(self):
        """Test exceptions handle special characters."""
        special_msg = "Error: @#$%^&*()[]{}|\\:;\"'<>?,./"
        exc = MailUException(special_msg)
        assert str(exc) == special_msg
    
    def test_exception_messages_newlines(self):
        """Test exceptions handle newlines in messages."""
        multiline_msg = "Line 1\nLine 2\nLine 3"
        exc = MailUException(multiline_msg)
        assert "\n" in str(exc)


class TestExceptionRaising:
    """Test suite for exception raising behavior."""
    
    def test_exception_can_be_raised(self):
        """Test exceptions can be raised."""
        with pytest.raises(EmailNotFoundError) as exc_info:
            raise EmailNotFoundError("Email not found")
        assert str(exc_info.value) == "Email not found"
    
    def test_exception_can_be_caught(self):
        """Test exceptions can be caught."""
        try:
            raise AuthenticationError("Auth failed")
        except MailUException as e:
            assert str(e) == "Auth failed"
        except Exception:
            pytest.fail("Should have caught MailUException")
    
    def test_exception_can_be_caught_by_base(self):
        """Test specific exceptions can be caught by base class."""
        try:
            raise RateLimitError("Rate limit")
        except MailUException as e:
            assert isinstance(e, RateLimitError)
            assert str(e) == "Rate limit"
