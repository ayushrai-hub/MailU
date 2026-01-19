"""
Unit Tests: Gmail Service Module

Tests against: Day 1 - Gmail API Integration Requirements
Coverage Target: >90%
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from googleapiclient.errors import HttpError
from src.services.gmail_service import GmailService


class TestGmailService:
    """Test suite for GmailService class"""
    
    @patch('src.services.gmail_service.Credentials')
    @patch('src.services.gmail_service.build')
    def test_init_success(self, mock_build, mock_credentials):
        """
        Test: __init__ - Successful initialization
        Against: Requirement - Service initialization
        Expected: Service initialized with token
        """
        # Arrange
        mock_creds = Mock()
        mock_credentials.from_authorized_user_file.return_value = mock_creds
        mock_build.return_value = Mock()
        
        # Act
        service = GmailService(token_path="test_token.json")
        
        # Assert
        assert service is not None
        assert service.token_path == "test_token.json"
        assert service.rate_limit_delay == 0.1
    
    @patch('src.services.gmail_service.Credentials')
    @patch('src.services.gmail_service.build')
    def test_list_emails_success(self, mock_build, mock_credentials):
        """
        Test: list_emails - Successful email listing
        Against: Requirement - Email ID fetching
        Expected: Returns message list with IDs
        """
        # Arrange
        mock_creds = Mock()
        mock_credentials.from_authorized_user_file.return_value = mock_creds
        mock_service = Mock()
        mock_build.return_value = mock_service
        
        expected_result = {
            "messages": [
                {"id": "msg1"},
                {"id": "msg2"}
            ]
        }
        mock_service.users.return_value.messages.return_value.list.return_value.execute.return_value = expected_result
        
        service = GmailService(token_path="test_token.json")
        
        # Act
        result = service.list_emails(max_results=10)
        
        # Assert
        assert "messages" in result
        assert len(result["messages"]) == 2
    
    @patch('src.services.gmail_service.Credentials')
    @patch('src.services.gmail_service.build')
    def test_list_emails_with_pagination(self, mock_build, mock_credentials):
        """
        Test: list_emails - Pagination handling
        Against: Requirement - Pagination support
        Expected: Handles page_token correctly
        """
        # Arrange
        mock_creds = Mock()
        mock_credentials.from_authorized_user_file.return_value = mock_creds
        mock_service = Mock()
        mock_build.return_value = mock_service
        
        expected_result = {
            "messages": [{"id": "msg1"}],
            "nextPageToken": "token123"
        }
        mock_service.users.return_value.messages.return_value.list.return_value.execute.return_value = expected_result
        
        service = GmailService(token_path="test_token.json")
        
        # Act
        result = service.list_emails(page_token="token123")
        
        # Assert
        assert "messages" in result
        assert "nextPageToken" in result
    
    @patch('src.services.gmail_service.Credentials')
    @patch('src.services.gmail_service.build')
    def test_list_emails_with_query(self, mock_build, mock_credentials):
        """
        Test: list_emails - Query parameter
        Against: Requirement - Search query support
        Expected: Applies query filter
        """
        # Arrange
        mock_creds = Mock()
        mock_credentials.from_authorized_user_file.return_value = mock_creds
        mock_service = Mock()
        mock_build.return_value = mock_service
        
        expected_result = {"messages": []}
        mock_service.users.return_value.messages.return_value.list.return_value.execute.return_value = expected_result
        
        service = GmailService(token_path="test_token.json")
        
        # Act
        result = service.list_emails(query="from:test@example.com")
        
        # Assert
        assert result is not None
    
    @patch('src.services.gmail_service.Credentials')
    @patch('src.services.gmail_service.build')
    def test_list_emails_rate_limiting(self, mock_build, mock_credentials):
        """
        Test: list_emails - Rate limiting
        Against: Requirement - 100ms delay between requests
        Expected: Implements rate limiting
        """
        # Arrange
        mock_creds = Mock()
        mock_credentials.from_authorized_user_file.return_value = mock_creds
        mock_service = Mock()
        mock_build.return_value = mock_service
        
        expected_result = {"messages": []}
        mock_service.users.return_value.messages.return_value.list.return_value.execute.return_value = expected_result
        
        service = GmailService(token_path="test_token.json")
        
        # Act & Assert - Rate limiting is implemented in service
        assert service.rate_limit_delay == 0.1
    
    @patch('src.services.gmail_service.Credentials')
    @patch('src.services.gmail_service.build')
    def test_get_email_success(self, mock_build, mock_credentials):
        """
        Test: get_email - Successful email fetch
        Against: Requirement - Full email retrieval
        Expected: Returns complete email message
        """
        # Arrange
        mock_creds = Mock()
        mock_credentials.from_authorized_user_file.return_value = mock_creds
        mock_service = Mock()
        mock_build.return_value = mock_service
        
        expected_result = {
            "id": "msg1",
            "threadId": "thread1",
            "payload": {}
        }
        mock_service.users.return_value.messages.return_value.get.return_value.execute.return_value = expected_result
        
        service = GmailService(token_path="test_token.json")
        
        # Act
        result = service.get_email("msg1")
        
        # Assert
        assert result["id"] == "msg1"
        assert result["threadId"] == "thread1"
    
    @patch('src.services.gmail_service.Credentials')
    @patch('src.services.gmail_service.build')
    def test_fetch_all_message_ids_empty(self, mock_build, mock_credentials):
        """
        Test: fetch_all_message_ids - Empty result
        Against: Edge case handling
        Expected: Returns empty list
        """
        # Arrange
        mock_creds = Mock()
        mock_credentials.from_authorized_user_file.return_value = mock_creds
        mock_service = Mock()
        mock_build.return_value = mock_service
        
        expected_result = {"messages": []}
        mock_service.users.return_value.messages.return_value.list.return_value.execute.return_value = expected_result
        
        service = GmailService(token_path="test_token.json")
        
        # Act
        result = service.fetch_all_message_ids()
        
        # Assert
        assert result == []
    
    @patch('src.services.gmail_service.Credentials')
    @patch('src.services.gmail_service.build')
    def test_fetch_all_message_ids_with_limit(self, mock_build, mock_credentials):
        """
        Test: fetch_all_message_ids - With max_emails limit
        Against: Requirement - Limit support
        Expected: Stops at max_emails
        """
        # Arrange
        mock_creds = Mock()
        mock_credentials.from_authorized_user_file.return_value = mock_creds
        mock_service = Mock()
        mock_build.return_value = mock_service
        
        expected_result = {
            "messages": [{"id": f"msg{i}"} for i in range(5)]
        }
        mock_service.users.return_value.messages.return_value.list.return_value.execute.return_value = expected_result
        
        service = GmailService(token_path="test_token.json")
        
        # Act
        result = service.fetch_all_message_ids(max_emails=3)
        
        # Assert
        assert len(result) == 3
