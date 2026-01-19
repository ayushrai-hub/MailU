"""
Custom exceptions for API error handling.
"""

from fastapi import HTTPException, status


class MailUException(Exception):
    """Base exception for MailU."""
    pass


class EmailNotFoundError(MailUException):
    """Email not found error."""
    pass


class AuthenticationError(MailUException):
    """Authentication error."""
    pass


class RateLimitError(MailUException):
    """Rate limit exceeded."""
    pass


class ValidationError(MailUException):
    """Request validation error."""
    pass


# FastAPI-compatible exceptions (for backward compatibility)
class APIException(HTTPException):
    """Base API exception (FastAPI-compatible)."""
    
    def __init__(self, status_code: int, detail: str, headers: dict = None):
        super().__init__(status_code=status_code, detail=detail, headers=headers)


class NotFoundError(APIException):
    """Resource not found exception."""
    
    def __init__(self, resource: str, identifier: str):
        detail = f"{resource} with id '{identifier}' not found"
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)