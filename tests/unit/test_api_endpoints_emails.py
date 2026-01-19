"""
Comprehensive test suite for src/api/endpoints/emails.py.

Tests all email API endpoints with error handling, input validation, and edge cases.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from src.api.endpoints.emails import router
from src.models.email_models import Email
from src.api.schemas.responses import EmailResponse, EmailListResponse


class TestListEmails:
    """Test suite for list_emails endpoint."""
    
    @pytest.fixture
    def mock_db_session(self):
        """Create mock database session."""
        return Mock(spec=Session)
    
    @pytest.fixture
    def mock_user(self):
        """Create mock user credentials."""
        return Mock()
    
    @pytest.fixture
    def sample_emails(self):
        """Create sample email data."""
        return [
            Email(
                id=1,
                gmail_id="email1",
                subject="Test Email 1",
                from_email="sender1@example.com",
                date=datetime.now() - timedelta(days=1),
                read=False,
                starred=False
            ),
            Email(
                id=2,
                gmail_id="email2",
                subject="Test Email 2",
                from_email="sender2@example.com",
                date=datetime.now() - timedelta(days=2),
                read=True,
                starred=True
            )
        ]
    
    @pytest.mark.asyncio
    async def test_list_emails_basic(self, mock_db_session, mock_user, sample_emails):
        """Test basic list_emails functionality."""
        # Mock query chain
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.offset.return_value = mock_query
        mock_query.limit.return_value = mock_query
        mock_query.all.return_value = sample_emails
        mock_query.count.return_value = 2
        
        mock_db_session.query.return_value = mock_query
        
        # Import and test
        from src.api.endpoints.emails import list_emails
        
        with patch('src.api.endpoints.emails.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.emails.get_current_user', return_value=mock_user):
                result = await list_emails(
                    page=1,
                    limit=50,
                    db=mock_db_session,
                    current_user=mock_user
                )
        
        assert result is not None
    
    @pytest.mark.asyncio
    async def test_list_emails_with_category_filter(self, mock_db_session, mock_user):
        """Test list_emails with category filter."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.offset.return_value = mock_query
        mock_query.limit.return_value = mock_query
        mock_query.all.return_value = []
        mock_query.count.return_value = 0
        
        mock_db_session.query.return_value = mock_query
        
        from src.api.endpoints.emails import list_emails
        
        with patch('src.api.endpoints.emails.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.emails.get_current_user', return_value=mock_user):
                result = await list_emails(
                    page=1,
                    limit=50,
                    category="academic",
                    db=mock_db_session,
                    current_user=mock_user
                )
        
        assert result is not None
        mock_query.filter.assert_called()
    
    @pytest.mark.asyncio
    async def test_list_emails_with_search(self, mock_db_session, mock_user):
        """Test list_emails with search parameter."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.offset.return_value = mock_query
        mock_query.limit.return_value = mock_query
        mock_query.all.return_value = []
        mock_query.count.return_value = 0
        
        mock_db_session.query.return_value = mock_query
        
        from src.api.endpoints.emails import list_emails
        
        with patch('src.api.endpoints.emails.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.emails.get_current_user', return_value=mock_user):
                result = await list_emails(
                    page=1,
                    limit=50,
                    search="test",
                    db=mock_db_session,
                    current_user=mock_user
                )
        
        assert result is not None
    
    @pytest.mark.asyncio
    async def test_list_emails_with_date_filters(self, mock_db_session, mock_user):
        """Test list_emails with date filters."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.offset.return_value = mock_query
        mock_query.limit.return_value = mock_query
        mock_query.all.return_value = []
        mock_query.count.return_value = 0
        
        mock_db_session.query.return_value = mock_query
        
        from src.api.endpoints.emails import list_emails
        
        date_from = datetime.now() - timedelta(days=7)
        date_to = datetime.now()
        
        with patch('src.api.endpoints.emails.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.emails.get_current_user', return_value=mock_user):
                result = await list_emails(
                    page=1,
                    limit=50,
                    date_from=date_from,
                    date_to=date_to,
                    db=mock_db_session,
                    current_user=mock_user
                )
        
        assert result is not None
    
    @pytest.mark.asyncio
    async def test_list_emails_with_read_filter(self, mock_db_session, mock_user):
        """Test list_emails with read status filter."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.offset.return_value = mock_query
        mock_query.limit.return_value = mock_query
        mock_query.all.return_value = []
        mock_query.count.return_value = 0
        
        mock_db_session.query.return_value = mock_query
        
        from src.api.endpoints.emails import list_emails
        
        with patch('src.api.endpoints.emails.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.emails.get_current_user', return_value=mock_user):
                result = await list_emails(
                    page=1,
                    limit=50,
                    read=False,
                    db=mock_db_session,
                    current_user=mock_user
                )
        
        assert result is not None
    
    @pytest.mark.asyncio
    async def test_list_emails_with_starred_filter(self, mock_db_session, mock_user):
        """Test list_emails with starred filter."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.offset.return_value = mock_query
        mock_query.limit.return_value = mock_query
        mock_query.all.return_value = []
        mock_query.count.return_value = 0
        
        mock_db_session.query.return_value = mock_query
        
        from src.api.endpoints.emails import list_emails
        
        with patch('src.api.endpoints.emails.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.emails.get_current_user', return_value=mock_user):
                result = await list_emails(
                    page=1,
                    limit=50,
                    starred=True,
                    db=mock_db_session,
                    current_user=mock_user
                )
        
        assert result is not None
    
    @pytest.mark.asyncio
    async def test_list_emails_pagination(self, mock_db_session, mock_user):
        """Test list_emails pagination."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.offset.return_value = mock_query
        mock_query.limit.return_value = mock_query
        mock_query.all.return_value = []
        mock_query.count.return_value = 100
        
        mock_db_session.query.return_value = mock_query
        
        from src.api.endpoints.emails import list_emails
        
        with patch('src.api.endpoints.emails.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.emails.get_current_user', return_value=mock_user):
                result = await list_emails(
                    page=2,
                    limit=50,
                    db=mock_db_session,
                    current_user=mock_user
                )
        
        assert result is not None
        # Verify offset was called for pagination
        mock_query.offset.assert_called()
    
    @pytest.mark.asyncio
    async def test_list_emails_sorting(self, mock_db_session, mock_user):
        """Test list_emails with different sort options."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.offset.return_value = mock_query
        mock_query.limit.return_value = mock_query
        mock_query.all.return_value = []
        mock_query.count.return_value = 0
        
        mock_db_session.query.return_value = mock_query
        
        from src.api.endpoints.emails import list_emails
        
        sort_options = ["date", "subject", "from_email"]
        for sort_by in sort_options:
            with patch('src.api.endpoints.emails.get_db_session', return_value=mock_db_session):
                with patch('src.api.endpoints.emails.get_current_user', return_value=mock_user):
                    result = await list_emails(
                        page=1,
                        limit=50,
                        sort_by=sort_by,
                        sort_order="asc",
                        db=mock_db_session,
                        current_user=mock_user
                    )
            assert result is not None
    
    @pytest.mark.asyncio
    async def test_list_emails_database_error(self, mock_db_session, mock_user):
        """Test list_emails handles database errors."""
        mock_db_session.query.side_effect = Exception("Database error")
        
        from src.api.endpoints.emails import list_emails
        
        with patch('src.api.endpoints.emails.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.emails.get_current_user', return_value=mock_user):
                with pytest.raises(Exception):
                    await list_emails(
                        page=1,
                        limit=50,
                        db=mock_db_session,
                        current_user=mock_user
                    )


class TestGetEmail:
    """Test suite for get_email endpoint."""
    
    @pytest.fixture
    def mock_db_session(self):
        """Create mock database session."""
        return Mock(spec=Session)
    
    @pytest.fixture
    def mock_user(self):
        """Create mock user credentials."""
        return Mock()
    
    @pytest.mark.asyncio
    async def test_get_email_success(self, mock_db_session, mock_user):
        """Test get_email with valid email ID."""
        sample_email = Email(
            id=1,
            gmail_id="email1",
            subject="Test Email",
            from_email="sender@example.com",
            date=datetime.now()
        )
        
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.first.return_value = sample_email
        mock_db_session.query.return_value = mock_query
        
        from src.api.endpoints.emails import get_email
        
        with patch('src.api.endpoints.emails.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.emails.get_current_user', return_value=mock_user):
                result = await get_email(
                    email_id=1,
                    db=mock_db_session,
                    current_user=mock_user
                )
        
        assert result is not None
    
    @pytest.mark.asyncio
    async def test_get_email_not_found(self, mock_db_session, mock_user):
        """Test get_email with non-existent email ID."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.first.return_value = None
        mock_db_session.query.return_value = mock_query
        
        from src.api.endpoints.emails import get_email
        
        with patch('src.api.endpoints.emails.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.emails.get_current_user', return_value=mock_user):
                with pytest.raises(HTTPException) as exc_info:
                    await get_email(
                        email_id=999,
                        db=mock_db_session,
                        current_user=mock_user
                    )
                assert exc_info.value.status_code == 404


class TestSearchEmails:
    """Test suite for search_emails endpoint."""
    
    @pytest.fixture
    def mock_db_session(self):
        """Create mock database session."""
        return Mock(spec=Session)
    
    @pytest.fixture
    def mock_user(self):
        """Create mock user credentials."""
        return Mock()
    
    @pytest.mark.asyncio
    async def test_search_emails_basic(self, mock_db_session, mock_user):
        """Test basic search_emails functionality."""
        from src.api.endpoints.emails import search_emails
        from src.api.schemas.requests import EmailSearchRequest
        
        request = EmailSearchRequest(query="test query")
        
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.all.return_value = []
        mock_db_session.query.return_value = mock_query
        
        with patch('src.api.endpoints.emails.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.emails.get_current_user', return_value=mock_user):
                result = await search_emails(
                    request=request,
                    db=mock_db_session,
                    current_user=mock_user
                )
        
        assert result is not None
    
    @pytest.mark.asyncio
    async def test_search_emails_empty_query(self, mock_db_session, mock_user):
        """Test search_emails with empty query."""
        from src.api.endpoints.emails import search_emails
        from src.api.schemas.requests import EmailSearchRequest
        
        request = EmailSearchRequest(query="")
        
        with patch('src.api.endpoints.emails.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.emails.get_current_user', return_value=mock_user):
                with pytest.raises(HTTPException) as exc_info:
                    await search_emails(
                        request=request,
                        db=mock_db_session,
                        current_user=mock_user
                    )
                assert exc_info.value.status_code == 422


class TestEdgeCases:
    """Test suite for edge cases."""
    
    @pytest.fixture
    def mock_db_session(self):
        """Create mock database session."""
        return Mock(spec=Session)
    
    @pytest.fixture
    def mock_user(self):
        """Create mock user credentials."""
        return Mock()
    
    @pytest.mark.asyncio
    async def test_list_emails_max_limit(self, mock_db_session, mock_user):
        """Test list_emails with maximum limit."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.offset.return_value = mock_query
        mock_query.limit.return_value = mock_query
        mock_query.all.return_value = []
        mock_query.count.return_value = 0
        
        mock_db_session.query.return_value = mock_query
        
        from src.api.endpoints.emails import list_emails
        
        with patch('src.api.endpoints.emails.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.emails.get_current_user', return_value=mock_user):
                result = await list_emails(
                    page=1,
                    limit=100,  # Max limit
                    db=mock_db_session,
                    current_user=mock_user
                )
        
        assert result is not None
    
    @pytest.mark.asyncio
    async def test_list_emails_special_characters_in_search(self, mock_db_session, mock_user):
        """Test list_emails with special characters in search."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.offset.return_value = mock_query
        mock_query.limit.return_value = mock_query
        mock_query.all.return_value = []
        mock_query.count.return_value = 0
        
        mock_db_session.query.return_value = mock_query
        
        from src.api.endpoints.emails import list_emails
        
        with patch('src.api.endpoints.emails.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.emails.get_current_user', return_value=mock_user):
                result = await list_emails(
                    page=1,
                    limit=50,
                    search="test@#$%^&*()",
                    db=mock_db_session,
                    current_user=mock_user
                )
        
        assert result is not None
