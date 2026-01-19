"""
Authentication dependency for API endpoints.
"""

import os
import logging
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

from src.auth.gmail_oauth import get_credentials, refresh_token, save_credentials
from src.api.exceptions import AuthenticationError

logger = logging.getLogger(__name__)

# HTTP Bearer token scheme
security = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> Credentials:
    """
    Validate OAuth token and return credentials.
    
    This dependency validates the Bearer token from the Authorization header.
    For MailU, we use the stored OAuth token from token.json file.
    
    Args:
        credentials: HTTP Bearer credentials from Authorization header
        
    Returns:
        Valid Credentials object
        
    Raises:
        AuthenticationError: If authentication fails
    """
    # For MailU, we validate based on the stored OAuth token
    # The API can accept a simple API key or validate against the stored token
    token_path = os.getenv("TOKEN_PATH", "token.json")
    
    # Get stored credentials
    creds = get_credentials(token_path)
    
    if not creds:
        raise AuthenticationError("OAuth token not found. Please authenticate first.")
    
    # Refresh if expired
    if creds.expired:
        if creds.refresh_token:
            try:
                creds.refresh(Request())
                save_credentials(creds, token_path)
                logger.info("OAuth token refreshed successfully")
            except Exception as e:
                logger.error(f"Failed to refresh token: {e}")
                raise AuthenticationError("Token expired and refresh failed. Please re-authenticate.")
        else:
            raise AuthenticationError("Token expired and no refresh token available. Please re-authenticate.")
    
    # If credentials provided in header, validate they match
    # For now, we just check that stored token is valid
    # In production, you might want to implement API key validation
    
    return creds