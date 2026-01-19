# End-to-End Testing Implementation Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions

**Role**: You are a Senior E2E Test Engineer specializing in end-to-end workflow testing, user journey testing, system integration testing, and complete system validation.

**System Context**: You are implementing end-to-end tests for MailU that verify complete user workflows, system integration, and real-world usage scenarios.

**Execution Mode**: Follow this prompt systematically. Create tests that verify complete workflows from start to finish, test real user scenarios, and ensure the system works as a whole.

**Quality Standard**: Production-ready E2E tests that verify complete workflows, test user journeys, validate system integration, and ensure system reliability.

---

## E2E Test Requirements

### Core Principles

1. **Complete Workflows**: Test full user workflows
2. **Real Scenarios**: Test real-world usage
3. **System Integration**: Test all components together
4. **User Perspective**: Test from user's viewpoint
5. **Data Integrity**: Verify data integrity throughout

### Test Structure

```python
"""
E2E Test: [User Workflow]

Tests: [Complete workflow]
User Journey: [User's path through system]
Expected: [End result]
"""

import pytest
from src.system import MailUSystem

class TestEndToEndWorkflows:
    """End-to-end workflow tests"""
    
    def test_complete_email_processing_workflow(self):
        """
        Test: Complete email processing workflow
        User Journey: Authenticate → Fetch → Parse → Store → Classify → Search
        Expected: All steps complete successfully
        """
        # Arrange
        system = MailUSystem()
        
        # Act - Complete workflow
        # 1. Authenticate
        system.authenticate()
        
        # 2. Fetch emails
        emails = system.fetch_emails(max_results=10)
        
        # 3. Parse and store
        for email_data in emails:
            parsed = system.parse_email(email_data)
            system.store_email(parsed)
        
        # 4. Classify
        system.classify_all_emails()
        
        # 5. Search
        results = system.search("test query")
        
        # Assert
        assert len(results) > 0
        verify_complete_workflow_integrity(system)
```

---

## E2E Workflows to Test

### 1. Complete Email Processing Pipeline

**Workflow**:
```
OAuth → Fetch Emails → Parse → Store → Classify → Embed → Search
```

**Test Requirements**:
- [ ] Complete pipeline works end-to-end
- [ ] Data integrity maintained
- [ ] Performance acceptable
- [ ] Error handling works

**Test File**: `tests/e2e/test_complete_email_pipeline.py`

### 2. User Authentication and Setup

**Workflow**:
```
OAuth Setup → Authenticate → Verify Access → First Email Fetch
```

**Test Requirements**:
- [ ] OAuth flow completes
- [ ] Authentication persists
- [ ] Can fetch emails after auth
- [ ] Token refresh works

**Test File**: `tests/e2e/test_user_setup_workflow.py`

### 3. Email Search and Retrieval

**Workflow**:
```
Search Query → Semantic Search → Retrieve Results → Display → Open in Gmail
```

**Test Requirements**:
- [ ] Search returns relevant results
- [ ] Results display correctly
- [ ] Can open emails in Gmail
- [ ] Filters work

**Test File**: `tests/e2e/test_search_workflow.py`

### 4. RAG Chat Workflow

**Workflow**:
```
User Query → Context Retrieval → RAG → LLM → Response → Display
```

**Test Requirements**:
- [ ] Query processed correctly
- [ ] Relevant context retrieved
- [ ] Response generated
- [ ] Sources cited
- [ ] Conversation history maintained

**Test File**: `tests/e2e/test_rag_chat_workflow.py`

### 5. Report Generation Workflow

**Workflow**:
```
Select Date Range → Generate Report → Export → Download
```

**Test Requirements**:
- [ ] Report generated correctly
- [ ] Data accurate
- [ ] Export works
- [ ] Download successful

**Test File**: `tests/e2e/test_report_generation_workflow.py`

### 6. Batch Processing Workflow

**Workflow**:
```
Fetch All Emails → Batch Parse → Batch Store → Batch Classify → Batch Embed
```

**Test Requirements**:
- [ ] Large batches processed
- [ ] Progress tracked
- [ ] Errors handled
- [ ] Performance acceptable

**Test File**: `tests/e2e/test_batch_processing_workflow.py`

---

## E2E Test Standards

### Complete System Testing

```python
def test_complete_system_workflow():
    """Test complete system workflow"""
    # Initialize system
    system = MailUSystem()
    
    # Step 1: Setup
    system.setup()
    assert system.is_authenticated()
    
    # Step 2: Data ingestion
    system.sync_emails(max_results=100)
    assert system.get_email_count() > 0
    
    # Step 3: Processing
    system.process_all_emails()
    assert all(e.category for e in system.get_emails())
    
    # Step 4: Search
    results = system.search("test")
    assert len(results) > 0
    
    # Step 5: Chat
    response = system.chat("What emails mention assignments?")
    assert response is not None
    assert "source" in response.lower() or "email" in response.lower()
```

### User Journey Testing

```python
def test_user_journey_new_user():
    """Test new user journey"""
    # New user setup
    user = NewUser()
    
    # 1. First time setup
    user.authenticate()
    assert user.is_setup()
    
    # 2. First sync
    user.sync_emails()
    assert user.has_emails()
    
    # 3. First search
    results = user.search("important")
    assert len(results) > 0
    
    # 4. First chat
    response = user.chat("Summarize my emails")
    assert response is not None
```

### Data Integrity Verification

```python
def verify_e2e_data_integrity(system):
    """Verify data integrity through E2E workflow"""
    # Check database
    db_count = system.get_database_email_count()
    
    # Check ChromaDB
    chroma_count = system.get_chromadb_count()
    
    # Check consistency
    assert db_count == chroma_count
    
    # Check data quality
    emails = system.get_emails()
    assert all(e.gmail_id for e in emails)
    assert all(e.subject for e in emails)
    assert all(e.category for e in emails)
```

---

## E2E Test Fixtures

```python
# tests/conftest.py
@pytest.fixture
def complete_system():
    """Complete system for E2E testing"""
    system = MailUSystem()
    system.setup()
    system.sync_emails(max_results=50)
    system.process_all_emails()
    return system

@pytest.fixture
def authenticated_system():
    """Authenticated system for E2E testing"""
    system = MailUSystem()
    system.authenticate()
    return system
```

---

## Verification Checklist

- [ ] All user workflows tested
- [ ] Complete pipelines tested
- [ ] Data integrity verified
- [ ] Performance acceptable
- [ ] Error handling works
- [ ] User experience verified

---

## Success Criteria

✅ **E2E Tests Complete When**:
- [ ] All user workflows tested
- [ ] Complete pipelines work
- [ ] Data integrity maintained
- [ ] Performance acceptable
- [ ] System works as a whole

---

**Next**: [Testing Implementation Guide](./11_testing_implementation_guide.md)
