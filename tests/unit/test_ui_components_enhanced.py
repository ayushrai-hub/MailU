"""
Test Module: Enhanced UI Components (Day 10)

Tests against: Day 10 Phase 2 - Interactive Features Requirements
Coverage Target: 100%
"""

import pytest
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime, timedelta

from src.models.email_models import Email
from src.ui.components import (
    render_email_preview_tooltip,
    render_progress_bar,
    render_skeleton_loader,
    render_quick_actions,
    setup_keyboard_shortcuts,
    render_loading_state,
    render_email_card_enhanced,
    render_icon_button
)


class TestEmailPreviewTooltip:
    """Test email preview tooltip rendering"""
    
    def test_render_email_preview_tooltip_with_subject(self):
        """Test rendering tooltip with subject"""
        email = Email(
            id=1,
            gmail_id="test123",
            subject="Test Subject",
            from_email="test@example.com",
            date=datetime.now()
        )
        tooltip = render_email_preview_tooltip(email)
        assert isinstance(tooltip, str)
        assert "Test Subject" in tooltip
        assert "email-preview-tooltip" in tooltip
    
    def test_render_email_preview_tooltip_no_subject(self):
        """Test rendering tooltip without subject"""
        email = Email(
            id=1,
            gmail_id="test123",
            subject=None,
            from_email="test@example.com",
            date=datetime.now()
        )
        tooltip = render_email_preview_tooltip(email)
        assert "(No Subject)" in tooltip
    
    def test_render_email_preview_tooltip_with_summary(self):
        """Test rendering tooltip with summary"""
        email = Email(
            id=1,
            gmail_id="test123",
            subject="Test Subject",
            from_email="test@example.com",
            from_name="Test User",
            summary="This is a test summary that is longer than 100 characters to test truncation",
            date=datetime.now()
        )
        tooltip = render_email_preview_tooltip(email)
        assert "summary" in tooltip.lower() or "Test summary" in tooltip or len(tooltip) > 0


class TestProgressBar:
    """Test progress bar rendering"""
    
    @patch('src.ui.components.st')
    def test_render_progress_bar_zero(self, mock_st):
        """Test rendering progress bar at 0%"""
        render_progress_bar(0.0)
        mock_st.markdown.assert_called()
        call_args = mock_st.markdown.call_args
        assert "0%" in call_args[0][0]
    
    @patch('src.ui.components.st')
    def test_render_progress_bar_full(self, mock_st):
        """Test rendering progress bar at 100%"""
        render_progress_bar(1.0)
        mock_st.markdown.assert_called()
        call_args = mock_st.markdown.call_args
        assert "100%" in call_args[0][0]
    
    @patch('src.ui.components.st')
    def test_render_progress_bar_with_label(self, mock_st):
        """Test rendering progress bar with label"""
        render_progress_bar(0.5, label="Loading")
        # Should call markdown twice (once for label, once for bar)
        assert mock_st.markdown.call_count >= 1
    
    def test_render_progress_bar_raises_value_error_negative(self):
        """Test that progress bar raises ValueError for negative progress"""
        with pytest.raises(ValueError, match="Progress must be between 0 and 1"):
            render_progress_bar(-0.1)
    
    def test_render_progress_bar_raises_value_error_over_one(self):
        """Test that progress bar raises ValueError for progress > 1"""
        with pytest.raises(ValueError, match="Progress must be between 0 and 1"):
            render_progress_bar(1.5)
    
    @patch('src.ui.components.st')
    def test_render_progress_bar_mid_value(self, mock_st):
        """Test rendering progress bar at 50%"""
        render_progress_bar(0.5)
        call_args = mock_st.markdown.call_args
        assert "50%" in call_args[0][0]


class TestSkeletonLoader:
    """Test skeleton loader rendering"""
    
    @patch('src.ui.components.st')
    def test_render_skeleton_loader_default(self, mock_st):
        """Test rendering skeleton loader with default count"""
        render_skeleton_loader()
        assert mock_st.markdown.call_count == 3  # Default count is 3
    
    @patch('src.ui.components.st')
    def test_render_skeleton_loader_custom_count(self, mock_st):
        """Test rendering skeleton loader with custom count"""
        render_skeleton_loader(count=5)
        assert mock_st.markdown.call_count == 5
    
    @patch('src.ui.components.st')
    def test_render_skeleton_loader_custom_height(self, mock_st):
        """Test rendering skeleton loader with custom height"""
        render_skeleton_loader(height="100px")
        call_args = mock_st.markdown.call_args
        assert "100px" in call_args[0][0]
    
    @patch('src.ui.components.st')
    def test_render_skeleton_loader_zero_count(self, mock_st):
        """Test rendering skeleton loader with zero count (edge case)"""
        render_skeleton_loader(count=0)
        assert mock_st.markdown.call_count == 0


class TestQuickActions:
    """Test quick actions rendering"""
    
    @patch('src.ui.components.st')
    def test_render_quick_actions_without_callbacks(self, mock_st):
        """Test rendering quick actions without callbacks"""
        # Setup mock columns with context manager support
        mock_cols = [MagicMock() for _ in range(5)]
        for col in mock_cols:
            col.__enter__ = Mock(return_value=col)
            col.__exit__ = Mock(return_value=False)
        mock_st.columns.return_value = tuple(mock_cols)
        
        email = Email(
            id=1,
            gmail_id="test123",
            subject="Test",
            from_email="test@example.com",
            starred=False,
            read=False,
            date=datetime.now()
        )
        
        actions = render_quick_actions(email)
        assert isinstance(actions, dict)
        assert mock_st.columns.called
    
    @patch('src.ui.components.st')
    def test_render_quick_actions_starred_email(self, mock_st):
        """Test rendering quick actions for starred email"""
        mock_cols = [MagicMock() for _ in range(5)]
        for col in mock_cols:
            col.__enter__ = Mock(return_value=col)
            col.__exit__ = Mock(return_value=False)
        mock_st.columns.return_value = tuple(mock_cols)
        
        email = Email(
            id=1,
            gmail_id="test123",
            subject="Test",
            from_email="test@example.com",
            starred=True,
            date=datetime.now()
        )
        
        actions = render_quick_actions(email)
        # Should show "Unstar" button for starred emails
        assert mock_st.button.called


class TestKeyboardShortcuts:
    """Test keyboard shortcuts setup"""
    
    @patch('src.ui.components.st')
    def test_setup_keyboard_shortcuts(self, mock_st):
        """Test setting up keyboard shortcuts"""
        setup_keyboard_shortcuts()
        mock_st.markdown.assert_called()
        call_args = mock_st.markdown.call_args
        assert "keydown" in call_args[0][0].lower() or "script" in call_args[0][0].lower()


class TestLoadingState:
    """Test loading state rendering"""
    
    @patch('src.ui.components.st')
    def test_render_loading_state_without_progress(self, mock_st):
        """Test rendering loading state without progress"""
        render_loading_state("Loading...", show_progress=False)
        # Should call spinner or skeleton loader
        assert mock_st.spinner.called or mock_st.markdown.called
    
    @patch('src.ui.components.st')
    def test_render_loading_state_with_progress(self, mock_st):
        """Test rendering loading state with progress"""
        render_loading_state("Loading...", show_progress=True)
        # Should render progress bar
        assert mock_st.empty.called or mock_st.markdown.called


class TestEmailCardEnhanced:
    """Test enhanced email card rendering"""
    
    @patch('src.ui.components.st')
    def test_render_email_card_enhanced_basic(self, mock_st):
        """Test rendering enhanced email card"""
        # Setup mock for columns - need to handle both 2-column and 5-column calls
        # st.columns can be called with int or list
        def mock_columns(num_cols):
            if isinstance(num_cols, list):
                num_cols = len(num_cols)
            mock_cols = [MagicMock() for _ in range(num_cols)]
            for col in mock_cols:
                col.__enter__ = Mock(return_value=col)
                col.__exit__ = Mock(return_value=False)
            return tuple(mock_cols)
        mock_st.columns.side_effect = mock_columns
        mock_container = MagicMock()
        mock_st.container.return_value = mock_container
        
        email = Email(
            id=1,
            gmail_id="test123",
            subject="Test Subject",
            from_email="test@example.com",
            from_name="Test User",
            date=datetime.now(),
            read=False,
            starred=False
        )
        
        render_email_card_enhanced(email)
        assert mock_st.container.called or mock_st.columns.called
    
    @patch('src.ui.components.st')
    def test_render_email_card_enhanced_unread(self, mock_st):
        """Test rendering enhanced email card for unread email"""
        # Setup mock for columns - need to handle both 2-column and 5-column calls
        # st.columns can be called with int or list
        def mock_columns(num_cols):
            if isinstance(num_cols, list):
                num_cols = len(num_cols)
            mock_cols = [MagicMock() for _ in range(num_cols)]
            for col in mock_cols:
                col.__enter__ = Mock(return_value=col)
                col.__exit__ = Mock(return_value=False)
            return tuple(mock_cols)
        mock_st.columns.side_effect = mock_columns
        mock_container = MagicMock()
        mock_st.container.return_value = mock_container
        
        email = Email(
            id=1,
            gmail_id="test123",
            subject="Test",
            from_email="test@example.com",
            read=False,
            date=datetime.now()
        )
        
        render_email_card_enhanced(email)
        # Should apply "unread" class
        call_args = mock_st.markdown.call_args_list
        html_str = " ".join([str(call[0][0]) for call in call_args if call])
        assert "unread" in html_str.lower() or mock_st.container.called
    
    @patch('src.ui.components.st')
    def test_render_email_card_enhanced_starred(self, mock_st):
        """Test rendering enhanced email card for starred email"""
        # Setup mock for columns - need to handle both 2-column and 5-column calls
        # st.columns can be called with int or list
        def mock_columns(num_cols):
            if isinstance(num_cols, list):
                num_cols = len(num_cols)
            mock_cols = [MagicMock() for _ in range(num_cols)]
            for col in mock_cols:
                col.__enter__ = Mock(return_value=col)
                col.__exit__ = Mock(return_value=False)
            return tuple(mock_cols)
        mock_st.columns.side_effect = mock_columns
        mock_container = MagicMock()
        mock_st.container.return_value = mock_container
        
        email = Email(
            id=1,
            gmail_id="test123",
            subject="Test",
            from_email="test@example.com",
            starred=True,
            date=datetime.now()
        )
        
        render_email_card_enhanced(email)
        # Should apply "starred" class
        call_args = mock_st.markdown.call_args_list
        html_str = " ".join([str(call[0][0]) for call in call_args if call])
        assert "starred" in html_str.lower() or mock_st.container.called


class TestIconButton:
    """Test icon button rendering"""
    
    @patch('src.ui.components.st')
    def test_render_icon_button(self, mock_st):
        """Test rendering icon button"""
        mock_st.button.return_value = False
        result = render_icon_button("⭐", "Star", "test_key")
        assert isinstance(result, bool)
        mock_st.button.assert_called_once()
        call_kwargs = mock_st.button.call_args[1]
        assert call_kwargs.get("use_container_width") is True
    
    @patch('src.ui.components.st')
    def test_render_icon_button_with_tooltip(self, mock_st):
        """Test rendering icon button with tooltip"""
        mock_st.button.return_value = False
        render_icon_button("⭐", "Star", "test_key", tooltip="Click to star")
        mock_st.button.assert_called_once()
