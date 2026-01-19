"""
Input Sanitization Utilities
Provides functions to sanitize user inputs for safety and security.
"""

import logging
import re
from typing import Optional

logger = logging.getLogger(__name__)


def sanitize_query(query: str, max_length: int = 1000) -> str:
    """
    Sanitize user query for safety.
    
    Args:
        query: User query string to sanitize
        max_length: Maximum allowed length (default: 1000)
        
    Returns:
        Sanitized query string
        
    Raises:
        ValueError: If query is invalid
    """
    if not query:
        raise ValueError("Query cannot be empty")
    
    if not isinstance(query, str):
        raise ValueError(f"Query must be a string, got {type(query)}")
    
    # Remove control characters (except newline, tab, carriage return)
    query = ''.join(
        char for char in query 
        if ord(char) >= 32 or char in '\n\t\r'
    )
    
    # Limit length
    if len(query) > max_length:
        logger.warning(f"Query truncated from {len(query)} to {max_length} characters")
        query = query[:max_length].strip()
    else:
        query = query.strip()
    
    # Log suspicious patterns (for security monitoring)
    suspicious_patterns = ['DROP', 'DELETE', 'INSERT', 'UPDATE', '--', ';', '<script', 'javascript:']
    query_upper = query.upper()
    
    for pattern in suspicious_patterns:
        if pattern in query_upper:
            logger.warning(
                f"Suspicious pattern detected in query: '{pattern}' (query preview: {query[:100]})",
                extra={"pattern": pattern, "query_preview": query[:100]}
            )
            # Don't block, just log for monitoring
            break
    
    return query


def sanitize_message_id(message_id: str) -> str:
    """
    Sanitize Gmail message ID.
    
    Args:
        message_id: Message ID to sanitize
        
    Returns:
        Sanitized message ID
        
    Raises:
        ValueError: If message_id is invalid
    """
    if not message_id:
        raise ValueError("Message ID cannot be empty")
    
    if not isinstance(message_id, str):
        raise ValueError(f"Message ID must be a string, got {type(message_id)}")
    
    # Remove whitespace
    message_id = message_id.strip()
    
    # Gmail IDs are alphanumeric, typically 16-19 characters
    if not re.match(r'^[a-zA-Z0-9_-]+$', message_id):
        logger.warning(f"Message ID contains invalid characters: {message_id[:50]}")
        # Remove invalid characters
        message_id = re.sub(r'[^a-zA-Z0-9_-]', '', message_id)
    
    if len(message_id) < 10 or len(message_id) > 100:
        logger.warning(f"Message ID has unusual length: {len(message_id)}")
    
    return message_id


def sanitize_email_address(email: str) -> str:
    """
    Sanitize email address input.
    
    Args:
        email: Email address to sanitize
        
    Returns:
        Sanitized email address
        
    Raises:
        ValueError: If email is invalid
    """
    if not email:
        raise ValueError("Email address cannot be empty")
    
    if not isinstance(email, str):
        raise ValueError(f"Email address must be a string, got {type(email)}")
    
    email = email.strip().lower()
    
    # Basic email format validation
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, email):
        raise ValueError(f"Invalid email format: {email}")
    
    # Limit length
    if len(email) > 254:  # RFC 5321 limit
        raise ValueError(f"Email address too long: {len(email)} characters")
    
    return email
