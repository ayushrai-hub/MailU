"""
Error Handling Utilities
Provides user-friendly error messages and comprehensive error handling patterns.
"""

import logging
import traceback
from typing import Optional, Dict, Any
from functools import wraps

logger = logging.getLogger(__name__)


class MailUError(Exception):
    """Base exception for MailU application errors."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        """
        Initialize MailU error.
        
        Args:
            message: User-friendly error message
            details: Optional dictionary with additional error details
        """
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class AuthenticationError(MailUError):
    """Authentication-related errors."""
    pass


class DatabaseError(MailUError):
    """Database operation errors."""
    pass


class APIError(MailUError):
    """External API call errors."""
    pass


class ValidationError(MailUError):
    """Data validation errors."""
    pass


def handle_exceptions(
    log_error: bool = True,
    return_none: bool = False,
    default_return: Any = None,
    reraise: bool = False
):
    """
    Decorator for comprehensive error handling.
    
    Args:
        log_error: If True, log errors with full traceback
        return_none: If True, return None on error; if False, raise exception
        default_return: Default value to return on error (if return_none is True)
        reraise: If True, re-raise the exception after logging
        
    Returns:
        Decorated function
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except MailUError as e:
                # User-defined errors - log and handle gracefully
                if log_error:
                    logger.error(f"{func.__name__}: {e.message}", extra={"details": e.details})
                if reraise:
                    raise
                return default_return if return_none else None
            except Exception as e:
                # Unexpected errors - log with full traceback
                error_msg = f"Unexpected error in {func.__name__}: {str(e)}"
                if log_error:
                    logger.error(
                        error_msg,
                        exc_info=True,
                        extra={"function": func.__name__, "args": str(args)[:200], "kwargs": str(kwargs)[:200]}
                    )
                if reraise:
                    raise
                return default_return if return_none else None
        return wrapper
    return decorator


def safe_execute(
    func,
    *args,
    log_error: bool = True,
    default_return: Any = None,
    error_message: Optional[str] = None,
    **kwargs
) -> Any:
    """
    Safely execute a function with error handling.
    
    Args:
        func: Function to execute
        *args: Positional arguments for function
        log_error: If True, log errors
        default_return: Value to return on error
        error_message: Custom error message for logging
        **kwargs: Keyword arguments for function
        
    Returns:
        Function result or default_return on error
    """
    try:
        return func(*args, **kwargs)
    except MailUError as e:
        if log_error:
            logger.error(error_message or f"Error executing {func.__name__}: {e.message}")
        return default_return
    except Exception as e:
        if log_error:
            msg = error_message or f"Unexpected error executing {func.__name__}: {str(e)}"
            logger.error(msg, exc_info=True)
        return default_return


def format_error_message(exception: Exception, context: Optional[str] = None) -> str:
    """
    Format exception into user-friendly error message.
    
    Args:
        exception: Exception object
        context: Optional context string (e.g., "while fetching emails")
        
    Returns:
        User-friendly error message
    """
    context_str = f" {context}" if context else ""
    
    # Handle custom exceptions
    if isinstance(exception, MailUError):
        return f"{exception.message}{context_str}"
    
    # Map common exceptions to user-friendly messages
    error_mapping = {
        FileNotFoundError: "File not found. Please check the file path and try again.",
        PermissionError: "Permission denied. Please check file permissions.",
        ConnectionError: "Connection failed. Please check your internet connection and try again.",
        TimeoutError: "Operation timed out. Please try again later.",
        ValueError: "Invalid input. Please check your data and try again.",
        KeyError: "Required data missing. Please check your configuration.",
    }
    
    error_type = type(exception)
    if error_type in error_mapping:
        return f"{error_mapping[error_type]}{context_str}"
    
    # Generic fallback
    error_msg = str(exception) or "An unexpected error occurred"
    if "credentials" in error_msg.lower() or "auth" in error_msg.lower():
        return f"Authentication error{context_str}. Please check your credentials and try again."
    elif "database" in error_msg.lower() or "sql" in error_msg.lower():
        return f"Database error{context_str}. Please try again later or contact support."
    elif "api" in error_msg.lower() or "http" in error_msg.lower():
        return f"API error{context_str}. The service may be temporarily unavailable. Please try again later."
    
    return f"An error occurred{context_str}. {error_msg}"
