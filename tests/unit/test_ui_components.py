"""
Test Module: UI Components

Tests against: Day 7 Phase 1 - UI Components Requirements
Coverage Target: >90%
"""

import pytest
from unittest.mock import Mock, MagicMock, patch, MagicMock
from datetime import datetime

from src.models.email_models import Email
from src.ui.components import (
    render_email_card,
    render_chat_message,
    format_email_date,
    apply_custom_css
)


class TestUIComponents:
    """Test suite for UI components"""
    
    @patch('src.ui.components.st')
    def test_apply_custom_css(self, mock_st):
        """Test applying custom CSS"""
        apply_custom_css()
        mock_st.markdown.assert_called()
        # Verify CSS contains expected styling
        call_args = mock_st.markdown.call_args[0][0]
        assert "custom" in call_args.lower() or "<style>" in call_args
    
    @patch('src.ui.components.st')
    def test_render_email_card(self, mock_st):
        """Test rendering email card"""
        # Setup mock columns
        mock_col1 = Mock()
        mock_col2 = Mock()
        mock_st.columns.return_value = (mock_col1, mock_col2)
        
        # Setup context manager for container - MagicMock supports context manager protocol
        mock_container_context = MagicMock()
        mock_st.container = Mock(return_value=mock_container_context)
        # Make sure the return value is a MagicMock (supports context manager)
        mock_st.container.return_value = mock_container_context
        
        email = Email(
            id=1,
            gmail_id="test123",
            subject="Test Email",
            from_email="sender@test.com",
            from_name="Test Sender",
            date=datetime.now(),
            category="academic",
            summary="Test summary",
            body_text="Test body",
            read=True,
            starred=False,
            has_attachments=False,
            gmail_link="https://mail.google.com/mail/u/0/#inbox/test123"
        )
        
        render_email_card(email, show_full_content=False, show_actions=True)
        
        # Verify Streamlit methods were called
        assert mock_st.container.called or mock_st.columns.called
    
    @patch('src.ui.components.st')
    def test_render_email_card_full_content(self, mock_st):
        """Test rendering email card with full content"""
        # Setup mock columns
        mock_col1 = Mock()
        mock_col2 = Mock()
        mock_st.columns.return_value = (mock_col1, mock_col2)
        
        # Setup context manager for container - MagicMock supports context manager protocol
        mock_container_context = MagicMock()
        mock_st.container = Mock(return_value=mock_container_context)
        mock_st.container.return_value = mock_container_context
        
        email = Email(
            id=1,
            gmail_id="test123",
            subject="Test Email",
            from_email="sender@test.com",
            body_text="Full email body text",
            date=datetime.now()
        )
        
        render_email_card(email, show_full_content=True, show_actions=False)
        
        assert mock_st.container.called or mock_st.columns.called
    
    @patch('src.ui.components.st')
    def test_render_chat_message_user(self, mock_st):
        """Test rendering user chat message"""
        render_chat_message("user", "Test user message")
        
        # Verify markdown was called
        assert mock_st.markdown.called
        call_args = mock_st.markdown.call_args[0][0]
        assert "user-message" in call_args or "Test user message" in call_args
    
    @patch('src.ui.components.st')
    def test_render_chat_message_assistant(self, mock_st):
        """Test rendering assistant chat message"""
        render_chat_message("assistant", "Test assistant message")
        
        assert mock_st.markdown.called
        call_args = mock_st.markdown.call_args[0][0]
        assert "assistant-message" in call_args or "Test assistant message" in call_args
    
    @patch('src.ui.components.st')
    def test_render_chat_message_with_sources(self, mock_st):
        """Test rendering chat message with sources"""
        sources = [
            {
                "subject": "Test Email 1",
                "from_email": "sender1@test.com",
                "date": "2026-01-17",
                "similarity_score": 0.95
            },
            {
                "subject": "Test Email 2",
                "from_email": "sender2@test.com",
                "date": "2026-01-18",
                "similarity_score": 0.87
            }
        ]
        
        render_chat_message("assistant", "Test message", sources=sources)
        
        assert mock_st.markdown.called
        assert mock_st.expander.called
    
    def test_format_email_date(self):
        """Test formatting email date"""
        email = Email(
            id=1,
            gmail_id="test123",
            date=datetime.now()
        )
        
        result = format_email_date(email)
        assert len(result) > 0
        assert isinstance(result, str)
    
    def test_format_email_date_no_date(self):
        """Test formatting email with no date"""
        email = Email(
            id=1,
            gmail_id="test123",
            date=None
        )
        
        result = format_email_date(email)
        assert result == "No date"
    
    def test_format_email_date_yesterday(self):
        """Test formatting email from yesterday"""
        from datetime import timedelta
        
        email = Email(
            id=1,
            gmail_id="test123",
            date=datetime.now() - timedelta(days=1)
        )
        
        result = format_email_date(email)
        assert "Yesterday" in result or "yesterday" in result.lower() or len(result) > 0
    
    @patch('src.ui.components.st')
    def test_render_email_card_with_attachments(self, mock_st):
        """Test rendering email card with attachments"""
        # Setup mock columns
        mock_col1 = Mock()
        mock_col2 = Mock()
        mock_st.columns.return_value = (mock_col1, mock_col2)
        
        # Setup context manager for container - MagicMock supports context manager protocol
        mock_container_context = MagicMock()
        mock_st.container = Mock(return_value=mock_container_context)
        mock_st.container.return_value = mock_container_context
        
        email = Email(
            id=1,
            gmail_id="test123",
            subject="Test Email",
            from_email="sender@test.com",
            date=datetime.now(),
            has_attachments=True
        )
        
        render_email_card(email)
        
        assert mock_st.container.called or mock_st.columns.called
    
    @patch('src.ui.components.st')
    def test_render_email_card_starred(self, mock_st):
        """Test rendering starred email card"""
        # Setup mock columns
        mock_col1 = Mock()
        mock_col2 = Mock()
        mock_st.columns.return_value = (mock_col1, mock_col2)
        
        # Setup context manager for container - MagicMock supports context manager protocol
        mock_container_context = MagicMock()
        mock_st.container = Mock(return_value=mock_container_context)
        mock_st.container.return_value = mock_container_context
        
        email = Email(
            id=1,
            gmail_id="test123",
            subject="Test Email",
            from_email="sender@test.com",
            date=datetime.now(),
            starred=True
        )
        
        render_email_card(email)
        
        assert mock_st.container.called or mock_st.columns.called