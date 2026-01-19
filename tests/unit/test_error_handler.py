"""
Comprehensive test suite for src/utils/error_handler.py.

Tests error handling utilities, decorators, and exception classes.
"""

import pytest
import logging
from unittest.mock import patch, MagicMock

from src.utils.error_handler import (
    MailUError,
    AuthenticationError,
    DatabaseError,
    APIError,
    ValidationError,
    handle_exceptions,
    safe_execute,
    format_error_message
)


class TestMailUError:
    """Test suite for MailUError exception."""
    
    def test_mailu_error_creation(self):
        """Test MailUError can be created."""
        exc = MailUError("Test error")
        assert exc.message == "Test error"
        assert exc.details == {}
        assert str(exc) == "Test error"
    
    def test_mailu_error_with_details(self):
        """Test MailUError with details."""
        details = {"code": 123, "field": "email"}
        exc = MailUError("Test error", details=details)
        assert exc.message == "Test error"
        assert exc.details == details
    
    def test_mailu_error_no_details(self):
        """Test MailUError without details."""
        exc = MailUError("Test error")
        assert exc.details == {}
    
    def test_mailu_error_none_details(self):
        """Test MailUError with None details."""
        exc = MailUError("Test error", details=None)
        assert exc.details == {}
    
    def test_mailu_error_inheritance(self):
        """Test MailUError inherits from Exception."""
        exc = MailUError("Test")
        assert isinstance(exc, Exception)


class TestCustomExceptions:
    """Test suite for custom exception classes."""
    
    def test_authentication_error(self):
        """Test AuthenticationError."""
        exc = AuthenticationError("Auth failed")
        assert isinstance(exc, MailUError)
        assert exc.message == "Auth failed"
    
    def test_database_error(self):
        """Test DatabaseError."""
        exc = DatabaseError("DB error", details={"table": "emails"})
        assert isinstance(exc, MailUError)
        assert exc.message == "DB error"
        assert exc.details["table"] == "emails"
    
    def test_api_error(self):
        """Test APIError."""
        exc = APIError("API error")
        assert isinstance(exc, MailUError)
        assert exc.message == "API error"
    
    def test_validation_error(self):
        """Test ValidationError."""
        exc = ValidationError("Validation failed")
        assert isinstance(exc, MailUError)
        assert exc.message == "Validation failed"


class TestHandleExceptions:
    """Test suite for handle_exceptions decorator."""
    
    def test_handle_exceptions_success(self):
        """Test handle_exceptions with successful function."""
        @handle_exceptions()
        def test_func():
            return "success"
        
        result = test_func()
        assert result == "success"
    
    def test_handle_exceptions_mailu_error_logs(self):
        """Test handle_exceptions logs MailUError."""
        @handle_exceptions(log_error=True)
        def test_func():
            raise MailUError("Test error")
        
        with patch('src.utils.error_handler.logger') as mock_logger:
            result = test_func()
            assert result is None
            mock_logger.error.assert_called_once()
    
    def test_handle_exceptions_mailu_error_no_log(self):
        """Test handle_exceptions doesn't log when log_error=False."""
        @handle_exceptions(log_error=False)
        def test_func():
            raise MailUError("Test error")
        
        with patch('src.utils.error_handler.logger') as mock_logger:
            result = test_func()
            assert result is None
            mock_logger.error.assert_not_called()
    
    def test_handle_exceptions_return_none(self):
        """Test handle_exceptions returns None on error."""
        @handle_exceptions(return_none=True)
        def test_func():
            raise MailUError("Test error")
        
        result = test_func()
        assert result is None
    
    def test_handle_exceptions_default_return(self):
        """Test handle_exceptions returns default value."""
        @handle_exceptions(return_none=True, default_return="default")
        def test_func():
            raise MailUError("Test error")
        
        result = test_func()
        assert result == "default"
    
    def test_handle_exceptions_reraise(self):
        """Test handle_exceptions re-raises exception."""
        @handle_exceptions(reraise=True)
        def test_func():
            raise MailUError("Test error")
        
        with pytest.raises(MailUError) as exc_info:
            test_func()
        assert str(exc_info.value) == "Test error"
    
    def test_handle_exceptions_unexpected_error(self):
        """Test handle_exceptions handles unexpected errors."""
        @handle_exceptions()
        def test_func():
            raise ValueError("Unexpected error")
        
        with patch('src.utils.error_handler.logger') as mock_logger:
            result = test_func()
            assert result is None
            mock_logger.error.assert_called_once()
    
    def test_handle_exceptions_unexpected_error_reraise(self):
        """Test handle_exceptions re-raises unexpected errors."""
        @handle_exceptions(reraise=True, log_error=False)
        def test_func():
            raise ValueError("Unexpected error")
        
        with pytest.raises(ValueError):
            test_func()
    
    def test_handle_exceptions_preserves_function_metadata(self):
        """Test handle_exceptions preserves function metadata."""
        @handle_exceptions()
        def test_func():
            """Test function docstring."""
            return "test"
        
        assert test_func.__name__ == "test_func"
        assert "Test function docstring" in test_func.__doc__


class TestSafeExecute:
    """Test suite for safe_execute function."""
    
    def test_safe_execute_success(self):
        """Test safe_execute with successful function."""
        def test_func(x, y):
            return x + y
        
        result = safe_execute(test_func, 1, 2)
        assert result == 3
    
    def test_safe_execute_mailu_error(self):
        """Test safe_execute with MailUError."""
        def test_func():
            raise MailUError("Test error")
        
        with patch('src.utils.error_handler.logger') as mock_logger:
            result = safe_execute(test_func, default_return="default")
            assert result == "default"
            mock_logger.error.assert_called_once()
    
    def test_safe_execute_unexpected_error(self):
        """Test safe_execute with unexpected error."""
        def test_func():
            raise ValueError("Unexpected")
        
        with patch('src.utils.error_handler.logger') as mock_logger:
            result = safe_execute(test_func, default_return="default")
            assert result == "default"
            mock_logger.error.assert_called_once()
    
    def test_safe_execute_no_log(self):
        """Test safe_execute doesn't log when log_error=False."""
        def test_func():
            raise MailUError("Test error")
        
        with patch('src.utils.error_handler.logger') as mock_logger:
            result = safe_execute(test_func, log_error=False, default_return="default")
            assert result == "default"
            mock_logger.error.assert_not_called()
    
    def test_safe_execute_custom_error_message(self):
        """Test safe_execute with custom error message."""
        def test_func():
            raise MailUError("Test error")
        
        with patch('src.utils.error_handler.logger') as mock_logger:
            result = safe_execute(
                test_func,
                error_message="Custom error",
                default_return="default"
            )
            assert result == "default"
            # Check that custom message was used
            call_args = mock_logger.error.call_args[0][0]
            assert "Custom error" in call_args
    
    def test_safe_execute_with_args_kwargs(self):
        """Test safe_execute passes args and kwargs correctly."""
        def test_func(x, y, z=0):
            return x + y + z
        
        result = safe_execute(test_func, 1, 2, z=3)
        assert result == 6
    
    def test_safe_execute_none_default(self):
        """Test safe_execute returns None by default."""
        def test_func():
            raise MailUError("Test error")
        
        result = safe_execute(test_func)
        assert result is None


class TestFormatErrorMessage:
    """Test suite for format_error_message function."""
    
    def test_format_error_message_mailu_error(self):
        """Test format_error_message with MailUError."""
        exc = MailUError("Test error")
        msg = format_error_message(exc)
        assert msg == "Test error"
    
    def test_format_error_message_with_context(self):
        """Test format_error_message with context."""
        exc = MailUError("Test error")
        msg = format_error_message(exc, context="while fetching emails")
        assert msg == "Test error while fetching emails"
    
    def test_format_error_message_file_not_found(self):
        """Test format_error_message with FileNotFoundError."""
        exc = FileNotFoundError("file.txt")
        msg = format_error_message(exc)
        assert "File not found" in msg
    
    def test_format_error_message_permission_error(self):
        """Test format_error_message with PermissionError."""
        exc = PermissionError("access denied")
        msg = format_error_message(exc)
        assert "Permission denied" in msg
    
    def test_format_error_message_connection_error(self):
        """Test format_error_message with ConnectionError."""
        exc = ConnectionError("connection failed")
        msg = format_error_message(exc)
        assert "Connection failed" in msg
    
    def test_format_error_message_timeout_error(self):
        """Test format_error_message with TimeoutError."""
        exc = TimeoutError("timeout")
        msg = format_error_message(exc)
        assert "timed out" in msg
    
    def test_format_error_message_value_error(self):
        """Test format_error_message with ValueError."""
        exc = ValueError("invalid value")
        msg = format_error_message(exc)
        assert "Invalid input" in msg
    
    def test_format_error_message_key_error(self):
        """Test format_error_message with KeyError."""
        exc = KeyError("missing_key")
        msg = format_error_message(exc)
        assert "Required data missing" in msg
    
    def test_format_error_message_generic_exception(self):
        """Test format_error_message with generic exception."""
        exc = Exception("generic error")
        msg = format_error_message(exc)
        assert "An error occurred" in msg or "generic error" in msg
    
    def test_format_error_message_credentials_in_message(self):
        """Test format_error_message detects credentials in message."""
        exc = Exception("invalid credentials")
        msg = format_error_message(exc)
        assert "Authentication error" in msg
    
    def test_format_error_message_database_in_message(self):
        """Test format_error_message detects database in message."""
        exc = Exception("database connection failed")
        msg = format_error_message(exc)
        assert "Database error" in msg
    
    def test_format_error_message_api_in_message(self):
        """Test format_error_message detects API in message."""
        exc = Exception("API request failed")
        msg = format_error_message(exc)
        assert "API error" in msg
    
    def test_format_error_message_empty_exception(self):
        """Test format_error_message with empty exception message."""
        exc = Exception("")
        msg = format_error_message(exc)
        assert "An unexpected error occurred" in msg or len(msg) > 0
    
    def test_format_error_message_no_context(self):
        """Test format_error_message without context."""
        exc = MailUError("Test error")
        msg = format_error_message(exc, context=None)
        assert msg == "Test error"


class TestEdgeCases:
    """Test suite for edge cases."""
    
    def test_handle_exceptions_with_args_kwargs(self):
        """Test handle_exceptions with function that takes args/kwargs."""
        @handle_exceptions()
        def test_func(x, y, z=0):
            return x + y + z
        
        result = test_func(1, 2, z=3)
        assert result == 6
    
    def test_handle_exceptions_nested_errors(self):
        """Test handle_exceptions with nested errors."""
        @handle_exceptions()
        def test_func():
            try:
                raise ValueError("inner")
            except ValueError:
                raise MailUError("outer")
        
        result = test_func()
        assert result is None
    
    def test_safe_execute_with_lambda(self):
        """Test safe_execute with lambda function."""
        result = safe_execute(lambda x: x * 2, 5)
        assert result == 10
    
    def test_format_error_message_unicode(self):
        """Test format_error_message with unicode."""
        exc = MailUError("错误消息")
        msg = format_error_message(exc)
        assert "错误消息" in msg
    
    def test_format_error_message_very_long_message(self):
        """Test format_error_message with very long message."""
        long_msg = "A" * 1000
        exc = Exception(long_msg)
        msg = format_error_message(exc)
        assert len(msg) > 0
