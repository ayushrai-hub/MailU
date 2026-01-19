# MailU Manual Testing Guide

## Application Status

✅ **Application Running**: http://localhost:8501

## Test Results Summary

### ✅ Working Features
- **Database**: Connected and ready
- **Ollama**: Service initialized and responding
- **Embedding Service**: Loaded successfully
- **Dashboard**: Available
- **Browse Emails**: Available
- **Search**: Available (keyword search)
- **Reports**: Available
- **Analytics**: Available

### ⚠️ Limited Features (Python 3.14 Compatibility)
- **Semantic Search**: Disabled (requires ChromaDB, incompatible with Python 3.14)
- **Chat/RAG**: Disabled (requires Semantic Search)

**Note**: These features will work with Python 3.11 or 3.12.

---

## Manual Testing Checklist

### 1. Dashboard Page ✅

**Test Steps**:
1. Navigate to Dashboard
2. Check if page loads without errors
3. Verify date range selector works
4. Check if statistics display (even if 0 emails)
5. Verify charts render (may be empty)

**Expected Results**:
- Page loads successfully
- No error messages
- UI elements are visible
- Date selectors work

**Status**: ✅ Ready to test

---

### 2. Browse Emails Page ✅

**Test Steps**:
1. Navigate to Browse page
2. Check if email list displays
3. Test pagination (if emails exist)
4. Test email card rendering
5. Test email detail view (click on email)
6. Test filters (category, date, sender)

**Expected Results**:
- Page loads successfully
- Email list displays (may be empty)
- Filters work correctly
- Email details show when clicked

**Status**: ✅ Ready to test

---

### 3. Search Feature ✅

**Test Steps**:
1. Navigate to Browse page
2. Use search bar
3. Test keyword search
4. Test advanced filters
5. Test date range filters
6. Test category filters

**Expected Results**:
- Search bar is functional
- Keyword search works
- Filters apply correctly
- Results update dynamically

**Status**: ✅ Ready to test (keyword search only)

---

### 4. Chat/RAG Feature ⚠️

**Test Steps**:
1. Navigate to Chat page
2. Check if chat interface loads
3. Try sending a message
4. Check error handling

**Expected Results**:
- Chat interface loads
- Shows message that RAG is unavailable (Python 3.14)
- Graceful error message displayed

**Status**: ⚠️ Limited (will show unavailable message)

---

### 5. Reports Page ✅

**Test Steps**:
1. Navigate to Reports page
2. Check if reports list displays
3. Test report generation (if emails exist)
4. Test export functionality
5. Test different report types

**Expected Results**:
- Page loads successfully
- Report options are visible
- Export buttons work
- Reports generate correctly

**Status**: ✅ Ready to test

---

### 6. Analytics Page ✅

**Test Steps**:
1. Navigate to Analytics page
2. Check visualizations
3. Test date range selection
4. Test category filtering
5. Check sender analytics

**Expected Results**:
- Visualizations render
- Filters work
- Data displays correctly (may be empty)

**Status**: ✅ Ready to test

---

## Testing with Sample Data

### Option 1: Import Test Emails

If you have Gmail OAuth token:
```bash
# Extract a few test emails
python scripts/email_operations/fetch_full_emails.py --max 10
```

### Option 2: Create Test Data Manually

```python
from src.db.database import get_engine, get_session_local
from src.models.email_models import Email, Category
from datetime import datetime

engine = get_engine()
session = get_session_local(engine)()

# Create test email
test_email = Email(
    gmail_id="test_123",
    subject="Test Email",
    from_email="test@example.com",
    from_name="Test User",
    body_text="This is a test email body",
    date=datetime.now(),
    category="test"
)
session.add(test_email)
session.commit()
session.close()
```

---

## Known Issues & Limitations

### 1. Python 3.14 + ChromaDB Compatibility ⚠️
- **Issue**: ChromaDB uses Pydantic v1, incompatible with Python 3.14
- **Impact**: Semantic Search and RAG Chat are disabled
- **Workaround**: Use Python 3.11 or 3.12 for full functionality
- **Status**: Expected behavior, documented

### 2. Empty Database
- **Issue**: No emails in database initially
- **Impact**: Some features show empty states
- **Solution**: Import emails via Gmail API or create test data

### 3. Ollama Model Verification Warning
- **Issue**: Minor warning during model verification
- **Impact**: None - service works correctly
- **Status**: Non-critical, can be ignored

---

## Feature Testing Priority

### High Priority (Core Features)
1. ✅ Dashboard - Basic UI and navigation
2. ✅ Browse - Email listing and viewing
3. ✅ Search - Keyword search functionality
4. ✅ Reports - Report generation

### Medium Priority (Enhanced Features)
5. ⚠️ Chat/RAG - Will show unavailable message
6. ✅ Analytics - Visualizations and insights

### Low Priority (Nice to Have)
7. Advanced filters
8. Export functionality
9. Keyboard shortcuts

---

## Quick Test Commands

```bash
# Check app is running
curl http://localhost:8501

# Check database
python -c "from src.db.database import get_engine, get_session_local; from src.models.email_models import Email; engine = get_engine(); session = get_session_local(engine)(); print(f'Emails: {session.query(Email).count()}'); session.close()"

# Check Ollama
ollama run llama3.1:8b "Hello"

# Test services
python test_app_features.py
```

---

## Next Steps

1. ✅ Application is running
2. ✅ Core features are available
3. ⚠️ Test with sample data (optional)
4. ⚠️ For full RAG/Chat: Switch to Python 3.11/3.12

---

## Application URLs

- **Local**: http://localhost:8501
- **Network**: http://192.168.29.110:8501
- **External**: http://49.43.40.92:8501

---

**Last Updated**: $(date)
**Status**: ✅ Application Running and Ready for Testing
