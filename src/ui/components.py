"""
Reusable UI components for MailU Streamlit interface.

This module provides enhanced UI components with:
- Professional styling and theming
- Interactive features (tooltips, quick actions, keyboard shortcuts)
- Loading states and progress indicators
- Accessibility improvements
"""

import streamlit as st
import logging
from typing import Optional, Dict, Any, List, Callable

from src.models.email_models import Email
from src.ui.styles import apply_custom_css as apply_styles_css

logger = logging.getLogger(__name__)


# ============================================================================
# Core UI Component Classes (per implementation prompt)
# ============================================================================

class Header:
    """Header component for MailU application."""
    
    @staticmethod
    def render() -> None:
        """Render the application header."""
        st.title("📧 MailU")
        st.markdown("---")


class Sidebar:
    """Sidebar navigation component for MailU application."""
    
    @staticmethod
    def render() -> None:
        """Render the sidebar navigation."""
        with st.sidebar:
            st.title("📧 MailU")
            st.markdown("---")
            
            # Navigation
            page = st.radio(
                "Navigation",
                options=["🏠 Dashboard", "📧 Browse Emails", "💬 Chat", "📊 Reports"],
                index=0 if st.session_state.get("current_page", "Dashboard") == "Dashboard" else
                      1 if st.session_state.get("current_page") == "Browse Emails" else
                      2 if st.session_state.get("current_page") == "Chat" else 3
            )
            
            st.session_state.current_page = page.replace("🏠 ", "").replace("📧 ", "").replace("💬 ", "").replace("📊 ", "")
            
            st.markdown("---")
            
            # Service refresh button
            if st.button("🔄 Refresh Services"):
                if "services" in st.session_state:
                    st.session_state.services = None
                if "initialized" in st.session_state:
                    st.session_state.initialized = False
                st.rerun()


class ErrorMessage:
    """Error message display component."""
    
    @staticmethod
    def render(error_message: str) -> None:
        """
        Render an error message to the user.
        
        Args:
            error_message: Error message to display
        """
        st.error(f"❌ {error_message}")
        st.info("Please try again or contact support if the issue persists.")


# ============================================================================
# Error Handling Helper (per implementation prompt)
# ============================================================================

def safe_operation(operation: Callable, error_message: str = "An error occurred") -> Optional[Any]:
    """
    Safely execute an operation with error handling.
    
    This function wraps operations in try-except blocks and provides
    user-friendly error messages.
    
    Args:
        operation: Callable operation to execute
        error_message: Custom error message to display on failure
        
    Returns:
        Result of the operation, or None if error occurred
    """
    try:
        return operation()
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        ErrorMessage.render(f"{error_message}: {str(e)}")
        return None


# ============================================================================
# Existing Components
# ============================================================================

def apply_custom_css() -> None:
    """Apply custom CSS styling to the Streamlit app."""
    apply_styles_css()


def render_email_card(
    email: Email,
    show_full_content: bool = False,
    show_actions: bool = True
) -> None:
    """
    Render an email card component.
    
    Args:
        email: Email object to display
        show_full_content: Whether to show full email content
        show_actions: Whether to show action buttons
    """
    # Card container
    with st.container():
        col1, col2 = st.columns([4, 1])
        
        with col1:
            # Email header
            st.markdown(f"**From:** {email.from_name or email.from_email}")
            if email.from_name:
                st.markdown(f"*{email.from_email}*")
            
            st.markdown(f"**Subject:** {email.subject or '(No Subject)'}")
            
            # Date
            if email.date:
                date_str = email.date.strftime("%Y-%m-%d %H:%M") if isinstance(email.date, datetime) else str(email.date)
                st.markdown(f"*Date: {date_str}*")
            
            # Category badge
            if email.category:
                st.markdown(f"**Category:** {email.category}")
            
            # Status badges
            status_badges = []
            if email.read:
                status_badges.append("✅ Read")
            if email.starred:
                status_badges.append("⭐ Starred")
            if email.has_attachments:
                status_badges.append("📎 Attachments")
            
            if status_badges:
                st.markdown(" | ".join(status_badges))
            
            # Summary
            if email.summary:
                with st.expander("Summary"):
                    st.markdown(email.summary)
            
            # Full content
            if show_full_content and email.body_text:
                with st.expander("Full Content"):
                    st.text_area("Body", email.body_text, height=200, disabled=True, key=f"body_{email.id}")
        
        with col2:
            # Action buttons
            if show_actions:
                if email.gmail_link:
                    st.link_button("📧 Gmail", email.gmail_link)
                
                # Email actions (placeholder - would need backend integration)
                if st.button("📌 Star", key=f"star_{email.id}"):
                    st.info("Star functionality requires backend integration")
                
                if st.button("📬 Mark Read", key=f"read_{email.id}"):
                    st.info("Mark read functionality requires backend integration")
        
        st.divider()


def render_loading_spinner(message: str = "Loading...") -> None:
    """
    Render a loading spinner component.
    
    Args:
        message: Loading message to display
    """
    st.spinner(message)


def format_email_date(email: Email) -> str:
    """
    Format email date for display.
    
    Args:
        email: Email object
        
    Returns:
        Formatted date string
    """
    if not email.date:
        return "No date"
    
    if isinstance(email.date, datetime):
        now = datetime.now()
        delta = now - email.date.replace(tzinfo=None) if email.date.tzinfo else now - email.date
        
        if delta.days == 0:
            return f"Today {email.date.strftime('%H:%M')}"
        elif delta.days == 1:
            return f"Yesterday {email.date.strftime('%H:%M')}"
        elif delta.days < 7:
            return email.date.strftime("%A %H:%M")
        else:
            return email.date.strftime("%Y-%m-%d")
    
    return str(email.date)


def render_chat_message(
    role: str,
    content: str,
    sources: Optional[list] = None
) -> None:
    """
    Render a chat message component.
    
    Args:
        role: Message role ('user' or 'assistant')
        content: Message content
        sources: Optional list of source emails
    """
    if role == "user":
        st.markdown(f'<div class="user-message">{content}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="assistant-message">{content}</div>', unsafe_allow_html=True)
        
        # Show sources if available
        if sources:
            with st.expander("📚 Sources", expanded=False):
                st.markdown("**Email sources used to generate this response:**")
                st.markdown("---")
                for i, source in enumerate(sources, 1):
                    subject = source.get("subject", "No Subject")
                    from_email = source.get("from_email", "Unknown")
                    from_name = source.get("from_name", "")
                    date = source.get("date", "")
                    score = source.get("similarity_score", 0.0)
                    gmail_link = source.get("gmail_link", "")
                    
                    # Format date if it's a datetime object
                    if date and hasattr(date, 'strftime'):
                        date_str = date.strftime("%Y-%m-%d %H:%M")
                    elif date:
                        date_str = str(date)
                    else:
                        date_str = "Unknown date"
                    
                    # Display source with formatting
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        display_name = from_name if from_name else from_email
                        st.markdown(f"**{i}. {subject}**")
                        st.markdown(f"📧 {display_name} ({from_email})")
                        st.markdown(f"📅 {date_str} | 🎯 Relevance: {score:.1%}")
                    with col2:
                        if gmail_link:
                            st.link_button("🔗 Open in Gmail", gmail_link, key=f"source_link_{i}")
                        else:
                            st.markdown("_No link_")
                    
                    if i < len(sources):
                        st.markdown("---")


def render_search_filters(
    categories: list,
    senders: Optional[list] = None
) -> Dict[str, Any]:
    """
    Render search filter components.
    
    Args:
        categories: List of available categories
        senders: Optional list of senders
        
    Returns:
        Dictionary with filter values
    """
    filters = {}
    
    with st.sidebar.expander("🔍 Filters", expanded=False):
        # Category filter
        selected_categories = st.multiselect(
            "Categories",
            options=categories,
            default=None,
            key="filter_categories"
        )
        filters["categories"] = selected_categories if selected_categories else None
        
        # Date range filter
        date_range = st.date_input(
            "Date Range",
            value=None,
            key="filter_date_range"
        )
        filters["date_range"] = date_range if isinstance(date_range, tuple) and len(date_range) == 2 else None
        
        # Sender filter
        if senders:
            selected_sender = st.selectbox(
                "Sender",
                options=["All"] + senders,
                key="filter_sender"
            )
            filters["sender"] = selected_sender if selected_sender != "All" else None
        else:
            sender_input = st.text_input("Sender Email", key="filter_sender_input")
            filters["sender"] = sender_input if sender_input else None
    
    return filters


def render_email_preview_tooltip(email: Email) -> str:
    """
    Generate HTML for email preview tooltip.
    
    Args:
        email: Email object to preview
        
    Returns:
        HTML string for tooltip
    """
    preview_html = f"""
    <div class="email-preview-tooltip">
        <strong>{email.subject or '(No Subject)'}</strong><br>
        <small>From: {email.from_name or email.from_email}</small><br>
        <small>Date: {format_email_date(email)}</small>
        {f'<br><small>{email.summary[:100]}...</small>' if email.summary else ''}
    </div>
    """
    return preview_html


def render_progress_bar(progress: float, label: Optional[str] = None) -> None:
    """
    Render a progress bar component.
    
    Args:
        progress: Progress value between 0 and 1
        label: Optional label for the progress bar
    """
    if not (0 <= progress <= 1):
        raise ValueError("Progress must be between 0 and 1")
    
    progress_percent = int(progress * 100)
    
    if label:
        st.markdown(f"**{label}**")
    
    st.markdown(
        f"""
        <div class="progress-bar">
            <div class="progress-bar-fill" style="width: {progress_percent}%"></div>
        </div>
        <p style="text-align: center; margin-top: 0.25rem; font-size: 0.875rem;">
            {progress_percent}%
        </p>
        """,
        unsafe_allow_html=True
    )


def render_skeleton_loader(count: int = 3, height: str = "60px") -> None:
    """
    Render skeleton loaders for content placeholders.
    
    Args:
        count: Number of skeleton items to render
        height: Height of each skeleton item
    """
    for i in range(count):
        st.markdown(
            f'<div class="skeleton" style="height: {height};"></div>',
            unsafe_allow_html=True
        )


def render_quick_actions(
    email: Email,
    on_star: Optional[Callable] = None,
    on_archive: Optional[Callable] = None,
    on_delete: Optional[Callable] = None,
    on_mark_read: Optional[Callable] = None,
    on_change_category: Optional[Callable] = None
) -> Dict[str, bool]:
    """
    Render quick action buttons for an email.
    
    Args:
        email: Email object
        on_star: Callback function for star action
        on_archive: Callback function for archive action
        on_delete: Callback function for delete action
        on_mark_read: Callback function for mark read action
        on_change_category: Callback function for category change
        
    Returns:
        Dictionary with action results
    """
    actions = {}
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        star_label = "⭐ Unstar" if email.starred else "⭐ Star"
        if st.button(star_label, key=f"quick_star_{email.id}", use_container_width=True):
            if on_star:
                try:
                    on_star(email)
                    actions["starred"] = True
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to star email: {e}")
            else:
                st.info("Star functionality requires backend integration")
    
    with col2:
        if st.button("📬 Read" if not email.read else "📭 Unread", 
                     key=f"quick_read_{email.id}", use_container_width=True):
            if on_mark_read:
                try:
                    on_mark_read(email)
                    actions["read"] = True
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to mark email: {e}")
            else:
                st.info("Mark read functionality requires backend integration")
    
    with col3:
        if st.button("📦 Archive", key=f"quick_archive_{email.id}", use_container_width=True):
            if on_archive:
                try:
                    on_archive(email)
                    actions["archived"] = True
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to archive email: {e}")
            else:
                st.info("Archive functionality requires backend integration")
    
    with col4:
        if st.button("🗑️ Delete", key=f"quick_delete_{email.id}", use_container_width=True):
            if on_delete:
                # Confirmation dialog
                if st.session_state.get(f"confirm_delete_{email.id}", False):
                    try:
                        on_delete(email)
                        actions["deleted"] = True
                        st.success("Email deleted")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Failed to delete email: {e}")
                else:
                    st.session_state[f"confirm_delete_{email.id}"] = True
                    st.warning("Click again to confirm deletion")
            else:
                st.info("Delete functionality requires backend integration")
    
    with col5:
        if email.category:
            categories = ["academic", "work", "personal", "spam", "newsletter"]
            current_category = email.category
            new_category = st.selectbox(
                "Category",
                options=[current_category] + [c for c in categories if c != current_category],
                key=f"quick_category_{email.id}",
                label_visibility="collapsed"
            )
            if new_category != current_category and on_change_category:
                try:
                    on_change_category(email, new_category)
                    actions["category_changed"] = True
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to change category: {e}")
    
    return actions


def setup_keyboard_shortcuts() -> None:
    """
    Setup keyboard shortcuts for the application.
    Note: Streamlit doesn't natively support keyboard shortcuts,
    but this function provides documentation and can be used with
    JavaScript injection if needed.
    """
    keyboard_shortcuts_html = """
    <script>
    document.addEventListener('keydown', function(e) {
        // Press '/' to focus search (if implemented)
        if (e.key === '/' && e.target.tagName !== 'INPUT' && e.target.tagName !== 'TEXTAREA') {
            e.preventDefault();
            // Focus search input if available
            const searchInput = document.querySelector('input[placeholder*="Search"]');
            if (searchInput) {
                searchInput.focus();
            }
        }
        
        // Press 'Esc' to close modals/expanders (if implemented)
        if (e.key === 'Escape') {
            // Close any open expanders
            const expanders = document.querySelectorAll('[data-testid="stExpander"]');
            expanders.forEach(expander => {
                const details = expander.querySelector('details');
                if (details && details.open) {
                    details.open = false;
                }
            });
        }
    });
    </script>
    """
    st.markdown(keyboard_shortcuts_html, unsafe_allow_html=True)


def render_loading_state(message: str = "Loading...", show_progress: bool = False) -> None:
    """
    Render a loading state with spinner and optional progress.
    
    Args:
        message: Loading message
        show_progress: Whether to show progress bar
    """
    if show_progress:
        progress_placeholder = st.empty()
        with progress_placeholder.container():
            render_skeleton_loader(count=3)
            render_progress_bar(0.0, label=message)
    else:
        with st.spinner(message):
            render_skeleton_loader(count=3)


def render_email_card_enhanced(
    email: Email,
    show_full_content: bool = False,
    show_actions: bool = True,
    show_preview: bool = True,
    on_star: Optional[Callable] = None,
    on_archive: Optional[Callable] = None,
    on_delete: Optional[Callable] = None,
    on_mark_read: Optional[Callable] = None
) -> None:
    """
    Render an enhanced email card with better styling and interactive features.
    
    Args:
        email: Email object to display
        show_full_content: Whether to show full email content
        show_actions: Whether to show action buttons
        show_preview: Whether to show preview tooltip on hover
        on_star: Callback for star action
        on_archive: Callback for archive action
        on_delete: Callback for delete action
        on_mark_read: Callback for mark read action
    """
    # Determine card classes based on email state
    card_classes = ["email-card", "fade-in"]
    if not email.read:
        card_classes.append("unread")
    if email.starred:
        card_classes.append("starred")
    
    card_class_str = " ".join(card_classes)
    
    with st.container():
        # Email card with enhanced styling
        st.markdown(f'<div class="{card_class_str}">', unsafe_allow_html=True)
        
        col1, col2 = st.columns([4, 1])
        
        with col1:
            # Email header with icons
            sender_display = f"📧 **{email.from_name or email.from_email}**"
            if email.from_name:
                sender_display += f"<br><small>*{email.from_email}*</small>"
            st.markdown(sender_display, unsafe_allow_html=True)
            
            # Subject with icon
            subject_icon = "📌" if email.starred else "📨"
            st.markdown(f"{subject_icon} **Subject:** {email.subject or '(No Subject)'}")
            
            # Date with formatted display
            if email.date:
                date_str = format_email_date(email)
                st.markdown(f"🕒 *{date_str}*")
            
            # Category badge with styling
            if email.category:
                st.markdown(
                    f'<span class="badge badge-primary">🏷️ {email.category}</span>',
                    unsafe_allow_html=True
                )
            
            # Status badges with improved styling
            status_badges_html = []
            if email.read:
                status_badges_html.append('<span class="badge badge-success">✅ Read</span>')
            else:
                status_badges_html.append('<span class="badge badge-warning">📬 Unread</span>')
            if email.starred:
                status_badges_html.append('<span class="badge">⭐ Starred</span>')
            if email.has_attachments:
                status_badges_html.append('<span class="badge">📎 Attachments</span>')
            
            if status_badges_html:
                st.markdown(" ".join(status_badges_html), unsafe_allow_html=True)
            
            # Preview tooltip (shown in title attribute)
            if show_preview:
                preview_text = f"{email.subject or '(No Subject)'}\nFrom: {email.from_name or email.from_email}\n"
                if email.summary:
                    preview_text += f"{email.summary[:100]}..."
                # Note: HTML title attribute provides native tooltip
                st.markdown(
                    f'<div title="{preview_text.replace(chr(10), " ").replace(chr(34), "&quot;")}">',
                    unsafe_allow_html=True
                )
            
            # Summary with expander
            if email.summary:
                with st.expander("📋 Summary", expanded=False):
                    st.markdown(email.summary)
            
            # Full content
            if show_full_content and email.body_text:
                with st.expander("📄 Full Content", expanded=False):
                    st.text_area(
                        "Body",
                        email.body_text,
                        height=200,
                        disabled=True,
                        key=f"body_{email.id}"
                    )
            
            if show_preview:
                st.markdown("</div>", unsafe_allow_html=True)
        
        with col2:
            # Action buttons
            if show_actions:
                if email.gmail_link:
                    st.link_button("📧 Gmail", email.gmail_link, use_container_width=True)
                
                # Quick actions
                render_quick_actions(
                    email,
                    on_star=on_star,
                    on_archive=on_archive,
                    on_delete=on_delete,
                    on_mark_read=on_mark_read
                )
        
        st.markdown("</div>", unsafe_allow_html=True)
        st.divider()


def render_icon_button(icon: str, label: str, key: str, tooltip: Optional[str] = None) -> bool:
    """
    Render a button with icon and label.
    
    Args:
        icon: Icon emoji or character
        label: Button label
        key: Unique key for the button
        tooltip: Optional tooltip text
        
    Returns:
        True if button was clicked
    """
    button_text = f"{icon} {label}"
    if tooltip:
        button_text = f'{button_text} (title="{tooltip}")'
    
    return st.button(button_text, key=key, use_container_width=True)