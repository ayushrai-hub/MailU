"""
MailU - Intelligent Email Management System
Streamlit MVP Interface

This is the main Streamlit application providing:
- Dashboard: Analytics and metrics
- Browse: Email browsing and search
- Chat: RAG-based conversational interface
- Reports: Sender analytics and insights

KNOWN BROWSER CONSOLE WARNINGS (Non-breaking, Framework-level):
1. CSP 'eval' warnings: From Plotly/Streamlit framework - cannot be fixed without 
   compromising functionality. These are safe and expected.
2. Form field accessibility warnings: From Streamlit's auto-generated inputs.
3. Chrome extension errors: From browser extensions, not our code.
4. Deprecated event warnings: From Streamlit's framework code.

These warnings do not affect application functionality or security.
"""

import streamlit as st
import os
import sys
import logging
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Optional, Any
from sqlalchemy import func, desc, or_
from sqlalchemy.orm import Session
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Setup centralized logging
from src.utils.logging_config import setup_logging
setup_logging()

logger = logging.getLogger(__name__)

from src.ui.components import (
    Header,
    Sidebar,
    ErrorMessage,
    safe_operation,
    apply_custom_css,
    render_email_card,
    render_email_card_enhanced,
    render_chat_message,
    render_search_filters,
    setup_keyboard_shortcuts,
    render_progress_bar,
    render_skeleton_loader
)
from src.ui.visualizations import (
    plot_email_volume_over_time,
    plot_category_trends,
    plot_response_time_heatmap,
    plot_sender_network_graph,
    render_dashboard_visualizations
)
from src.ui.app_services import AppServices
from src.models.email_models import Email, Category
from src.db.database import get_engine, get_session_local
from src.reports.report_generator import ReportGenerator
from src.reports.export_service import ExportService
from src.reports.action_item_extractor import ActionItemExtractor

# Page configuration
st.set_page_config(
    page_title="MailU - Intelligent Email Management",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="collapsed"  # Start collapsed to match our state
)

# Apply custom CSS and setup keyboard shortcuts
apply_custom_css()
setup_keyboard_shortcuts()

# Initialize session state
if "services" not in st.session_state:
    st.session_state.services = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "current_page" not in st.session_state:
    st.session_state.current_page = "Dashboard"
if "initialized" not in st.session_state:
    st.session_state.initialized = False
if "sidebar_visible" not in st.session_state:
    st.session_state.sidebar_visible = False  # Start with sidebar hidden


def initialize_services() -> AppServices:
    """Initialize all application services."""
    if st.session_state.services and st.session_state.initialized:
        return st.session_state.services
    
    try:
        # Get configuration from environment or use defaults
        database_url = os.getenv("DATABASE_URL", "sqlite:///./mailu.db")
        ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        chroma_persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
        
        # Initialize services
        services = AppServices()
        services.initialize(
            database_url=database_url,
            ollama_base_url=ollama_base_url,
            chroma_persist_dir=chroma_persist_dir
        )
        
        st.session_state.services = services
        st.session_state.initialized = True
        
        return services
    except Exception as e:
        st.error(f"Failed to initialize services: {e}")
        st.info("Please check your configuration and ensure all services are running.")
        return None


# Sidebar navigation - Always render, control visibility with CSS
sidebar_visible = st.session_state.get("sidebar_visible", False)

# Always render sidebar content
with st.sidebar:
    # Header with enhanced styling
    st.markdown("""
    <div style="padding: 1rem 0; border-bottom: 2px solid rgba(255,255,255,0.2); margin-bottom: 1.5rem;">
        <h1 style="color: #ffffff; font-size: 2rem; font-weight: 700; margin: 0; text-shadow: 0 2px 4px rgba(0,0,0,0.3);">
            📧 MailU
        </h1>
        <p style="color: #c7d2fe; margin-top: 0.5rem; font-size: 0.9rem; opacity: 0.9;">
            AI-Powered Email Intelligence
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<div style='margin: 1rem 0;'></div>", unsafe_allow_html=True)
    
    # Navigation
    st.markdown('<p style="color: #e0e7ff; font-weight: 600; margin-bottom: 0.5rem; text-transform: uppercase; font-size: 0.75rem; letter-spacing: 1px;">Navigation</p>', unsafe_allow_html=True)
    
    # Add description of what's available
    st.markdown("""
    <div style="background: rgba(255,255,255,0.1); border-radius: 8px; padding: 0.75rem; margin-bottom: 1rem; border-left: 3px solid #4caf50;">
        <p style="color: #c7d2fe; font-size: 0.85rem; margin: 0; line-height: 1.4;">
            <strong>✨ Available Features:</strong><br>
            • 💬 Chat Interface (AI-powered)<br>
            • 📊 Report Generation<br>
            • 📧 Email Management<br>
            • 📈 Analytics Dashboard
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    page = st.radio(
        "Navigation",
        options=["🏠 Dashboard", "📧 Browse Emails", "💬 Chat", "📊 Reports"],
        index=0 if st.session_state.current_page == "Dashboard" else
              1 if st.session_state.current_page == "Browse Emails" else
              2 if st.session_state.current_page == "Chat" else 3,
        label_visibility="collapsed"
    )
    
    st.session_state.current_page = page.replace("🏠 ", "").replace("📧 ", "").replace("💬 ", "").replace("📊 ", "")
    
    st.markdown("<div style='margin: 1.5rem 0;'></div>", unsafe_allow_html=True)
    
    # Initialize services button
    if st.button("🔄 Refresh Services", use_container_width=True):
        st.session_state.services = None
        st.session_state.initialized = False
        st.rerun()
    
    st.markdown("<div style='margin: 1.5rem 0;'></div>", unsafe_allow_html=True)
    
    # Status indicator
    st.markdown('<p style="color: #e0e7ff; font-weight: 600; margin-bottom: 0.5rem; text-transform: uppercase; font-size: 0.75rem; letter-spacing: 1px;">System Status</p>', unsafe_allow_html=True)
    services = initialize_services()
    if services and services.is_ready():
        st.success("✅ Services Ready")
    else:
        st.warning("⚠️ Services Not Ready")
        if services:
            if not services.db_session:
                st.error("Database not connected")
            if not services.rag_service:
                st.info("💬 Chat: Ollama required")
            if not services.ollama_service:
                st.info("🤖 Ollama: Not running")


# Main content area
def render_dashboard(services: AppServices) -> None:
    """Render the dashboard page."""
    st.title("🏠 Dashboard")
    st.markdown("---")
    
    if not services or not services.db_session:
        ErrorMessage.render("Database not connected. Please check your configuration.")
        return
    
    db_session = services.db_session
    
    # Date range selector
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input(
            "Start Date",
            value=datetime.now() - timedelta(days=30),
            key="dashboard_start_date",
            help="Select the start date for the date range filter"
        )
    with col2:
        end_date = st.date_input(
            "End Date",
            value=datetime.now(),
            key="dashboard_end_date",
            help="Select the end date for the date range filter"
        )
    
    # Convert to datetime for querying
    start_datetime = datetime.combine(start_date, datetime.min.time())
    end_datetime = datetime.combine(end_date, datetime.max.time())
    
    # Metrics
    st.subheader("📊 Metrics")
    
    # Get metrics (cached for performance)
    @st.cache_data(ttl=300)  # Cache for 5 minutes
    def get_email_metrics(_db_session, _start_datetime, _end_datetime):
        """Get email metrics with caching."""
        total_emails = _db_session.query(Email).filter(
            Email.date >= _start_datetime,
            Email.date <= _end_datetime
        ).count()
        
        unread_emails = _db_session.query(Email).filter(
            Email.date >= _start_datetime,
            Email.date <= _end_datetime,
            Email.read == False
        ).count()
        
        # Category distribution
        category_counts = _db_session.query(
            Email.category,
            func.count(Email.id).label('count')
        ).filter(
            Email.date >= _start_datetime,
            Email.date <= _end_datetime
        ).group_by(Email.category).all()
        
        category_dict = {cat: count for cat, count in category_counts if cat}
        
        return total_emails, unread_emails, category_dict
    
    total_emails, unread_emails, category_dict = get_email_metrics(db_session, start_datetime, end_datetime)
    
    # Display metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Emails", total_emails)
    with col2:
        st.metric("Unread Emails", unread_emails)
    with col3:
        @st.cache_data(ttl=300)
        def get_recent_emails(_db_session):
            """Get recent emails count with caching."""
            return _db_session.query(Email).filter(
                Email.date >= datetime.now() - timedelta(days=7),
                Email.date <= datetime.now()
            ).count()
        
        recent_emails = get_recent_emails(db_session)
        st.metric("Recent (7 days)", recent_emails)
    with col4:
        read_percentage = (total_emails - unread_emails) / total_emails * 100 if total_emails > 0 else 0
        st.metric("Read %", f"{read_percentage:.1f}%")
    
    # Charts - Use enhanced visualizations
    st.subheader("📈 Visualizations")
    
    # Get emails for visualization (cached for performance)
    @st.cache_data(ttl=300)
    def get_emails_for_viz(_db_session, _start_datetime, _end_datetime):
        """Get emails for visualization with caching."""
        return _db_session.query(Email).filter(
            Email.date >= _start_datetime,
            Email.date <= _end_datetime
        ).all()
    
    emails_for_viz = get_emails_for_viz(db_session, start_datetime, end_datetime)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Category distribution pie chart (keep existing for now)
        if category_dict:
            df_categories = pd.DataFrame({
                'Category': list(category_dict.keys()),
                'Count': list(category_dict.values())
            })
            fig_pie = px.pie(
                df_categories,
                values='Count',
                names='Category',
                title="Email Distribution by Category"
            )
            st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        # Use enhanced email volume visualization
        time_unit = st.selectbox("Time Unit", ["day", "week", "month"], key="dashboard_time_unit")
        if emails_for_viz:
            volume_fig = plot_email_volume_over_time(emails_for_viz, time_unit=time_unit)
            st.plotly_chart(volume_fig, use_container_width=True)
    
    # Enhanced visualizations section
    if emails_for_viz:
        st.markdown("---")
        st.subheader("📊 Advanced Visualizations")
        
        # Category trends
        category_fig = plot_category_trends(emails_for_viz, time_unit=time_unit)
        st.plotly_chart(category_fig, use_container_width=True)
        
        # Response time heatmap
        heatmap_fig = plot_response_time_heatmap(emails_for_viz)
        st.plotly_chart(heatmap_fig, use_container_width=True)
    
    # Top senders
    if services.sender_analyzer:
        st.subheader("👥 Top Senders")
        try:
            frequent_senders = services.sender_analyzer.get_frequent_senders(limit=10)
            if frequent_senders:
                df_senders = pd.DataFrame([
                    {
                        'Sender': sender['email'],
                        'Count': sender['email_count'],
                        'Percentage': sender['percentage']
                    }
                    for sender in frequent_senders
                ])
                fig_bar = px.bar(
                    df_senders,
                    x='Count',
                    y='Sender',
                    orientation='h',
                    title="Top 10 Senders",
                    labels={'Count': 'Email Count'}
                )
                st.plotly_chart(fig_bar, use_container_width=True)
        except Exception as e:
            st.warning(f"Could not load sender data: {e}")


def render_browse(services: AppServices) -> None:
    """Render the browse emails page with advanced filtering and smart search."""
    st.title("📧 Browse Emails")
    st.markdown("---")
    
    if not services or not services.db_session:
        st.error("Database not connected. Please check your configuration.")
        return
    
    db_session = services.db_session
    
    # Check if advanced filter is available
    use_advanced_filter = services.advanced_filter is not None
    
    # Search and filters section
    with st.expander("🔍 Search & Filters", expanded=True):
        col1, col2 = st.columns([3, 1])
        with col1:
            search_query = st.text_input("🔍 Search Emails", key="browse_search")
        with col2:
            search_type = st.selectbox(
                "Search Type",
                options=["Keyword", "Semantic"],
                key="browse_search_type"
            )
        
        # Smart search features
        if services.smart_search and search_query:
            # Autocomplete suggestions for sender
            with st.expander("💡 Search Suggestions"):
                # Category suggestions
                if search_query:
                    try:
                        category_suggestions = services.smart_search.suggest_categories(
                            query=search_query,
                            limit=5
                        )
                        if category_suggestions:
                            st.markdown("**Suggested Categories:**")
                            for suggestion in category_suggestions:
                                st.markdown(
                                    f"- **{suggestion['name']}** "
                                    f"(Match: {suggestion['match_score']:.2f}, "
                                    f"Emails: {suggestion['email_count']})"
                                )
                    except Exception as e:
                        logger.warning(f"Category suggestions failed: {e}")
        
        # Filter presets
        if use_advanced_filter:
            st.markdown("**Quick Filters:**")
            preset_cols = st.columns(6)
            preset_map = {
                "Unread": "unread",
                "This Week": "this_week",
                "Academic": "academic_only",
                "Starred": "starred",
                "Attachments": "with_attachments",
                "Last Month": "last_month"
            }
            selected_preset = None
            for i, (label, preset) in enumerate(preset_map.items()):
                with preset_cols[i % 6]:
                    if st.button(label, key=f"preset_{preset}"):
                        selected_preset = preset
                        st.session_state.browse_preset = preset
        
        # Advanced filters
        st.markdown("**Advanced Filters:**")
        filter_cols = st.columns(4)
        
        # Get categories for filter
        categories = [cat[0] for cat in db_session.query(Email.category).distinct().all() if cat[0]]
        
        with filter_cols[0]:
            selected_categories = st.multiselect(
                "Categories",
                options=categories,
                key="browse_categories"
            )
        
        with filter_cols[1]:
            date_range = st.date_input(
                "Date Range",
                value=None,
                key="browse_date_range"
            )
        
        with filter_cols[2]:
            # Sender filter with autocomplete
            sender_filter = st.text_input("Sender Email", key="browse_sender")
            if services.smart_search and sender_filter:
                try:
                    sender_suggestions = services.smart_search.autocomplete_senders(
                        query=sender_filter,
                        limit=10
                    )
                    if sender_suggestions:
                        selected_sender = st.selectbox(
                            "Select Sender",
                            options=[s["email"] for s in sender_suggestions],
                            key="browse_sender_select"
                        )
                        if selected_sender:
                            sender_filter = selected_sender
                except Exception as e:
                    logger.warning(f"Sender autocomplete failed: {e}")
        
        with filter_cols[3]:
            read_filter = st.selectbox("Read Status", ["All", "Read", "Unread"], key="browse_read")
            starred_filter = st.checkbox("Starred Only", key="browse_starred")
            attachments_filter = st.checkbox("With Attachments", key="browse_attachments")
        
        # Saved searches
        if use_advanced_filter:
            st.markdown("**Saved Searches:**")
            saved_cols = st.columns([3, 1, 1])
            with saved_cols[0]:
                try:
                    saved_searches = services.advanced_filter.list_saved_searches()
                    if saved_searches:
                        saved_names = [s.name for s in saved_searches]
                        selected_saved = st.selectbox(
                            "Load Saved Search",
                            options=["None"] + saved_names,
                            key="browse_saved_search"
                        )
                        if selected_saved and selected_saved != "None":
                            saved_search = next(s for s in saved_searches if s.name == selected_saved)
                            if saved_search:
                                # Apply saved search filters
                                st.session_state.browse_saved_params = saved_search.query_params
                    else:
                        st.info("No saved searches yet")
                except Exception as e:
                    logger.warning(f"Failed to load saved searches: {e}")
            
            with saved_cols[1]:
                if st.button("💾 Save Current", key="browse_save_search"):
                    if search_query or selected_categories or sender_filter:
                        search_name = st.text_input("Search Name", key="browse_save_name")
                        if search_name:
                            try:
                                filters = {}
                                if selected_categories:
                                    filters["category"] = selected_categories
                                if sender_filter:
                                    filters["sender"] = sender_filter
                                if date_range and isinstance(date_range, tuple) and len(date_range) == 2:
                                    filters["date_range"] = {
                                        "start": datetime.combine(date_range[0], datetime.min.time()),
                                        "end": datetime.combine(date_range[1], datetime.max.time())
                                    }
                                if read_filter != "All":
                                    filters["read"] = read_filter == "Read"
                                if starred_filter:
                                    filters["starred"] = True
                                if attachments_filter:
                                    filters["has_attachments"] = True
                                
                                services.advanced_filter.save_search(search_name, filters)
                                st.success(f"Saved search '{search_name}'")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Failed to save search: {e}")
    
    # Build filter dictionary
    filters = {}
    
    # Apply preset if selected
    if use_advanced_filter and "browse_preset" in st.session_state:
        preset = st.session_state.browse_preset
        try:
            query = services.advanced_filter.apply_preset(preset)
            st.session_state.browse_preset = None  # Reset after use
        except Exception as e:
            st.error(f"Failed to apply preset: {e}")
            query = db_session.query(Email)
    else:
        # Build filters from UI inputs
        if selected_categories:
            filters["category"] = selected_categories
        
        if date_range and isinstance(date_range, tuple) and len(date_range) == 2:
            filters["date_range"] = {
                "start": datetime.combine(date_range[0], datetime.min.time()),
                "end": datetime.combine(date_range[1], datetime.max.time())
            }
        
        if sender_filter:
            filters["sender"] = sender_filter
        
        if read_filter != "All":
            filters["read"] = read_filter == "Read"
        
        if starred_filter:
            filters["starred"] = True
        
        if attachments_filter:
            filters["has_attachments"] = True
        
        # Apply saved search if selected
        if "browse_saved_params" in st.session_state:
            filters.update(st.session_state.browse_saved_params)
            del st.session_state.browse_saved_params
        
        # Apply filters
        if use_advanced_filter and filters:
            try:
                query = services.advanced_filter.apply_filters(filters)
            except Exception as e:
                st.error(f"Filter error: {e}")
                query = db_session.query(Email)
        else:
            # Fallback to basic filtering
            query = db_session.query(Email)
            if selected_categories:
                query = query.filter(Email.category.in_(selected_categories))
            if date_range and isinstance(date_range, tuple) and len(date_range) == 2:
                start_date, end_date = date_range
                start_datetime = datetime.combine(start_date, datetime.min.time())
                end_datetime = datetime.combine(end_date, datetime.max.time())
                query = query.filter(
                    Email.date >= start_datetime,
                    Email.date <= end_datetime
                )
            if sender_filter:
                query = query.filter(Email.from_email.contains(sender_filter))
            if read_filter != "All":
                query = query.filter(Email.read == (read_filter == "Read"))
            if starred_filter:
                query = query.filter(Email.starred == True)
            if attachments_filter:
                query = query.filter(Email.has_attachments == True)
    
    # Apply search
    if search_query:
        if search_type == "Keyword":
            query = query.filter(
                or_(
                    Email.subject.ilike(f"%{search_query}%"),
                    Email.body_text.ilike(f"%{search_query}%"),
                    Email.from_email.ilike(f"%{search_query}%")
                )
            )
            # Add to search history
            if services.smart_search:
                try:
                    services.smart_search.add_to_search_history(search_query)
                except Exception as e:
                    logger.warning(f"Failed to add to search history: {e}")
        else:  # Semantic search
            if services.semantic_search:
                try:
                    semantic_results = services.semantic_search.search(
                        query=search_query,
                        k=50
                    )
                    if semantic_results:
                        email_ids = [r['email'].id for r in semantic_results]
                        query = query.filter(Email.id.in_(email_ids))
                    else:
                        st.info("No semantic search results found. Showing all emails.")
                    # Add to search history
                    if services.smart_search:
                        try:
                            services.smart_search.add_to_search_history(
                                search_query,
                                results_count=len(semantic_results)
                            )
                        except Exception as e:
                            logger.warning(f"Failed to add to search history: {e}")
                except Exception as e:
                    st.warning(f"Semantic search failed: {e}. Using keyword search.")
                    query = query.filter(
                        or_(
                            Email.subject.ilike(f"%{search_query}%"),
                            Email.body_text.ilike(f"%{search_query}%")
                        )
                    )
            else:
                st.warning("Semantic search not available. Using keyword search.")
                query = query.filter(
                    or_(
                        Email.subject.ilike(f"%{search_query}%"),
                        Email.body_text.ilike(f"%{search_query}%")
                    )
                )
    
    # Order and paginate
    query = query.order_by(desc(Email.date))
    
    # Pagination
    page_size = st.selectbox("Results per page", [25, 50, 100], key="browse_page_size", index=1)
    
    if "browse_page" not in st.session_state:
        st.session_state.browse_page = 0
    
    total_results = query.count()
    total_pages = (total_results + page_size - 1) // page_size if total_results > 0 else 1
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col1:
        if st.button("⬅️ Previous") and st.session_state.browse_page > 0:
            st.session_state.browse_page -= 1
    with col2:
        st.markdown(f"**Page {st.session_state.browse_page + 1} of {total_pages}** ({total_results} results)")
    with col3:
        if st.button("Next ➡️") and st.session_state.browse_page < total_pages - 1:
            st.session_state.browse_page += 1
    
    # Get paginated results
    emails = query.offset(st.session_state.browse_page * page_size).limit(page_size).all()
    
    # Display emails with enhanced cards
    st.markdown("---")
    use_enhanced_cards = st.checkbox("Use Enhanced Email Cards", value=True, key="browse_enhanced_cards")
    
    for email in emails:
        if use_enhanced_cards:
            render_email_card_enhanced(
                email,
                show_full_content=False,
                show_actions=True,
                show_preview=True
            )
        else:
            render_email_card(email, show_full_content=False, show_actions=True)
        
        # Show related emails if available
        if services.smart_search:
            try:
                related = services.smart_search.get_related_emails(email, limit=3)
                if related:
                    with st.expander(f"📎 Related Emails ({len(related)})"):
                        for rel in related:
                            rel_email = rel["email"]
                            st.markdown(
                                f"- **{rel_email.subject}** "
                                f"(Similarity: {rel['similarity_score']:.2f}, "
                                f"Reason: {rel['reason']})"
                            )
            except Exception as e:
                logger.debug(f"Failed to get related emails: {e}")
        
        # Show attachments if available
        if services.attachment_service and email.has_attachments:
            try:
                attachments = services.attachment_service.get_email_attachments(email)
                if attachments:
                    with st.expander(f"📎 Attachments ({len(attachments)})"):
                        for att in attachments:
                            st.markdown(f"- **{att.filename}** ({att.size} bytes, {att.mime_type})")
                            if services.attachment_service.can_preview(att):
                                if services.attachment_service.is_image(att):
                                    file_data = services.attachment_service.read_attachment_file(att)
                                    if file_data:
                                        st.image(file_data)
            except Exception as e:
                logger.warning(f"Failed to load attachments: {e}")


def render_chat(services: AppServices) -> None:
    """Render the chat interface page."""
    st.title("💬 Chat with Your Emails")
    st.markdown("Ask questions about your emails using AI-powered search.")
    st.markdown("---")
    
    if not services or not services.rag_service:
        st.error("Chat service not available. Please check your configuration and ensure Ollama is running.")
        return
    
    # Display chat history
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.messages:
            render_chat_message(
                role=message["role"],
                content=message["content"],
                sources=message.get("sources")
            )
    
    # Chat input
    user_input = st.chat_input("Ask a question about your emails...")
    
    if user_input:
        # Add user message
        st.session_state.messages.append({
            "role": "user",
            "content": user_input,
            "sources": None
        })
        
        # Display user message
        render_chat_message("user", user_input)
        
        # Generate response
        with st.spinner("Thinking..."):
            try:
                # Prepare conversation history
                conversation_history = [
                    {"role": msg["role"], "content": msg["content"]}
                    for msg in st.session_state.messages[:-1]  # Exclude current user message
                    if msg["role"] in ["user", "assistant"]
                ]
                
                # Query RAG service
                response = services.rag_service.query(
                    user_query=user_input,
                    k=5,
                    conversation_history=conversation_history
                )
                
                # Add assistant message
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response["answer"],
                    "sources": response.get("sources", [])
                })
                
                # Display assistant message
                render_chat_message(
                    "assistant",
                    response["answer"],
                    sources=response.get("sources", [])
                )
                
            except Exception as e:
                error_message = f"I encountered an error: {str(e)}. Please try again."
                st.error(error_message)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_message,
                    "sources": None
                })
        
        # Rerun to show new messages
        st.rerun()
    
    # Clear chat button
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()


def render_reports(services: AppServices) -> None:
    """Render the reports page with report generation functionality."""
    st.title("📊 Reports & Analytics")
    st.markdown("---")
    
    if not services or not services.db_session:
        st.error("Database not connected. Please check your configuration.")
        return
    
    # Create tabs for different report sections
    tab1, tab2 = st.tabs(["📄 Generate Reports", "👥 Sender Analytics"])
    
    with tab1:
        _render_report_generator(services)
    
    with tab2:
        _render_sender_analytics(services)


def _render_report_generator(services: AppServices) -> None:
    """Render report generation interface."""
    st.subheader("📄 Generate Email Reports")
    st.markdown("Generate comprehensive reports from your email data.")
    
    db_session = services.db_session
    
    # Quick action buttons for convenience methods
    st.markdown("### 🚀 Quick Actions")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📅 Generate Weekly Digest", type="primary", use_container_width=True):
            try:
                with st.spinner("Generating weekly digest..."):
                    generator = ReportGenerator(db_session, ollama_service=services.ollama_service if hasattr(services, 'ollama_service') else None)
                    report = generator.generate_weekly_digest()
                    
                    st.session_state["last_report"] = report
                    st.session_state["last_report_type"] = "weekly_digest"
                    st.success("✅ Weekly digest generated successfully!")
                    st.rerun()
            except Exception as e:
                st.error(f"Failed to generate weekly digest: {e}")
    
    with col2:
        if st.button("📆 Generate Monthly Report", type="primary", use_container_width=True):
            try:
                with st.spinner("Generating monthly report..."):
                    generator = ReportGenerator(db_session, ollama_service=services.ollama_service if hasattr(services, 'ollama_service') else None)
                    report = generator.generate_monthly_report()
                    
                    st.session_state["last_report"] = report
                    st.session_state["last_report_type"] = "monthly_report"
                    st.success("✅ Monthly report generated successfully!")
                    st.rerun()
            except Exception as e:
                st.error(f"Failed to generate monthly report: {e}")
    
    with col3:
        if st.button("📊 Generate Summary Report", type="secondary", use_container_width=True):
            try:
                with st.spinner("Generating summary report..."):
                    generator = ReportGenerator(db_session, ollama_service=services.ollama_service if hasattr(services, 'ollama_service') else None)
                    end_date = datetime.now(timezone.utc)
                    start_date = end_date - timedelta(days=7)
                    report = generator.generate_summary_report(
                        start_date=start_date,
                        end_date=end_date,
                        include_ai_summary=True
                    )
                    
                    st.session_state["last_report"] = report
                    st.session_state["last_report_type"] = "summary_report"
                    st.success("✅ Summary report generated successfully!")
                    st.rerun()
            except Exception as e:
                st.error(f"Failed to generate summary report: {e}")
    
    st.markdown("---")
    st.markdown("### ⚙️ Custom Report Options")
    
    # Report type selector
    report_types = {
        "Daily Summary": "daily_summary",
        "Weekly Summary": "weekly_summary",
        "Category Deep Dive": "category_deep_dive",
        "Action Items": "action_items",
        "Meeting Summary": "meeting_summary"
    }
    
    selected_report_type = st.selectbox(
        "Select Report Type",
        options=list(report_types.keys()),
        help="Choose the type of report to generate"
    )
    report_type = report_types[selected_report_type]
    
    # Date range selection
    col1, col2 = st.columns(2)
    with col1:
        date_preset = st.selectbox(
            "Date Range Preset",
            options=["Custom", "Today", "Yesterday", "Last Week", "Last Month"],
            help="Quick select a date range or choose Custom"
        )
    
    # Date inputs
    if date_preset == "Custom":
        with col1:
            start_date = st.date_input(
                "Start Date",
                value=datetime.now().date() - timedelta(days=7)
            )
        with col2:
            end_date = st.date_input(
                "End Date",
                value=datetime.now().date()
            )
    else:
        # Use preset
        generator = ReportGenerator(
            db_session,
            ollama_service=services.ollama_service if hasattr(services, 'ollama_service') else None
        )
        preset_map = {
            "Today": "today",
            "Yesterday": "yesterday",
            "Last Week": "last_week",
            "Last Month": "last_month"
        }
        preset = preset_map[date_preset]
        start_datetime, end_datetime = generator.get_date_range_from_preset(preset)
        start_date = start_datetime.date()
        end_date = end_datetime.date()
        
        with col1:
            st.date_input("Start Date", value=start_date, disabled=True)
        with col2:
            st.date_input("End Date", value=end_date, disabled=True)
    
    # Additional filters
    with st.expander("🔍 Additional Filters"):
        col1, col2, col3 = st.columns(3)
        with col1:
            category_filter = st.text_input("Category", value="", help="Filter by category (leave empty for all)")
        with col2:
            read_filter = st.selectbox("Read Status", options=["All", "Read", "Unread"])
        with col3:
            starred_filter = st.selectbox("Starred", options=["All", "Starred", "Not Starred"])
    
    # Prepare filters dict
    filters = {}
    if category_filter:
        filters["category"] = category_filter
    if read_filter != "All":
        filters["read"] = (read_filter == "Read")
    if starred_filter != "All":
        filters["starred"] = (starred_filter == "Starred")
    
    # Generate report button
    if st.button("🚀 Generate Report", type="primary"):
        try:
            with st.spinner("Generating report..."):
                # Initialize report generator (with OllamaService if available)
                generator = ReportGenerator(
                    db_session,
                    ollama_service=services.ollama_service if hasattr(services, 'ollama_service') else None
                )
                export_service = ExportService()
                
                # Convert dates to datetime with timezone
                start_datetime = datetime.combine(start_date, datetime.min.time())
                start_datetime = start_datetime.replace(tzinfo=timezone.utc)
                end_datetime = datetime.combine(end_date, datetime.max.time())
                end_datetime = end_datetime.replace(tzinfo=timezone.utc)
                
                # Generate report
                report_content = generator.generate_report(
                    report_type=report_type,
                    start_date=start_datetime,
                    end_date=end_datetime,
                    filters=filters if filters else None
                )
                
                # Handle action items extraction if needed
                if report_type == "action_items":
                    try:
                        extractor = ActionItemExtractor(services.ollama_service)
                        emails = generator._get_emails_in_range(start_datetime, end_datetime, filters)
                        action_items = extractor.extract_action_items(emails)
                        
                        # Add action items to report data
                        from jinja2 import Template
                        template = Template(report_content if "action_items" not in report_content.lower() else report_content)
                        # Note: This is simplified - in production, action_items would be integrated into the template data
                        st.session_state["last_action_items"] = action_items
                    except Exception as e:
                        st.warning(f"Could not extract action items: {e}")
                
                # Store report in session state
                st.session_state["last_report"] = report_content
                st.session_state["last_report_type"] = report_type
                st.session_state["last_emails"] = generator._get_emails_in_range(start_datetime, end_datetime, filters)
                
                st.success("✅ Report generated successfully!")
        
        except Exception as e:
            st.error(f"Failed to generate report: {e}")
            st.exception(e)
    
    # Display generated report
    if "last_report" in st.session_state:
        st.markdown("---")
        st.subheader("📋 Generated Report")
        
        # Preview
        with st.expander("Preview Report", expanded=True):
            st.markdown(st.session_state["last_report"])
        
        # Export buttons
        st.subheader("💾 Export Report")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            markdown_bytes = export_service.export_markdown(st.session_state["last_report"])
            st.download_button(
                "📄 Download Markdown",
                data=markdown_bytes,
                file_name=f"report_{st.session_state['last_report_type']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                mime="text/markdown"
            )
        
        with col2:
            if "last_emails" in st.session_state:
                csv_bytes = export_service.export_csv(st.session_state["last_emails"], include_body=False)
                st.download_button(
                    "📊 Download CSV",
                    data=csv_bytes,
                    file_name=f"report_{st.session_state['last_report_type']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
        
        with col3:
            html_content = export_service.export_html(st.session_state["last_report"])
            html_bytes = html_content.encode('utf-8')
            st.download_button(
                "🌐 Download HTML",
                data=html_bytes,
                file_name=f"report_{st.session_state['last_report_type']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                mime="text/html"
            )
        
        with col4:
            pdf_bytes = export_service.export_pdf(st.session_state["last_report"])
            if pdf_bytes:
                st.download_button(
                    "📑 Download PDF",
                    data=pdf_bytes,
                    file_name=f"report_{st.session_state['last_report_type']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf"
                )
            else:
                st.info("PDF export requires markdown-pdf or weasyprint")


def _render_sender_analytics(services: AppServices) -> None:
    """Render sender analytics section (original functionality)."""
    if not services or not services.sender_analyzer:
        st.error("Sender analytics service not available. Please check your configuration.")
        return
    
    st.subheader("👥 Sender Analytics")
    
    try:
        analysis = services.sender_analyzer.analyze_all_senders()
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Senders", analysis.get("total_senders", 0))
        with col2:
            st.metric("Total Emails", analysis.get("total_emails", 0))
        
        # Frequent senders
        if "frequent_senders" in analysis:
            frequent_senders = analysis["frequent_senders"]
            if frequent_senders:
                st.subheader("Top Senders")
                df_senders = pd.DataFrame([
                    {
                        "Email": sender["email"],
                        "Count": sender["email_count"],
                        "Percentage": f"{sender['percentage']:.2f}%",
                        "Category": sender.get("category", "Unknown")
                    }
                    for sender in frequent_senders[:20]
                ])
                st.dataframe(df_senders, use_container_width=True)
        
        # Category distribution
        if "sender_categories" in analysis:
            category_dist = analysis["sender_categories"]
            if category_dist:
                st.subheader("Senders by Category")
                df_categories = pd.DataFrame({
                    "Category": list(category_dist.keys()),
                    "Count": list(category_dist.values())
                })
                fig = px.bar(
                    df_categories,
                    x="Category",
                    y="Count",
                    title="Sender Distribution by Category"
                )
                st.plotly_chart(fig, use_container_width=True)
        
        # Generate report button
        if st.button("📄 Generate Full Report"):
            if services.sender_insights:
                try:
                    report = services.sender_insights.generate_sender_report("reports/sender_analytics.md")
                    st.success("Report generated successfully!")
                    st.download_button(
                        "Download Report",
                        data=report,
                        file_name="sender_analytics.md",
                        mime="text/markdown"
                    )
                except Exception as e:
                    st.error(f"Failed to generate report: {e}")
            else:
                st.warning("Sender insights service not available")
    
    except Exception as e:
        st.error(f"Failed to load analytics: {e}")


# Sidebar toggle button - Enhanced styling without JavaScript (CSP compliant)
st.markdown(f"""
<style>
    /* Sidebar Toggle Button Styling */
    div[data-testid="column"]:first-of-type .stButton > button {{
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.75rem 1.25rem !important;
        font-size: 1.5rem !important;
        font-weight: 700 !important;
        cursor: pointer !important;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.5) !important;
        transition: all 0.3s ease !important;
        min-width: 60px !important;
        height: 60px !important;
        position: fixed !important;
        top: 1rem !important;
        left: 1rem !important;
        z-index: 999999 !important;
    }}
    
    div[data-testid="column"]:first-of-type .stButton > button:hover {{
        transform: scale(1.1) translateY(-2px) !important;
        box-shadow: 0 8px 20px rgba(102, 126, 234, 0.7) !important;
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%) !important;
    }}
    
    div[data-testid="column"]:first-of-type .stButton > button:active {{
        transform: scale(1.05) !important;
    }}
    
    /* Hide/Show sidebar based on state - Pure CSS approach */
    {'' if sidebar_visible else '''
    section[data-testid="stSidebar"] {{
        display: none !important;
        margin-left: -21rem !important;
    }}
    section[data-testid="stSidebar"] > div {{
        display: none !important;
    }}
    '''}
    
    /* Adjust main content area when sidebar is hidden */
    {'' if sidebar_visible else '''
    .main .block-container {{
        padding-left: 1rem !important;
        max-width: 100% !important;
    }}
    [data-testid="stAppViewContainer"] > section:first-child {{
        padding-left: 1rem !important;
    }}
    '''}
    
    /* Smooth transitions */
    section[data-testid="stSidebar"] {{
        transition: all 0.3s ease-in-out !important;
    }}
    
    .main .block-container {{
        transition: all 0.3s ease-in-out !important;
    }}
</style>
""", unsafe_allow_html=True)

# Create toggle button in a fixed position
col1, col2 = st.columns([0.01, 0.99])
with col1:
    # Sidebar toggle button with icon - change icon based on state
    sidebar_icon = "☰" if not sidebar_visible else "✕"
    sidebar_label = "Open Navigation Menu" if not sidebar_visible else "Close Navigation Menu"
    
    if st.button(
        sidebar_icon, 
        key="sidebar_toggle",
        help=sidebar_label,
        use_container_width=True
    ):
        # Toggle the visibility state
        st.session_state.sidebar_visible = not sidebar_visible
        st.rerun()


# Main app routing
services = initialize_services()

if services:
    if st.session_state.current_page == "Dashboard":
        render_dashboard(services)
    elif st.session_state.current_page == "Browse Emails":
        render_browse(services)
    elif st.session_state.current_page == "Chat":
        render_chat(services)
    elif st.session_state.current_page == "Reports":
        render_reports(services)
else:
    st.error("Failed to initialize services. Please check your configuration.")
    st.info("""
    **Required Setup:**
    1. Ensure database is initialized: `python src/db/migrations/create_tables.py`
    2. Ensure Ollama is running: `ollama serve`
    3. Check environment variables or configuration files
    """)