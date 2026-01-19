"""
Simplified Test Module: UI Components (Testing core functionality without Streamlit context managers)

Tests against: Day 7 Phase 1 - UI Components Requirements
Coverage Target: Focus on testable functions
"""

import pytest
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime, timedelta

from src.models.email_models import Email
from src.ui.components import (
    format_email_date,
    apply_custom_css
)


class TestUIComponentsSimple:
    """Test suite for UI components (simplified - no Streamlit context manager tests)"""
    
    @patch('src.ui.components.st')
    def test_apply_custom_css(self, mock_st):
        """Test applying custom CSS"""
        apply_custom_css()
        mock_st.markdown.assert_called()
        # Verify CSS contains expected styling
        call_args = mock_st.markdown.call_args[0][0]
        assert "<style>" in call_args
    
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
        email = Email(
            id=1,
            gmail_id="test123",
            date=datetime.now() - timedelta(days=1)
        )
        
        result = format_email_date(email)
        assert len(result) > 0  # Should return formatted date
    
    @patch('src.ui.components.st')
    def test_render_chat_message_user(self, mock_st):
        """Test rendering user chat message"""
        from src.ui.components import render_chat_message
        
        render_chat_message("user", "Test user message")
        
        # Verify markdown was called
        assert mock_st.markdown.called
        call_args = mock_st.markdown.call_args[0][0]
        assert "user-message" in call_args or "Test user message" in call_args
    
    @patch('src.ui.components.st')
    def test_render_chat_message_assistant(self, mock_st):
        """Test rendering assistant chat message"""
        from src.ui.components import render_chat_message
        
        render_chat_message("assistant", "Test assistant message")
        
        assert mock_st.markdown.called
        call_args = mock_st.markdown.call_args[0][0]
        assert "assistant-message" in call_args or "Test assistant message" in call_args
    
    @patch('src.ui.components.st')
    def test_render_chat_message_with_sources(self, mock_st):
        """Test rendering chat message with sources"""
        from src.ui.components import render_chat_message
        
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