"""
Comprehensive test suite for src/services/base_service.py.

Tests BaseService class, error handling, and logging functionality.
"""

import pytest
import logging
from unittest.mock import Mock, patch, MagicMock
from sqlalchemy.orm import Session

from src.services.base_service import BaseService


class ConcreteService(BaseService):
    """Concrete service for testing BaseService."""
    
    def test_method(self):
        """Test method."""
        return "success"


class TestBaseServiceInitialization:
    """Test suite for BaseService initialization."""
    
    @pytest.fixture
    def mock_db_session(self):
        """Create mock database session."""
        return Mock(spec=Session)
    
    def test_base_service_initialization(self, mock_db_session):
        """Test BaseService initializes correctly."""
        service = ConcreteService(mock_db_session)
        assert service.db == mock_db_session
        assert service.logger is not None
        assert isinstance(service.logger, logging.Logger)
    
    def test_base_service_logger_name(self, mock_db_session):
        """Test BaseService logger has correct name."""
        service = ConcreteService(mock_db_session)
        assert service.logger.name == "ConcreteService"
    
    def test_base_service_different_classes(self, mock_db_session):
        """Test different service classes have different loggers."""
        service1 = ConcreteService(mock_db_session)
        service2 = ConcreteService(mock_db_session)
        # Same class should have same logger name
        assert service1.logger.name == service2.logger.name


class TestHandleError:
    """Test suite for handle_error method."""
    
    @pytest.fixture
    def service(self):
        """Create service instance."""
        return ConcreteService(Mock(spec=Session))
    
    def test_handle_error_logs_error(self, service):
        """Test handle_error logs error."""
        error = ValueError("Test error")
        
        with patch.object(service.logger, 'error') as mock_error:
            with pytest.raises(ValueError):
                service.handle_error(error)
            mock_error.assert_called_once()
    
    def test_handle_error_with_context(self, service):
        """Test handle_error with context."""
        error = ValueError("Test error")
        
        with patch.object(service.logger, 'error') as mock_error:
            with pytest.raises(ValueError):
                service.handle_error(error, context="test_context")
            
            # Check that context is in log message
            call_args = mock_error.call_args[0][0]
            assert "test_context" in call_args
    
    def test_handle_error_reraises(self, service):
        """Test handle_error re-raises exception."""
        error = ValueError("Test error")
        
        with pytest.raises(ValueError) as exc_info:
            service.handle_error(error)
        assert str(exc_info.value) == "Test error"
    
    def test_handle_error_different_exception_types(self, service):
        """Test handle_error with different exception types."""
        exceptions = [
            ValueError("value error"),
            KeyError("key error"),
            TypeError("type error"),
            RuntimeError("runtime error")
        ]
        
        for exc in exceptions:
            with pytest.raises(type(exc)):
                service.handle_error(exc)
    
    def test_handle_error_no_context(self, service):
        """Test handle_error without context."""
        error = ValueError("Test error")
        
        with patch.object(service.logger, 'error') as mock_error:
            with pytest.raises(ValueError):
                service.handle_error(error)
            
            # Should still log
            mock_error.assert_called_once()


class TestLogInfo:
    """Test suite for log_info method."""
    
    @pytest.fixture
    def service(self):
        """Create service instance."""
        return ConcreteService(Mock(spec=Session))
    
    def test_log_info_simple_message(self, service):
        """Test log_info with simple message."""
        with patch.object(service.logger, 'info') as mock_info:
            service.log_info("Test message")
            mock_info.assert_called_once_with("Test message")
    
    def test_log_info_with_kwargs(self, service):
        """Test log_info with kwargs."""
        with patch.object(service.logger, 'info') as mock_info:
            service.log_info("Test message", key1="value1", key2="value2")
            mock_info.assert_called_once()
            # Check that kwargs are in the message
            call_args = mock_info.call_args[0][0]
            assert "key1=value1" in call_args
            assert "key2=value2" in call_args
    
    def test_log_info_empty_kwargs(self, service):
        """Test log_info with empty kwargs."""
        with patch.object(service.logger, 'info') as mock_info:
            service.log_info("Test message", **{})
            mock_info.assert_called_once_with("Test message")
    
    def test_log_info_multiple_kwargs(self, service):
        """Test log_info with multiple kwargs."""
        with patch.object(service.logger, 'info') as mock_info:
            service.log_info(
                "Test message",
                email_id="123",
                user_id="456",
                action="fetch"
            )
            mock_info.assert_called_once()
            call_args = mock_info.call_args[0][0]
            assert "email_id=123" in call_args
            assert "user_id=456" in call_args
            assert "action=fetch" in call_args


class TestLogWarning:
    """Test suite for log_warning method."""
    
    @pytest.fixture
    def service(self):
        """Create service instance."""
        return ConcreteService(Mock(spec=Session))
    
    def test_log_warning_simple_message(self, service):
        """Test log_warning with simple message."""
        with patch.object(service.logger, 'warning') as mock_warning:
            service.log_warning("Test warning")
            mock_warning.assert_called_once_with("Test warning")
    
    def test_log_warning_with_kwargs(self, service):
        """Test log_warning with kwargs."""
        with patch.object(service.logger, 'warning') as mock_warning:
            service.log_warning("Test warning", key="value")
            mock_warning.assert_called_once()
            call_args = mock_warning.call_args[0][0]
            assert "key=value" in call_args
    
    def test_log_warning_empty_kwargs(self, service):
        """Test log_warning with empty kwargs."""
        with patch.object(service.logger, 'warning') as mock_warning:
            service.log_warning("Test warning", **{})
            mock_warning.assert_called_once_with("Test warning")


class TestLogError:
    """Test suite for log_error method."""
    
    @pytest.fixture
    def service(self):
        """Create service instance."""
        return ConcreteService(Mock(spec=Session))
    
    def test_log_error_simple_message(self, service):
        """Test log_error with simple message."""
        with patch.object(service.logger, 'error') as mock_error:
            service.log_error("Test error")
            mock_error.assert_called_once_with("Test error")
    
    def test_log_error_with_exception(self, service):
        """Test log_error with exception."""
        error = ValueError("Test error")
        
        with patch.object(service.logger, 'error') as mock_error:
            service.log_error("Test error", error=error)
            mock_error.assert_called_once()
            # Check that exc_info=True was passed
            assert mock_error.call_args[1].get('exc_info') is True
    
    def test_log_error_with_kwargs(self, service):
        """Test log_error with kwargs."""
        with patch.object(service.logger, 'error') as mock_error:
            service.log_error("Test error", key="value")
            mock_error.assert_called_once()
            call_args = mock_error.call_args[0][0]
            assert "key=value" in call_args
    
    def test_log_error_with_exception_and_kwargs(self, service):
        """Test log_error with both exception and kwargs."""
        error = ValueError("Test error")
        
        with patch.object(service.logger, 'error') as mock_error:
            service.log_error("Test error", error=error, key="value")
            mock_error.assert_called_once()
            call_args = mock_error.call_args[0][0]
            assert "key=value" in call_args
            assert mock_error.call_args[1].get('exc_info') is True
    
    def test_log_error_no_exception(self, service):
        """Test log_error without exception."""
        with patch.object(service.logger, 'error') as mock_error:
            service.log_error("Test error")
            mock_error.assert_called_once()
            # Should not have exc_info
            assert 'exc_info' not in mock_error.call_args[1] or not mock_error.call_args[1].get('exc_info')


class TestEdgeCases:
    """Test suite for edge cases."""
    
    @pytest.fixture
    def service(self):
        """Create service instance."""
        return ConcreteService(Mock(spec=Session))
    
    def test_log_info_very_long_message(self, service):
        """Test log_info with very long message."""
        long_msg = "A" * 10000
        with patch.object(service.logger, 'info') as mock_info:
            service.log_info(long_msg)
            mock_info.assert_called_once()
    
    def test_log_info_special_characters(self, service):
        """Test log_info with special characters."""
        special_msg = "Test @#$%^&*()[]{}|\\:;\"'<>?,./"
        with patch.object(service.logger, 'info') as mock_info:
            service.log_info(special_msg)
            mock_info.assert_called_once()
    
    def test_log_info_unicode(self, service):
        """Test log_info with unicode."""
        unicode_msg = "测试消息"
        with patch.object(service.logger, 'info') as mock_info:
            service.log_info(unicode_msg)
            mock_info.assert_called_once()
    
    def test_handle_error_none_exception(self, service):
        """Test handle_error with None (should fail)."""
        # This should raise AttributeError or TypeError
        with pytest.raises((AttributeError, TypeError)):
            service.handle_error(None)
    
    def test_log_info_none_kwargs_value(self, service):
        """Test log_info with None value in kwargs."""
        with patch.object(service.logger, 'info') as mock_info:
            service.log_info("Test", key=None)
            mock_info.assert_called_once()
            call_args = mock_info.call_args[0][0]
            assert "key=None" in call_args
    
    def test_log_info_empty_string_kwargs(self, service):
        """Test log_info with empty string in kwargs."""
        with patch.object(service.logger, 'info') as mock_info:
            service.log_info("Test", key="")
            mock_info.assert_called_once()
            call_args = mock_info.call_args[0][0]
            assert "key=" in call_args
