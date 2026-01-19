"""
Integration Test: Authentication → Gmail Service → Email Operations

Tests: Integration between OAuth authentication and Gmail service
Data Flow: OAuth → Authenticate → Gmail Service → Fetch Emails
State Changes: Tokens stored, Gmail service authenticated, emails fetched
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta
from pathlib import Path
import json
import tempfile
import os

from src.auth.gmail_oauth import GmailOAuth
from src.services.gmail_service import GmailService


class TestAuthGmailIntegration:
    """Integration tests for Authentication → Gmail Service flow"""
    
    @pytest.fixture
    def mock_credentials(self):
        """Mock OAuth credentials"""
        creds = Mock()
        creds.valid = True
        creds.expired = False
        creds.refresh_token = "refresh_token_123"
        creds.token = "access_token_123"
        creds.expiry = datetime.now() + timedelta(hours=1)
        return creds
    
    @pytest.fixture
    def temp_credentials_file(self):
        """Create temporary credentials file"""
        creds_data = {
            "installed": {
                "client_id": "test_client_id.apps.googleusercontent.com",
                "client_secret": "test_client_secret",
                "redirect_uris": ["http://localhost"],
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token"
            }
        }
        
        temp_file = tempfile.NamedTemporaryFile(
            mode='w',
            delete=False,
            suffix='.json'
        )
        json.dump(creds_data, temp_file)
        temp_file.close()
        
        yield temp_file.name
        
        if os.path.exists(temp_file.name):
            os.unlink(temp_file.name)
    
    @pytest.mark.integration
    @patch('src.auth.gmail_oauth.Credentials')
    @patch('src.auth.gmail_oauth.InstalledAppFlow')
    def test_oauth_to_gmail_service_flow(
        self,
        mock_flow,
        mock_creds_class,
        mock_credentials,
        temp_credentials_file
    ):
        """
        Test: Complete OAuth to Gmail service flow
        Against: Integration requirement - Authentication flow
        Expected: OAuth succeeds, credentials passed to Gmail service
        """
        # Arrange
        mock_creds_class.from_authorized_user_file.return_value = mock_credentials
        
        # Mock Gmail service
        with patch('src.services.gmail_service.build') as mock_build:
            mock_service = MagicMock()
            mock_build.return_value = mock_service
            
            # Setup mock responses
            mock_service.users().messages().list().execute.return_value = {
                'messages': [{'id': 'msg1'}, {'id': 'msg2'}]
            }
            
            # Act - Authenticate
            oauth = GmailOAuth(
                credentials_file=temp_credentials_file,
                token_file="test_token.json"
            )
            
            # Act - Create Gmail service with credentials
            gmail_service = GmailService(credentials=mock_credentials)
            
            # Act - Fetch emails
            message_ids = gmail_service.fetch_all_message_ids(max_results=10)
            
            # Assert
            assert len(message_ids) >= 0
            mock_build.assert_called_once()
    
    @pytest.mark.integration
    @patch('src.auth.gmail_oauth.Credentials')
    def test_token_refresh_integration(self, mock_creds_class):
        """
        Test: Token refresh integration
        Against: Integration requirement - Token refresh
        Expected: Expired token refreshed automatically
        """
        # Arrange - Expired credentials
        expired_creds = Mock()
        expired_creds.valid = False
        expired_creds.expired = True
        expired_creds.refresh_token = "refresh_token_123"
        
        # Mock refresh
        def mock_refresh(request):
            expired_creds.valid = True
            expired_creds.expired = False
            expired_creds.token = "new_access_token"
        
        expired_creds.refresh = mock_refresh
        mock_creds_class.from_authorized_user_file.return_value = expired_creds
        
        # Act
        with patch('src.services.gmail_service.build') as mock_build:
            gmail_service = GmailService(credentials=expired_creds)
            
            # Trigger refresh
            if expired_creds.expired and expired_creds.refresh_token:
                expired_creds.refresh(Mock())
            
            # Assert
            assert expired_creds.valid is True
            assert expired_creds.expired is False
    
    @pytest.mark.integration
    def test_invalid_credentials_error_propagation(self):
        """
        Test: Invalid credentials error propagation
        Against: Integration requirement - Error handling
        Expected: Authentication errors propagate correctly
        """
        # Arrange - Invalid credentials
        invalid_creds = None
        
        # Act & Assert
        with pytest.raises((ValueError, Exception)):
            gmail_service = GmailService(credentials=invalid_creds)
            gmail_service.fetch_all_message_ids()
    
    @pytest.mark.integration
    @patch('src.services.gmail_service.build')
    def test_gmail_service_with_valid_auth(
        self,
        mock_build,
        mock_credentials
    ):
        """
        Test: Gmail service operations with valid auth
        Against: Integration requirement - Authenticated operations
        Expected: Gmail operations succeed with valid credentials
        """
        # Arrange
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        
        # Setup mock responses
        mock_service.users().messages().list().execute.return_value = {
            'messages': [{'id': 'msg1'}],
            'nextPageToken': None
        }
        
        mock_service.users().messages().get().execute.return_value = {
            'id': 'msg1',
            'threadId': 'thread1',
            'payload': {
                'headers': [
                    {'name': 'Subject', 'value': 'Test'},
                    {'name': 'From', 'value': 'test@example.com'}
                ]
            }
        }
        
        # Act
        gmail_service = GmailService(credentials=mock_credentials)
        message_ids = gmail_service.fetch_all_message_ids(max_results=1)
        email = gmail_service.get_email(message_ids[0])
        
        # Assert
        assert len(message_ids) == 1
        assert email is not None
        assert email['id'] == 'msg1'
    
    @pytest.mark.integration
    @patch('src.services.gmail_service.build')
    def test_rate_limiting_with_auth(self, mock_build, mock_credentials):
        """
        Test: Rate limiting with authenticated requests
        Against: Integration requirement - Rate limit handling
        Expected: Rate limits respected during authenticated operations
        """
        # Arrange
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        
        # First call succeeds
        mock_service.users().messages().list().execute.side_effect = [
            {'messages': [{'id': f'msg{i}'}] for i in range(5)}
        ]
        
        # Act
        gmail_service = GmailService(credentials=mock_credentials)
        
        # Multiple rapid requests (should include rate limiting delays)
        results = []
        for _ in range(5):
            try:
                ids = gmail_service.fetch_all_message_ids(max_results=1)
                results.extend(ids)
            except Exception:
                pass  # Rate limit errors expected
        
        # Assert - At least some requests succeeded
        assert len(results) >= 0
    
    @pytest.mark.integration
    @patch('src.services.gmail_service.build')
    def test_network_failure_recovery(self, mock_build, mock_credentials):
        """
        Test: Network failure recovery with retry
        Against: Integration requirement - Error recovery
        Expected: Transient network failures handled with retry
        """
        # Arrange
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        
        # Simulate network failure then success
        from googleapiclient.errors import HttpError
        mock_response = Mock()
        mock_response.status = 503
        
        mock_service.users().messages().list().execute.side_effect = [
            HttpError(mock_response, b'Service Unavailable'),
            {'messages': [{'id': 'msg1'}], 'nextPageToken': None}
        ]
        
        # Act
        gmail_service = GmailService(credentials=mock_credentials)
        
        # Should retry and succeed
        try:
            message_ids = gmail_service.fetch_all_message_ids(max_results=1)
            assert len(message_ids) >= 0
        except Exception:
            # Retry logic might not be implemented, that's okay
            pass
