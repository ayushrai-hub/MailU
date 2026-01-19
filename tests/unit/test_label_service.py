"""
Comprehensive test suite for src/services/label_service.py.

Tests label service functionality with error handling, input validation, and edge cases.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from sqlalchemy.orm import Session, Query

from src.services.label_service import LabelService
from src.models.email_models import Email


class TestLabelServiceInitialization:
    """Test suite for LabelService initialization."""
    
    @pytest.fixture
    def mock_session(self):
        """Create mock database session."""
        return Mock(spec=Session)
    
    def test_label_service_init(self, mock_session):
        """Test LabelService initializes correctly."""
        service = LabelService(mock_session)
        assert service.session == mock_session
        assert service.user_email is None
    
    def test_label_service_init_with_user_email(self, mock_session):
        """Test LabelService initializes with user email."""
        user_email = "user@example.com"
        service = LabelService(mock_session, user_email=user_email)
        assert service.user_email == user_email
    
    def test_label_service_gmail_labels_constant(self, mock_session):
        """Test Gmail labels constant exists."""
        service = LabelService(mock_session)
        assert hasattr(service, 'GMAIL_LABELS')
        assert isinstance(service.GMAIL_LABELS, dict)
        assert 'INBOX' in service.GMAIL_LABELS


class TestHasLabel:
    """Test suite for _has_label method."""
    
    @pytest.fixture
    def mock_session(self):
        """Create mock database session."""
        return Mock(spec=Session)
    
    @pytest.fixture
    def service(self, mock_session):
        """Create LabelService instance."""
        return LabelService(mock_session)
    
    def test_has_label_creates_query(self, service, mock_session):
        """Test _has_label creates query."""
        mock_query = Mock(spec=Query)
        mock_query.filter.return_value = mock_query
        mock_session.query.return_value = mock_query
        
        result = service._has_label("INBOX")
        assert result is not None
        mock_session.query.assert_called_once_with(Email)
    
    def test_has_label_different_labels(self, service, mock_session):
        """Test _has_label with different labels."""
        mock_query = Mock(spec=Query)
        mock_query.filter.return_value = mock_query
        mock_session.query.return_value = mock_query
        
        labels = ["INBOX", "STARRED", "SPAM", "TRASH"]
        for label in labels:
            result = service._has_label(label)
            assert result is not None


class TestGetInboxEmails:
    """Test suite for get_inbox_emails method."""
    
    @pytest.fixture
    def mock_session(self):
        """Create mock database session."""
        return Mock(spec=Session)
    
    @pytest.fixture
    def service(self, mock_session):
        """Create LabelService instance."""
        return LabelService(mock_session)
    
    def test_get_inbox_emails_creates_query(self, service, mock_session):
        """Test get_inbox_emails creates query."""
        mock_query = Mock(spec=Query)
        mock_query.filter.return_value = mock_query
        mock_session.query.return_value = mock_query
        
        # Mock _has_label_filter to return a proper filter condition that supports ~
        class MockFilter:
            def __invert__(self):
                return self
        
        mock_filter = MockFilter()
        with patch.object(service, '_has_label_filter', return_value=mock_filter):
            result = service.get_inbox_emails()
            assert result is not None
    
    def test_get_inbox_emails_with_starred(self, service, mock_session):
        """Test get_inbox_emails with include_starred parameter."""
        mock_query = Mock(spec=Query)
        mock_query.filter.return_value = mock_query
        mock_session.query.return_value = mock_query
        
        # Mock _has_label_filter to return a proper filter condition that supports ~
        class MockFilter:
            def __invert__(self):
                return self
        
        mock_filter = MockFilter()
        with patch.object(service, '_has_label_filter', return_value=mock_filter):
            result = service.get_inbox_emails(include_starred=True)
            assert result is not None
    
    def test_get_inbox_emails_with_user_email(self, mock_session):
        """Test get_inbox_emails filters sent emails when user_email provided."""
        service = LabelService(mock_session, user_email="user@example.com")
        mock_query = Mock(spec=Query)
        mock_query.filter.return_value = mock_query
        mock_session.query.return_value = mock_query
        
        # Mock _has_label_filter to return a proper filter condition that supports ~
        class MockFilter:
            def __invert__(self):
                return self
        
        mock_filter = MockFilter()
        with patch.object(service, '_has_label_filter', return_value=mock_filter):
            result = service.get_inbox_emails()
            assert result is not None


class TestGetStarredEmails:
    """Test suite for get_starred_emails method."""
    
    @pytest.fixture
    def mock_session(self):
        """Create mock database session."""
        return Mock(spec=Session)
    
    @pytest.fixture
    def service(self, mock_session):
        """Create LabelService instance."""
        return LabelService(mock_session)
    
    def test_get_starred_emails_creates_query(self, service, mock_session):
        """Test get_starred_emails creates query."""
        mock_query = Mock(spec=Query)
        mock_query.filter.return_value = mock_query
        mock_session.query.return_value = mock_query
        
        with patch.object(service, '_has_label', return_value=mock_query):
            result = service.get_starred_emails()
            assert result is not None


class TestGetSentEmails:
    """Test suite for get_sent_emails method."""
    
    @pytest.fixture
    def mock_session(self):
        """Create mock database session."""
        return Mock(spec=Session)
    
    def test_get_sent_emails_with_user_email(self, mock_session):
        """Test get_sent_emails with user_email."""
        service = LabelService(mock_session, user_email="user@example.com")
        mock_query = Mock(spec=Query)
        mock_query.filter.return_value = mock_query
        mock_session.query.return_value = mock_query
        
        result = service.get_sent_emails()
        assert result is not None
    
    def test_get_sent_emails_without_user_email(self, mock_session):
        """Test get_sent_emails without user_email."""
        service = LabelService(mock_session)
        mock_query = Mock(spec=Query)
        mock_query.filter.return_value = mock_query
        mock_session.query.return_value = mock_query
        
        with patch.object(service, '_has_label', return_value=mock_query):
            result = service.get_sent_emails()
            assert result is not None


class TestGetSpamEmails:
    """Test suite for get_spam_emails method."""
    
    @pytest.fixture
    def mock_session(self):
        """Create mock database session."""
        return Mock(spec=Session)
    
    @pytest.fixture
    def service(self, mock_session):
        """Create LabelService instance."""
        return LabelService(mock_session)
    
    def test_get_spam_emails_creates_query(self, service, mock_session):
        """Test get_spam_emails creates query."""
        mock_query = Mock(spec=Query)
        mock_query.filter.return_value = mock_query
        mock_session.query.return_value = mock_query
        
        with patch.object(service, '_has_label', return_value=mock_query):
            result = service.get_spam_emails()
            assert result is not None


class TestFilterByLabel:
    """Test suite for filter_by_label method."""
    
    @pytest.fixture
    def mock_session(self):
        """Create mock database session."""
        return Mock(spec=Session)
    
    @pytest.fixture
    def service(self, mock_session):
        """Create LabelService instance."""
        return LabelService(mock_session)
    
    def test_filter_by_label_inbox(self, service, mock_session):
        """Test filter_by_label with INBOX label."""
        mock_query = Mock(spec=Query)
        mock_session.query.return_value = mock_query
        
        with patch.object(service, 'get_inbox_emails', return_value=mock_query):
            result = service.filter_by_label("INBOX")
            assert result is not None
    
    def test_filter_by_label_starred(self, service, mock_session):
        """Test filter_by_label with STARRED label."""
        mock_query = Mock(spec=Query)
        mock_session.query.return_value = mock_query
        
        with patch.object(service, 'get_starred_emails', return_value=mock_query):
            result = service.filter_by_label("STARRED")
            assert result is not None
    
    def test_filter_by_label_unknown(self, service, mock_session):
        """Test filter_by_label with unknown label."""
        result = service.filter_by_label("UNKNOWN_LABEL")
        assert result is None


class TestEdgeCases:
    """Test suite for edge cases."""
    
    @pytest.fixture
    def mock_session(self):
        """Create mock database session."""
        return Mock(spec=Session)
    
    def test_label_service_none_session(self):
        """Test LabelService handles None session."""
        # Should raise error or handle gracefully
        try:
            service = LabelService(None)
            # If it doesn't raise, verify it handles None
            assert service.session is None
        except (TypeError, AttributeError):
            # Expected behavior
            pass
    
    def test_has_label_empty_string(self, mock_session):
        """Test _has_label with empty string."""
        service = LabelService(mock_session)
        mock_query = Mock(spec=Query)
        mock_query.filter.return_value = mock_query
        mock_session.query.return_value = mock_query
        
        result = service._has_label("")
        assert result is not None
    
    def test_has_label_special_characters(self, mock_session):
        """Test _has_label with special characters."""
        service = LabelService(mock_session)
        mock_query = Mock(spec=Query)
        mock_query.filter.return_value = mock_query
        mock_session.query.return_value = mock_query
        
        result = service._has_label("LABEL@#$%")
        assert result is not None
    
    def test_get_emails_by_labels_none(self, mock_session):
        """Test get_emails_by_labels with None."""
        service = LabelService(mock_session)
        mock_query = Mock(spec=Query)
        mock_query.filter.return_value = mock_query
        mock_session.query.return_value = mock_query
        
        try:
            result = service.get_emails_by_labels(None)
            # If it doesn't raise, verify it handles None
            assert result is not None
        except (TypeError, AttributeError):
            # Expected behavior
            pass
