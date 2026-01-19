"""
Base service class for business logic layer.

Provides common functionality for all services including
error handling, logging, and database session management.
"""

import logging
from typing import Optional
from sqlalchemy.orm import Session


class BaseService:
    """
    Base service class with common functionality.
    
    All service classes should inherit from this base class
    to get consistent error handling and logging.
    """
    
    def __init__(self, db: Session):
        """
        Initialize base service.
        
        Args:
            db: Database session
        """
        self.db = db
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def handle_error(self, error: Exception, context: str = "") -> None:
        """
        Centralized error handling.
        
        Logs the error with context and re-raises it.
        
        Args:
            error: Exception to handle
            context: Additional context string
            
        Raises:
            The same exception that was passed in
        """
        context_msg = f" in {context}" if context else ""
        self.logger.error(
            f"Error in {self.__class__.__name__}{context_msg}: {error}",
            exc_info=True
        )
        raise error
    
    def log_info(self, message: str, **kwargs) -> None:
        """
        Log info message with optional context.
        
        Args:
            message: Log message
            **kwargs: Additional context to include in log
        """
        if kwargs:
            context = ", ".join(f"{k}={v}" for k, v in kwargs.items())
            self.logger.info(f"{message} [{context}]")
        else:
            self.logger.info(message)
    
    def log_warning(self, message: str, **kwargs) -> None:
        """
        Log warning message with optional context.
        
        Args:
            message: Log message
            **kwargs: Additional context to include in log
        """
        if kwargs:
            context = ", ".join(f"{k}={v}" for k, v in kwargs.items())
            self.logger.warning(f"{message} [{context}]")
        else:
            self.logger.warning(message)
    
    def log_error(self, message: str, error: Optional[Exception] = None, **kwargs) -> None:
        """
        Log error message with optional exception and context.
        
        Args:
            message: Log message
            error: Optional exception to log
            **kwargs: Additional context to include in log
        """
        if kwargs:
            context = ", ".join(f"{k}={v}" for k, v in kwargs.items())
            message = f"{message} [{context}]"
        
        if error:
            self.logger.error(message, exc_info=True)
        else:
            self.logger.error(message)