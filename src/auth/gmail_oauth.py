"""
Gmail OAuth Authentication Module
Handles Google OAuth flow for Gmail API access
"""

import os
import json
import logging
from pathlib import Path
from typing import Optional, Tuple
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from dotenv import load_dotenv

from src.auth.token_encryption import encrypt_token, decrypt_token, token_file_exists

# Load environment variables
load_dotenv()

# Setup logging
logger = logging.getLogger(__name__)

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]


def get_client_config() -> dict:
    """
    Get OAuth client configuration from environment variables
    
    Returns:
        Client config dict for OAuth flow
    """
    return {
        "web": {
            "client_id": os.getenv("GOOGLE_CLIENT_ID"),
            "client_secret": os.getenv("GOOGLE_CLIENT_SECRET"),
            "redirect_uris": [os.getenv("GOOGLE_REDIRECT_URI", "http://localhost:8080/callback")],
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
        }
    }


def get_credentials(token_path: str = "token.json") -> Optional[Credentials]:
    """
    Get OAuth credentials from encrypted or plain token file
    
    Args:
        token_path: Path to token JSON file
        
    Returns:
        Credentials object or None if not found
    """
    if not token_file_exists(token_path):
        return None
    
    try:
        # Decrypt token if encrypted, otherwise read plain
        token_json = decrypt_token(token_path)
        if not token_json:
            return None
        
        # Parse JSON and create Credentials object
        token_data = json.loads(token_json)
        creds = Credentials.from_authorized_user_info(token_data, SCOPES)
        return creds
    except Exception as e:
        logger.error(
            f"Error loading credentials in get_credentials() from token_path={token_path}: {e}",
            exc_info=True,
            extra={"function": "get_credentials", "token_path": token_path}
        )
        return None


def refresh_token(creds: Credentials) -> bool:
    """
    Refresh expired OAuth token
    
    Args:
        creds: Credentials object
        
    Returns:
        True if refreshed successfully, False otherwise
    """
    if not creds or not creds.expired or not creds.refresh_token:
        return False
    
    try:
        creds.refresh(Request())
        logger.info("Token refreshed successfully")
        return True
    except Exception as e:
        logger.error(
            f"Error refreshing token in refresh_token(): {e}",
            exc_info=True,
            extra={"function": "refresh_token", "creds_valid": creds and creds.valid, "creds_expired": creds and creds.expired}
        )
        return False


def save_credentials(creds: Credentials, token_path: str = "token.json") -> bool:
    """
    Save credentials to encrypted token file
    
    Args:
        creds: Credentials object
        token_path: Path to save token file
        
    Returns:
        True if saved successfully, False otherwise
    """
    try:
        token_json = creds.to_json()
        success = encrypt_token(token_json, token_path)
        if success:
            logger.info(f"Credentials encrypted and saved (encrypted file: {Path(token_path).with_suffix('.enc')})")
        return success
    except Exception as e:
        logger.error(
            f"Error saving credentials in save_credentials() to token_path={token_path}: {e}",
            exc_info=True,
            extra={"function": "save_credentials", "token_path": token_path}
        )
        return False


def authenticate(token_path: str = "token.json") -> Optional[Credentials]:
    """
    Authenticate and get credentials (auto-refresh if needed)
    
    Args:
        token_path: Path to token JSON file
        
    Returns:
        Credentials object or None if authentication failed
    """
    # Try to load existing credentials
    creds = get_credentials(token_path)
    
    # If credentials exist and are valid, return them
    if creds and creds.valid:
        return creds
    
    # If credentials are expired, try to refresh
    if creds and creds.expired:
        if refresh_token(creds):
            save_credentials(creds, token_path)
            return creds
        else:
            logger.warning("Token refresh failed. Please re-authenticate.")
            return None
    
    # No valid credentials found
    return None


def get_authorization_url(redirect_uri: Optional[str] = None) -> Tuple[str, Flow]:
    """
    Get OAuth authorization URL
    
    Args:
        redirect_uri: Redirect URI (defaults to env var)
        
    Returns:
        Tuple of (authorization_url, flow)
        
    Note:
        After user authorizes, call flow.fetch_token() with the callback URL
    """
    client_config = get_client_config()
    redirect_uri = redirect_uri or client_config["web"]["redirect_uris"][0]
    
    flow = Flow.from_client_config(
        client_config,
        scopes=SCOPES,
        redirect_uri=redirect_uri
    )
    
    auth_url, _ = flow.authorization_url(
        access_type="offline",
        prompt="consent",
        include_granted_scopes="true"
    )
    
    return auth_url, flow


def create_flow(redirect_uri: Optional[str] = None) -> Flow:
    """
    Create a new OAuth Flow instance
    
    Args:
        redirect_uri: Redirect URI (defaults to env var)
        
    Returns:
        Flow instance
    """
    client_config = get_client_config()
    redirect_uri = redirect_uri or client_config["web"]["redirect_uris"][0]
    
    return Flow.from_client_config(
        client_config,
        scopes=SCOPES,
        redirect_uri=redirect_uri
    )


class GmailOAuth:
    """
    Gmail OAuth Authentication Class
    Provides class-based interface for OAuth authentication with auto-refresh
    """
    
    def __init__(self, token_path: str = "token.json"):
        """
        Initialize Gmail OAuth instance
        
        Args:
            token_path: Path to token JSON file
        """
        self.token_path = token_path
        logger.info(f"GmailOAuth initialized with token_path: {token_path}")
    
    def authenticate(self) -> Optional[Credentials]:
        """
        Main authentication flow with auto-refresh
        
        Returns:
            Credentials object or None if authentication failed
        """
        logger.info("Starting authentication flow")
        creds = authenticate(self.token_path)
        
        if creds:
            logger.info("Authentication successful")
        else:
            logger.warning("Authentication failed - no valid credentials found")
        
        return creds
    
    def refresh_token(self, credentials: Credentials) -> Credentials:
        """
        Manual token refresh
        
        Args:
            credentials: Credentials object to refresh
            
        Returns:
            Refreshed credentials object
            
        Raises:
            Exception: If refresh fails
        """
        logger.info("Attempting to refresh token")
        success = refresh_token(credentials)
        
        if success:
            save_credentials(credentials, self.token_path)
            logger.info("Token refreshed successfully")
            return credentials
        else:
            logger.error("Token refresh failed")
            raise Exception("Token refresh failed. Please re-authenticate.")
    
    def get_credentials(self) -> Optional[Credentials]:
        """
        Load existing credentials
        
        Returns:
            Credentials object or None if not found
        """
        logger.debug(f"Loading credentials from {self.token_path}")
        return get_credentials(self.token_path)
    
    def revoke_token(self, credentials: Credentials) -> None:
        """
        Revoke OAuth token
        
        Args:
            credentials: Credentials object to revoke
        """
        try:
            logger.info("Revoking token")
            credentials.revoke(Request())
            # Delete token files (both encrypted and plain if they exist)
            token_file = Path(self.token_path)
            encrypted_file = token_file.with_suffix('.enc')
            
            if encrypted_file.exists():
                encrypted_file.unlink()
                logger.info(f"Encrypted token file deleted: {encrypted_file}")
            
            if token_file.exists():
                token_file.unlink()
                logger.info(f"Plain token file deleted: {token_file}")
        except Exception as e:
            logger.error(
                f"Error revoking token in GmailOAuth.revoke_token() for token_path={self.token_path}: {e}",
                exc_info=True,
                extra={"function": "revoke_token", "token_path": self.token_path}
            )
            raise
