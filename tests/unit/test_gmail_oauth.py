"""
Unit Tests: Gmail OAuth Authentication Module

Tests against: Day 1 - Gmail API Authentication Requirements
Coverage Target: >90%

This test suite implements brutal, comprehensive testing of every function,
method, and edge case in the gmail_oauth module.
"""

import pytest
import json
import os
from unittest.mock import Mock, patch, MagicMock, mock_open
from pathlib import Path
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow

from src.auth.gmail_oauth import (
    get_client_config,
    get_credentials,
    refresh_token,
    save_credentials,
    authenticate,
    get_authorization_url,
    create_flow,
    GmailOAuth,
    SCOPES
)


class TestGetClientConfig:
    """Test suite for get_client_config function"""
    
    @patch.dict(os.environ, {
        "GOOGLE_CLIENT_ID": "test_client_id",
        "GOOGLE_CLIENT_SECRET": "test_client_secret",
        "GOOGLE_REDIRECT_URI": "http://localhost:8080/callback"
    })
    def test_get_client_config_success(self):
        """
        Test: get_client_config - Normal operation
        Against: Requirement - OAuth client configuration from env vars
        Expected: Returns properly formatted config dict
        """
        # Act
        result = get_client_config()
        
        # Assert
        assert "web" in result
        assert result["web"]["client_id"] == "test_client_id"
        assert result["web"]["client_secret"] == "test_client_secret"
        assert "http://localhost:8080/callback" in result["web"]["redirect_uris"]
        assert result["web"]["auth_uri"] == "https://accounts.google.com/o/oauth2/auth"
        assert result["web"]["token_uri"] == "https://oauth2.googleapis.com/token"
    
    @patch.dict(os.environ, {}, clear=True)
    def test_get_client_config_missing_env_vars(self):
        """
        Test: get_client_config - Missing environment variables
        Against: Edge case handling
        Expected: Returns config with None values
        """
        # Act
        result = get_client_config()
        
        # Assert
        assert "web" in result
        assert result["web"]["client_id"] is None
        assert result["web"]["client_secret"] is None
    
    @patch.dict(os.environ, {
        "GOOGLE_CLIENT_ID": "test_id",
        "GOOGLE_CLIENT_SECRET": "test_secret"
    })
    def test_get_client_config_default_redirect_uri(self):
        """
        Test: get_client_config - Default redirect URI
        Against: Requirement - Default redirect URI fallback
        Expected: Uses default redirect URI
        """
        # Act
        result = get_client_config()
        
        # Assert
        assert "http://localhost:8080/callback" in result["web"]["redirect_uris"]


class TestGetCredentials:
    """Test suite for get_credentials function"""
    
    @patch('src.auth.gmail_oauth.token_file_exists')
    @patch('src.auth.gmail_oauth.decrypt_token')
    @patch('src.auth.gmail_oauth.Credentials.from_authorized_user_info')
    def test_get_credentials_success(self, mock_from_info, mock_decrypt, mock_file_exists):
        """
        Test: get_credentials - Successful credential loading
        Against: Requirement - Load OAuth credentials from token file
        Expected: Returns valid Credentials object
        """
        # Arrange
        mock_file_exists.return_value = True
        token_data = {
            "token": "test_token",
            "refresh_token": "test_refresh",
            "token_uri": "https://oauth2.googleapis.com/token",
            "client_id": "test_id",
            "client_secret": "test_secret",
            "scopes": SCOPES
        }
        mock_decrypt.return_value = json.dumps(token_data)
        mock_creds = Mock(spec=Credentials)
        mock_from_info.return_value = mock_creds
        
        # Act
        result = get_credentials("test_token.json")
        
        # Assert
        assert result == mock_creds
        mock_file_exists.assert_called_once_with("test_token.json")
        mock_decrypt.assert_called_once_with("test_token.json")
        mock_from_info.assert_called_once()
    
    @patch('src.auth.gmail_oauth.token_file_exists')
    def test_get_credentials_file_not_exists(self, mock_file_exists):
        """
        Test: get_credentials - Token file doesn't exist
        Against: Edge case - Missing token file
        Expected: Returns None
        """
        # Arrange
        mock_file_exists.return_value = False
        
        # Act
        result = get_credentials("nonexistent.json")
        
        # Assert
        assert result is None
        mock_file_exists.assert_called_once_with("nonexistent.json")
    
    @patch('src.auth.gmail_oauth.token_file_exists')
    @patch('src.auth.gmail_oauth.decrypt_token')
    def test_get_credentials_decryption_fails(self, mock_decrypt, mock_file_exists):
        """
        Test: get_credentials - Decryption failure
        Against: Error handling - Decryption errors
        Expected: Returns None
        """
        # Arrange
        mock_file_exists.return_value = True
        mock_decrypt.return_value = None
        
        # Act
        result = get_credentials("test_token.json")
        
        # Assert
        assert result is None
    
    @patch('src.auth.gmail_oauth.token_file_exists')
    @patch('src.auth.gmail_oauth.decrypt_token')
    def test_get_credentials_invalid_json(self, mock_decrypt, mock_file_exists):
        """
        Test: get_credentials - Invalid JSON in token file
        Against: Error handling - JSON parsing errors
        Expected: Returns None
        """
        # Arrange
        mock_file_exists.return_value = True
        mock_decrypt.return_value = "invalid json {"
        
        # Act
        result = get_credentials("test_token.json")
        
        # Assert
        assert result is None
    
    @patch('src.auth.gmail_oauth.token_file_exists')
    @patch('src.auth.gmail_oauth.decrypt_token')
    @patch('src.auth.gmail_oauth.Credentials.from_authorized_user_info')
    def test_get_credentials_credentials_creation_fails(self, mock_from_info, mock_decrypt, mock_file_exists):
        """
        Test: get_credentials - Credentials object creation fails
        Against: Error handling - Credentials creation errors
        Expected: Returns None
        """
        # Arrange
        mock_file_exists.return_value = True
        mock_decrypt.return_value = json.dumps({"token": "test"})
        mock_from_info.side_effect = Exception("Invalid credentials")
        
        # Act
        result = get_credentials("test_token.json")
        
        # Assert
        assert result is None
    
    @patch('src.auth.gmail_oauth.token_file_exists')
    @patch('src.auth.gmail_oauth.decrypt_token')
    def test_get_credentials_empty_token_file(self, mock_decrypt, mock_file_exists):
        """
        Test: get_credentials - Empty token file
        Against: Edge case - Empty file content
        Expected: Returns None
        """
        # Arrange
        mock_file_exists.return_value = True
        mock_decrypt.return_value = ""
        
        # Act
        result = get_credentials("test_token.json")
        
        # Assert
        assert result is None


class TestRefreshToken:
    """Test suite for refresh_token function"""
    
    @patch('src.auth.gmail_oauth.Request')
    def test_refresh_token_success(self, mock_request):
        """
        Test: refresh_token - Successful token refresh
        Against: Requirement - Token refresh for expired credentials
        Expected: Returns True and refreshes token
        """
        # Arrange
        mock_creds = Mock(spec=Credentials)
        mock_creds.expired = True
        mock_creds.refresh_token = "test_refresh_token"
        mock_creds.refresh = Mock()
        
        # Act
        result = refresh_token(mock_creds)
        
        # Assert
        assert result is True
        mock_creds.refresh.assert_called_once()
    
    def test_refresh_token_not_expired(self):
        """
        Test: refresh_token - Token not expired
        Against: Edge case - Valid token doesn't need refresh
        Expected: Returns False (no refresh needed)
        """
        # Arrange
        mock_creds = Mock(spec=Credentials)
        mock_creds.expired = False
        mock_creds.refresh_token = "test_refresh_token"
        
        # Act
        result = refresh_token(mock_creds)
        
        # Assert
        assert result is False
    
    def test_refresh_token_no_refresh_token(self):
        """
        Test: refresh_token - No refresh token available
        Against: Edge case - Missing refresh token
        Expected: Returns False
        """
        # Arrange
        mock_creds = Mock(spec=Credentials)
        mock_creds.expired = True
        mock_creds.refresh_token = None
        
        # Act
        result = refresh_token(mock_creds)
        
        # Assert
        assert result is False
    
    def test_refresh_token_none_credentials(self):
        """
        Test: refresh_token - None credentials
        Against: Edge case - Null input
        Expected: Returns False
        """
        # Act
        result = refresh_token(None)
        
        # Assert
        assert result is False
    
    @patch('src.auth.gmail_oauth.Request')
    def test_refresh_token_network_error(self, mock_request):
        """
        Test: refresh_token - Network error during refresh
        Against: Error handling - Network failures
        Expected: Returns False and logs error
        """
        # Arrange
        mock_creds = Mock(spec=Credentials)
        mock_creds.expired = True
        mock_creds.refresh_token = "test_refresh_token"
        mock_creds.refresh = Mock(side_effect=Exception("Network error"))
        
        # Act
        result = refresh_token(mock_creds)
        
        # Assert
        assert result is False
    
    @patch('src.auth.gmail_oauth.Request')
    def test_refresh_token_invalid_refresh_token(self, mock_request):
        """
        Test: refresh_token - Invalid refresh token
        Against: Error handling - Invalid token errors
        Expected: Returns False
        """
        # Arrange
        mock_creds = Mock(spec=Credentials)
        mock_creds.expired = True
        mock_creds.refresh_token = "invalid_token"
        mock_creds.refresh = Mock(side_effect=Exception("Invalid refresh token"))
        
        # Act
        result = refresh_token(mock_creds)
        
        # Assert
        assert result is False


class TestSaveCredentials:
    """Test suite for save_credentials function"""
    
    @patch('src.auth.gmail_oauth.encrypt_token')
    def test_save_credentials_success(self, mock_encrypt):
        """
        Test: save_credentials - Successful credential save
        Against: Requirement - Save credentials to encrypted file
        Expected: Returns True and saves credentials
        """
        # Arrange
        mock_creds = Mock(spec=Credentials)
        token_json = json.dumps({"token": "test"})
        mock_creds.to_json.return_value = token_json
        mock_encrypt.return_value = True
        
        # Act
        result = save_credentials(mock_creds, "test_token.json")
        
        # Assert
        assert result is True
        mock_creds.to_json.assert_called_once()
        mock_encrypt.assert_called_once_with(token_json, "test_token.json")
    
    @patch('src.auth.gmail_oauth.encrypt_token')
    def test_save_credentials_encryption_fails(self, mock_encrypt):
        """
        Test: save_credentials - Encryption failure
        Against: Error handling - Encryption errors
        Expected: Returns False
        """
        # Arrange
        mock_creds = Mock(spec=Credentials)
        mock_creds.to_json.return_value = json.dumps({"token": "test"})
        mock_encrypt.return_value = False
        
        # Act
        result = save_credentials(mock_creds, "test_token.json")
        
        # Assert
        assert result is False
    
    @patch('src.auth.gmail_oauth.encrypt_token')
    def test_save_credentials_to_json_fails(self, mock_encrypt):
        """
        Test: save_credentials - to_json conversion fails
        Against: Error handling - Serialization errors
        Expected: Returns False
        """
        # Arrange
        mock_creds = Mock(spec=Credentials)
        mock_creds.to_json.side_effect = Exception("Serialization error")
        
        # Act
        result = save_credentials(mock_creds, "test_token.json")
        
        # Assert
        assert result is False
    
    def test_save_credentials_none_credentials(self):
        """
        Test: save_credentials - None credentials
        Against: Edge case - Null input
        Expected: Returns False
        """
        # Act
        result = save_credentials(None, "test_token.json")
        
        # Assert
        assert result is False


class TestAuthenticate:
    """Test suite for authenticate function"""
    
    @patch('src.auth.gmail_oauth.get_credentials')
    def test_authenticate_valid_credentials(self, mock_get_creds):
        """
        Test: authenticate - Valid credentials already exist
        Against: Requirement - Auto-authentication with valid credentials
        Expected: Returns credentials without refresh
        """
        # Arrange
        mock_creds = Mock(spec=Credentials)
        mock_creds.valid = True
        mock_creds.expired = False
        mock_get_creds.return_value = mock_creds
        
        # Act
        result = authenticate("test_token.json")
        
        # Assert
        assert result == mock_creds
        mock_get_creds.assert_called_once_with("test_token.json")
    
    @patch('src.auth.gmail_oauth.get_credentials')
    @patch('src.auth.gmail_oauth.refresh_token')
    @patch('src.auth.gmail_oauth.save_credentials')
    def test_authenticate_expired_refresh_success(self, mock_save, mock_refresh, mock_get_creds):
        """
        Test: authenticate - Expired credentials refreshed successfully
        Against: Requirement - Auto-refresh expired credentials
        Expected: Refreshes and saves credentials
        """
        # Arrange
        mock_creds = Mock(spec=Credentials)
        mock_creds.valid = False
        mock_creds.expired = True
        mock_get_creds.return_value = mock_creds
        mock_refresh.return_value = True
        
        # Act
        result = authenticate("test_token.json")
        
        # Assert
        assert result == mock_creds
        mock_refresh.assert_called_once_with(mock_creds)
        mock_save.assert_called_once_with(mock_creds, "test_token.json")
    
    @patch('src.auth.gmail_oauth.get_credentials')
    @patch('src.auth.gmail_oauth.refresh_token')
    def test_authenticate_expired_refresh_fails(self, mock_refresh, mock_get_creds):
        """
        Test: authenticate - Expired credentials refresh fails
        Against: Error handling - Refresh failure
        Expected: Returns None
        """
        # Arrange
        mock_creds = Mock(spec=Credentials)
        mock_creds.valid = False
        mock_creds.expired = True
        mock_get_creds.return_value = mock_creds
        mock_refresh.return_value = False
        
        # Act
        result = authenticate("test_token.json")
        
        # Assert
        assert result is None
    
    @patch('src.auth.gmail_oauth.get_credentials')
    def test_authenticate_no_credentials(self, mock_get_creds):
        """
        Test: authenticate - No credentials found
        Against: Edge case - Missing credentials
        Expected: Returns None
        """
        # Arrange
        mock_get_creds.return_value = None
        
        # Act
        result = authenticate("test_token.json")
        
        # Assert
        assert result is None


class TestGetAuthorizationUrl:
    """Test suite for get_authorization_url function"""
    
    @patch('src.auth.gmail_oauth.get_client_config')
    @patch('src.auth.gmail_oauth.Flow.from_client_config')
    def test_get_authorization_url_success(self, mock_flow_create, mock_get_config):
        """
        Test: get_authorization_url - Successful URL generation
        Against: Requirement - OAuth authorization URL generation
        Expected: Returns authorization URL and flow
        """
        # Arrange
        mock_config = {
            "web": {
                "client_id": "test_id",
                "client_secret": "test_secret",
                "redirect_uris": ["http://localhost:8080/callback"]
            }
        }
        mock_get_config.return_value = mock_config
        
        mock_flow = Mock(spec=Flow)
        mock_flow.authorization_url.return_value = (
            "https://accounts.google.com/o/oauth2/auth?test=params",
            "state_token"
        )
        mock_flow_create.return_value = mock_flow
        
        # Act
        auth_url, flow = get_authorization_url()
        
        # Assert
        assert auth_url.startswith("https://accounts.google.com/o/oauth2/auth")
        assert flow == mock_flow
        mock_flow.authorization_url.assert_called_once_with(
            access_type="offline",
            prompt="consent",
            include_granted_scopes="true"
        )
    
    @patch('src.auth.gmail_oauth.get_client_config')
    @patch('src.auth.gmail_oauth.Flow.from_client_config')
    def test_get_authorization_url_custom_redirect(self, mock_flow_create, mock_get_config):
        """
        Test: get_authorization_url - Custom redirect URI
        Against: Requirement - Custom redirect URI support
        Expected: Uses provided redirect URI
        """
        # Arrange
        custom_redirect = "http://custom.com/callback"
        mock_config = {
            "web": {
                "client_id": "test_id",
                "client_secret": "test_secret",
                "redirect_uris": ["http://localhost:8080/callback"]
            }
        }
        mock_get_config.return_value = mock_config
        
        mock_flow = Mock(spec=Flow)
        mock_flow.authorization_url.return_value = ("https://auth.url", "state")
        mock_flow_create.return_value = mock_flow
        
        # Act
        auth_url, flow = get_authorization_url(redirect_uri=custom_redirect)
        
        # Assert
        mock_flow_create.assert_called_once()
        call_args = mock_flow_create.call_args
        assert call_args[1]["redirect_uri"] == custom_redirect


class TestCreateFlow:
    """Test suite for create_flow function"""
    
    @patch('src.auth.gmail_oauth.get_client_config')
    @patch('src.auth.gmail_oauth.Flow.from_client_config')
    def test_create_flow_success(self, mock_flow_create, mock_get_config):
        """
        Test: create_flow - Successful flow creation
        Against: Requirement - OAuth flow creation
        Expected: Returns Flow instance
        """
        # Arrange
        mock_config = {
            "web": {
                "client_id": "test_id",
                "client_secret": "test_secret",
                "redirect_uris": ["http://localhost:8080/callback"]
            }
        }
        mock_get_config.return_value = mock_config
        mock_flow = Mock(spec=Flow)
        mock_flow_create.return_value = mock_flow
        
        # Act
        result = create_flow()
        
        # Assert
        assert result == mock_flow
        mock_flow_create.assert_called_once_with(
            mock_config,
            scopes=SCOPES,
            redirect_uri="http://localhost:8080/callback"
        )
    
    @patch('src.auth.gmail_oauth.get_client_config')
    @patch('src.auth.gmail_oauth.Flow.from_client_config')
    def test_create_flow_custom_redirect(self, mock_flow_create, mock_get_config):
        """
        Test: create_flow - Custom redirect URI
        Against: Requirement - Custom redirect support
        Expected: Uses provided redirect URI
        """
        # Arrange
        custom_redirect = "http://custom.com/callback"
        mock_config = {
            "web": {
                "redirect_uris": ["http://localhost:8080/callback"]
            }
        }
        mock_get_config.return_value = mock_config
        mock_flow = Mock(spec=Flow)
        mock_flow_create.return_value = mock_flow
        
        # Act
        result = create_flow(redirect_uri=custom_redirect)
        
        # Assert
        assert result == mock_flow
        call_args = mock_flow_create.call_args
        assert call_args[1]["redirect_uri"] == custom_redirect


class TestGmailOAuthClass:
    """Test suite for GmailOAuth class"""
    
    def test_init_success(self):
        """
        Test: __init__ - Successful initialization
        Against: Requirement - Class initialization
        Expected: Creates instance with token_path
        """
        # Act
        oauth = GmailOAuth("custom_token.json")
        
        # Assert
        assert oauth.token_path == "custom_token.json"
    
    def test_init_default_token_path(self):
        """
        Test: __init__ - Default token path
        Against: Requirement - Default token path
        Expected: Uses default token.json
        """
        # Act
        oauth = GmailOAuth()
        
        # Assert
        assert oauth.token_path == "token.json"
    
    @patch('src.auth.gmail_oauth.authenticate')
    def test_authenticate_success(self, mock_auth):
        """
        Test: authenticate - Successful authentication
        Against: Requirement - Class-based authentication
        Expected: Returns credentials
        """
        # Arrange
        mock_creds = Mock(spec=Credentials)
        mock_auth.return_value = mock_creds
        oauth = GmailOAuth("test_token.json")
        
        # Act
        result = oauth.authenticate()
        
        # Assert
        assert result == mock_creds
        mock_auth.assert_called_once_with("test_token.json")
    
    @patch('src.auth.gmail_oauth.authenticate')
    def test_authenticate_failure(self, mock_auth):
        """
        Test: authenticate - Authentication failure
        Against: Error handling - Failed authentication
        Expected: Returns None
        """
        # Arrange
        mock_auth.return_value = None
        oauth = GmailOAuth("test_token.json")
        
        # Act
        result = oauth.authenticate()
        
        # Assert
        assert result is None
    
    @patch('src.auth.gmail_oauth.refresh_token')
    @patch('src.auth.gmail_oauth.save_credentials')
    def test_refresh_token_success(self, mock_save, mock_refresh):
        """
        Test: refresh_token - Successful refresh
        Against: Requirement - Manual token refresh
        Expected: Refreshes and saves credentials
        """
        # Arrange
        mock_creds = Mock(spec=Credentials)
        mock_refresh.return_value = True
        oauth = GmailOAuth("test_token.json")
        
        # Act
        result = oauth.refresh_token(mock_creds)
        
        # Assert
        assert result == mock_creds
        mock_refresh.assert_called_once_with(mock_creds)
        mock_save.assert_called_once_with(mock_creds, "test_token.json")
    
    @patch('src.auth.gmail_oauth.refresh_token')
    def test_refresh_token_failure(self, mock_refresh):
        """
        Test: refresh_token - Refresh failure
        Against: Error handling - Refresh failures
        Expected: Raises Exception
        """
        # Arrange
        mock_creds = Mock(spec=Credentials)
        mock_refresh.return_value = False
        oauth = GmailOAuth("test_token.json")
        
        # Act & Assert
        with pytest.raises(Exception) as exc_info:
            oauth.refresh_token(mock_creds)
        
        assert "Token refresh failed" in str(exc_info.value)
    
    @patch('src.auth.gmail_oauth.get_credentials')
    def test_get_credentials_success(self, mock_get_creds):
        """
        Test: get_credentials - Successful credential load
        Against: Requirement - Load existing credentials
        Expected: Returns credentials
        """
        # Arrange
        mock_creds = Mock(spec=Credentials)
        mock_get_creds.return_value = mock_creds
        oauth = GmailOAuth("test_token.json")
        
        # Act
        result = oauth.get_credentials()
        
        # Assert
        assert result == mock_creds
        mock_get_creds.assert_called_once_with("test_token.json")
    
    @patch('src.auth.gmail_oauth.get_credentials')
    def test_get_credentials_not_found(self, mock_get_creds):
        """
        Test: get_credentials - Credentials not found
        Against: Edge case - Missing credentials
        Expected: Returns None
        """
        # Arrange
        mock_get_creds.return_value = None
        oauth = GmailOAuth("test_token.json")
        
        # Act
        result = oauth.get_credentials()
        
        # Assert
        assert result is None
    
    @patch('src.auth.gmail_oauth.Request')
    @patch('src.auth.gmail_oauth.Path')
    def test_revoke_token_success(self, mock_path, mock_request):
        """
        Test: revoke_token - Successful token revocation
        Against: Requirement - Token revocation
        Expected: Revokes token and deletes files
        """
        # Arrange
        mock_creds = Mock(spec=Credentials)
        mock_creds.revoke = Mock()
        
        # Mock Path objects
        mock_token_file = Mock()
        mock_token_file.exists.return_value = True
        mock_token_file.unlink = Mock()
        mock_token_file.with_suffix.return_value = Mock()
        
        mock_enc_file = Mock()
        mock_enc_file.exists.return_value = True
        mock_enc_file.unlink = Mock()
        
        mock_token_file.with_suffix.return_value = mock_enc_file
        mock_path.return_value = mock_token_file
        
        oauth = GmailOAuth("test_token.json")
        
        # Act
        oauth.revoke_token(mock_creds)
        
        # Assert
        mock_creds.revoke.assert_called_once()
    
    @patch('src.auth.gmail_oauth.Request')
    def test_revoke_token_revocation_fails(self, mock_request):
        """
        Test: revoke_token - Revocation failure
        Against: Error handling - Revocation errors
        Expected: Raises exception
        """
        # Arrange
        mock_creds = Mock(spec=Credentials)
        mock_creds.revoke = Mock(side_effect=Exception("Revocation failed"))
        oauth = GmailOAuth("test_token.json")
        
        # Act & Assert
        with pytest.raises(Exception) as exc_info:
            oauth.revoke_token(mock_creds)
        
        assert "Revocation failed" in str(exc_info.value)


class TestScopesConstant:
    """Test suite for SCOPES constant"""
    
    def test_scopes_defined(self):
        """
        Test: SCOPES - Constant is defined
        Against: Requirement - Gmail readonly scope
        Expected: Contains gmail.readonly scope
        """
        # Assert
        assert SCOPES is not None
        assert isinstance(SCOPES, list)
        assert len(SCOPES) > 0
        assert "https://www.googleapis.com/auth/gmail.readonly" in SCOPES
    
    def test_scopes_readonly_only(self):
        """
        Test: SCOPES - Only readonly scope
        Against: Security requirement - Readonly access only
        Expected: Only contains readonly scope
        """
        # Assert
        assert len(SCOPES) == 1
        assert SCOPES[0] == "https://www.googleapis.com/auth/gmail.readonly"
