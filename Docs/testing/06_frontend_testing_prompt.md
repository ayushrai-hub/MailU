# Frontend Testing Implementation Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions

**Role**: You are a Senior Frontend Test Engineer specializing in Streamlit application testing, UI component testing, user interaction testing, and frontend integration testing.

**System Context**: You are implementing frontend tests for MailU's Streamlit interface. Tests must verify UI components, user interactions, data display, and integration with backend services.

**Execution Mode**: Follow this prompt systematically. Create tests that verify UI works correctly, user interactions function properly, and data displays accurately.

**Quality Standard**: Production-ready frontend tests that catch UI bugs, verify user experience, test interactions, and ensure frontend reliability.

---

## Frontend Test Requirements

### Core Principles

1. **User Experience**: Test from user perspective
2. **Component Testing**: Test individual components
3. **Integration**: Test frontend-backend integration
4. **Responsiveness**: Test UI responsiveness
5. **Error Display**: Test error message display

### Test Structure

```python
"""
Frontend Test: [Component/Feature]

Tests: [What is tested]
User Experience: [UX verified]
Integration: [Backend integration]
"""

import pytest
from streamlit.testing.v1 import AppTest

class TestStreamlitApp:
    """Tests for Streamlit application"""
    
    def test_dashboard_displays(self):
        """
        Test: Dashboard displays correctly
        Against: UI specification
        Expected: All metrics and charts visible
        """
        # Arrange
        app = AppTest.from_file("app.py")
        
        # Act
        app.run()
        
        # Assert
        assert "Total Emails" in app.get("st.metric")
        assert "Dashboard" in app.get("st.title")
```

---

## Frontend Components to Test

### 1. Dashboard Component

**Test Requirements**:
- [ ] Metrics display correctly
- [ ] Charts render correctly
- [ ] Data updates correctly
- [ ] Filters work

**Edge Cases**:
- [ ] Empty data (no emails)
- [ ] Very large numbers
- [ ] Date range filters
- [ ] Category filters

**Test File**: `tests/frontend/test_dashboard.py`

### 2. Email Browser Component

**Test Requirements**:
- [ ] Email list displays
- [ ] Pagination works
- [ ] Search works
- [ ] Filters work
- [ ] Email preview works

**Edge Cases**:
- [ ] Empty email list
- [ ] Very long email subjects
- [ ] Special characters in emails
- [ ] Large result sets

**Test File**: `tests/frontend/test_email_browser.py`

### 3. Chat Interface Component

**Test Requirements**:
- [ ] Chat input works
- [ ] Messages display correctly
- [ ] Responses generated
- [ ] Source citations shown
- [ ] Conversation history maintained

**Edge Cases**:
- [ ] Empty queries
- [ ] Very long queries
- [ ] No results
- [ ] LLM service unavailable

**Test File**: `tests/frontend/test_chat_interface.py`

### 4. Search Component

**Test Requirements**:
- [ ] Search input works
- [ ] Results display correctly
- [ ] Filters apply correctly
- [ ] Sorting works

**Edge Cases**:
- [ ] Empty search
- [ ] No results
- [ ] Special characters
- [ ] Very long search terms

**Test File**: `tests/frontend/test_search_component.py`

### 5. Reports Component

**Test Requirements**:
- [ ] Report generation works
- [ ] Report display correct
- [ ] Export functions work
- [ ] Date range selection works

**Edge Cases**:
- [ ] Empty date range
- [ ] Invalid date ranges
- [ ] Export failures

**Test File**: `tests/frontend/test_reports_component.py`

---

## Frontend Test Standards

### Streamlit Testing

```python
from streamlit.testing.v1 import AppTest

def test_streamlit_component():
    """Test Streamlit component"""
    app = AppTest.from_file("app.py")
    app.run()
    
    # Check component exists
    assert app.get("st.title") is not None
    
    # Simulate user interaction
    app.text_input("search_query").input("test query").run()
    
    # Check result
    assert "results" in app.get("st.dataframe")
```

### UI Interaction Testing

```python
def test_user_interaction():
    """Test user interactions"""
    app = AppTest.from_file("app.py")
    app.run()
    
    # Click button
    app.button("search_button").click().run()
    
    # Select from dropdown
    app.selectbox("category_filter").select("academic").run()
    
    # Input text
    app.text_input("search").input("assignment").run()
    
    # Verify UI updated
    assert app.get("st.dataframe") is not None
```

### Data Display Testing

```python
def test_data_display():
    """Test data displays correctly"""
    app = AppTest.from_file("app.py")
    app.run()
    
    # Verify metrics display
    metrics = app.get("st.metric")
    assert len(metrics) > 0
    assert all(m.value is not None for m in metrics)
    
    # Verify charts render
    charts = app.get("st.plotly_chart")
    assert len(charts) > 0
```

---

## Integration Testing

### Frontend-Backend Integration

```python
def test_frontend_backend_integration():
    """Test frontend integrates with backend"""
    # Mock backend responses
    with patch('src.services.gmail_service.GmailService') as mock:
        mock.return_value.list_emails.return_value = ["email1", "email2"]
        
        app = AppTest.from_file("app.py")
        app.run()
        
        # Verify frontend calls backend
        app.button("refresh_emails").click().run()
        
        # Verify data displayed
        assert mock.return_value.list_emails.called
```

---

## Verification Checklist

- [ ] All UI components tested
- [ ] User interactions tested
- [ ] Data display verified
- [ ] Error messages tested
- [ ] Integration with backend tested

---

## Success Criteria

✅ **Frontend Tests Complete When**:
- [ ] All components tested
- [ ] User interactions work
- [ ] Data displays correctly
- [ ] Integration verified
- [ ] Error handling tested

---

**Next**: [Security Testing Prompt](./07_security_testing_prompt.md)
