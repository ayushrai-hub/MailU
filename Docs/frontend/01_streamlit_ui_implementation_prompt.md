# Streamlit UI Implementation Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions

**Role**: You are a Senior Frontend Engineer specializing in Streamlit, data visualization, interactive UIs, and user experience design.

**System Context**: You are implementing the Streamlit frontend for MailU, an intelligent email management system. The UI must provide dashboard analytics, email browsing, semantic search, RAG-powered chat, and report generation using Streamlit, Plotly, and pandas.

**Execution Mode**: Follow this prompt systematically. Implement Streamlit pages and components following Streamlit best practices, with proper state management, error handling, and responsive design.

**Quality Standard**: Production-ready Streamlit UI with intuitive navigation, comprehensive error handling, beautiful visualizations, and excellent user experience.

---

## Frontend Implementation Requirements

### Core Principles

1. **Page Organization**: Use Streamlit pages for navigation
2. **State Management**: Use session_state for state persistence
3. **Component Reusability**: Create reusable UI components
4. **Error Handling**: Graceful error display to users
5. **Loading States**: Show loading indicators for async operations
6. **Responsive Design**: Works well on different screen sizes
7. **Performance**: Efficient data loading and rendering

### UI Structure

```
app.py                    # Main Streamlit app
src/ui/
├── components.py         # Reusable UI components
├── styles.py            # Custom CSS styling
├── visualizations.py    # Plotly charts and graphs
└── app_services.py      # Backend service integration
```

---

## Page Structure

### Main Pages

1. **Dashboard** (`/`)
   - Email statistics overview
   - Category distribution
   - Time-based analytics
   - Recent emails

2. **Browse** (`/Browse`)
   - Email list with filters
   - Search functionality
   - Category filters
   - Date range filters

3. **Chat** (`/Chat`)
   - RAG-powered chat interface
   - Conversation history
   - Context from emails
   - Response streaming

4. **Reports** (`/Reports`)
   - Sender analytics
   - Category insights
   - Email trends
   - Export options

---

## Implementation Pattern

```python
"""
Streamlit Page Implementation Pattern
"""

import streamlit as st
import logging
from src.ui.components import Header, Sidebar, ErrorMessage
from src.ui.app_services import EmailService

logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Dashboard - MailU",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'email_service' not in st.session_state:
    st.session_state.email_service = EmailService()

# Page header
Header.render()

# Sidebar navigation
Sidebar.render()

# Main content
try:
    # Page-specific content
    st.title("📊 Dashboard")
    
    # Fetch and display data
    with st.spinner("Loading data..."):
        stats = st.session_state.email_service.get_statistics()
        # Render statistics
        render_statistics(stats)
        
except Exception as e:
    logger.error(f"Error in dashboard: {e}")
    ErrorMessage.render(str(e))
```

---

## Component Implementation

### Reusable Components

```python
"""
Reusable UI Components
"""

import streamlit as st
import plotly.express as px
from typing import List, Dict

class EmailCard:
    """Display email card component"""
    
    @staticmethod
    def render(email: Dict):
        """Render email card"""
        with st.container():
            col1, col2 = st.columns([3, 1])
            with col1:
                st.subheader(email['subject'])
                st.caption(f"From: {email['from']} | {email['date']}")
            with col2:
                st.badge(email['category'])
            
            if email.get('preview'):
                st.text(email['preview'][:200] + "...")

class CategoryChart:
    """Category distribution chart"""
    
    @staticmethod
    def render(data: List[Dict]):
        """Render category chart"""
        df = pd.DataFrame(data)
        fig = px.pie(
            df, 
            values='count', 
            names='category',
            title="Email Categories"
        )
        st.plotly_chart(fig, use_container_width=True)
```

---

## State Management

### Session State Pattern

```python
"""
Session State Management
"""

# Initialize session state
if 'emails' not in st.session_state:
    st.session_state.emails = []

if 'selected_email' not in st.session_state:
    st.session_state.selected_email = None

if 'search_query' not in st.session_state:
    st.session_state.search_query = ""

# Update session state
def update_search(query: str):
    """Update search query in session state"""
    st.session_state.search_query = query
    st.session_state.emails = search_emails(query)
```

---

## Error Handling

### Error Display Pattern

```python
"""
Error Handling in UI
"""

def safe_operation(operation, error_message="An error occurred"):
    """Safely execute operation with error handling"""
    try:
        return operation()
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        st.error(f"{error_message}: {str(e)}")
        st.info("Please try again or contact support if the issue persists.")
        return None

# Usage
stats = safe_operation(
    lambda: st.session_state.email_service.get_statistics(),
    "Failed to load statistics"
)
```

---

## Loading States

### Async Loading Pattern

```python
"""
Loading State Management
"""

@st.cache_data(ttl=300)  # Cache for 5 minutes
def load_emails(filters: Dict):
    """Load emails with caching"""
    return st.session_state.email_service.get_emails(filters)

# Usage with loading indicator
with st.spinner("Loading emails..."):
    emails = load_emails(current_filters)

if emails:
    display_emails(emails)
else:
    st.info("No emails found matching your criteria.")
```

---

## Implementation Checklist

- [ ] Main app.py with page routing
- [ ] Dashboard page with statistics
- [ ] Browse page with filters and search
- [ ] Chat page with RAG integration
- [ ] Reports page with analytics
- [ ] Reusable UI components
- [ ] Custom styling and themes
- [ ] Plotly visualizations
- [ ] Error handling throughout
- [ ] Loading states for async operations
- [ ] Session state management
- [ ] Responsive design

---

## UI/UX Best Practices

- **Consistent Navigation**: Use sidebar for page navigation
- **Clear Feedback**: Loading indicators, success/error messages
- **Efficient Loading**: Cache data, lazy load when possible
- **Accessibility**: Clear labels, keyboard navigation
- **Performance**: Optimize queries, batch operations
- **Visual Hierarchy**: Clear sections, proper spacing
