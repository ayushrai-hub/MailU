# Integration Testing Implementation Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions

**Role**: You are a Senior Integration Test Engineer specializing in component integration, system testing, and end-to-end workflow validation.

**System Context**: You are implementing integration tests for MailU that verify components work together correctly. Integration tests must test real interactions between modules, use real databases, and verify complete workflows.

**Execution Mode**: Follow this prompt systematically. Create integration tests that verify component interactions, data flow, and system behavior. Tests must use real components where possible, not mocks.

**Quality Standard**: Production-ready integration tests that catch integration bugs, verify data flow, test real workflows, and ensure system reliability.

---

## Integration Test Requirements

### Core Principles

1. **Real Integration**: Test actual component interactions, not mocked
2. **Data Flow**: Verify data flows correctly through the system
3. **State Management**: Test state changes and persistence
4. **Error Propagation**: Verify errors propagate correctly
5. **Performance**: Integration tests should complete in reasonable time
6. **Isolation**: Each test cleans up after itself

### Test Structure

```python
"""
Integration Test: [Component A] + [Component B]

Tests: Integration between components
Data Flow: [Component A] → [Component B] → [Result]
State Changes: [What state changes]
"""

import pytest
from src.component_a import ComponentA
from src.component_b import ComponentB
from src.db.database import get_db_session

class TestComponentAComponentBIntegration:
    """Integration tests for ComponentA and ComponentB"""
    
    def test_component_a_to_b_data_flow(self):
        """
        Test: Data flow from ComponentA to ComponentB
        Against: Integration requirement [X]
        Expected: Data correctly transformed and passed
        """
        # Arrange
        component_a = ComponentA()
        component_b = ComponentB()
        test_input = create_test_data()
        
        # Act
        result_a = component_a.process(test_input)
        result_b = component_b.process(result_a)
        
        # Assert
        assert result_b is not None
        assert result_b.contains_expected_data(result_a)
        verify_data_integrity(result_a, result_b)
```

---

## Integration Points to Test

### 1. Gmail API → Email Parser → Database

**Test Flow**:
```
Gmail API → Fetch Email → Parse Email → Store in Database
```

**Test Requirements**:
- [ ] Fetch email from Gmail API
- [ ] Parse email structure correctly
- [ ] Store parsed email in database
- [ ] Verify data integrity throughout flow
- [ ] Test with various email types (HTML, plain text, attachments)

**Edge Cases**:
- [ ] Malformed emails from Gmail
- [ ] Very large emails
- [ ] Emails with encoding issues
- [ ] Emails with missing fields

**Test File**: `tests/integration/test_gmail_parser_db_integration.py`

### 2. Database → Classification → Database Update

**Test Flow**:
```
Database → Load Email → Classify → Update Category → Save
```

**Test Requirements**:
- [ ] Load email from database
- [ ] Classify email correctly
- [ ] Update category in database
- [ ] Verify category persisted correctly
- [ ] Test batch classification

**Edge Cases**:
- [ ] Unclassified emails
- [ ] Ambiguous categories
- [ ] Classification failures
- [ ] Database transaction rollback

**Test File**: `tests/integration/test_db_classification_integration.py`

### 3. Database → Embeddings → ChromaDB

**Test Flow**:
```
Database → Load Emails → Generate Embeddings → Store in ChromaDB
```

**Test Requirements**:
- [ ] Load emails from database
- [ ] Generate embeddings correctly
- [ ] Store embeddings in ChromaDB with metadata
- [ ] Verify embeddings retrievable
- [ ] Test batch processing

**Edge Cases**:
- [ ] Empty email content
- [ ] Very long emails (chunking)
- [ ] ChromaDB connection failures
- [ ] Embedding generation failures

**Test File**: `tests/integration/test_db_embeddings_chromadb_integration.py`

### 4. ChromaDB → Semantic Search → RAG → LLM

**Test Flow**:
```
Query → Semantic Search → Retrieve Context → RAG → LLM → Response
```

**Test Requirements**:
- [ ] Query generates embedding
- [ ] Semantic search retrieves relevant emails
- [ ] Context formatted correctly for RAG
- [ ] RAG generates proper prompt
- [ ] LLM returns valid response
- [ ] Response includes source citations

**Edge Cases**:
- [ ] No matching emails
- [ ] Ambiguous queries
- [ ] LLM service unavailable
- [ ] Very long contexts

**Test File**: `tests/integration/test_search_rag_llm_integration.py`

### 5. Full Pipeline: Gmail → Database → Classification → Embeddings → Search

**Test Flow**:
```
Gmail → Parse → Store → Classify → Embed → Search
```

**Test Requirements**:
- [ ] Complete pipeline works end-to-end
- [ ] Data integrity maintained throughout
- [ ] Performance acceptable
- [ ] Error handling works at each stage

**Edge Cases**:
- [ ] Pipeline failures at various stages
- [ ] Large batch processing
- [ ] Concurrent operations

**Test File**: `tests/integration/test_full_pipeline_integration.py`

### 6. Authentication → Gmail Service → Email Operations

**Test Flow**:
```
OAuth → Authenticate → Gmail Service → Fetch Emails
```

**Test Requirements**:
- [ ] OAuth authentication works
- [ ] Credentials passed to Gmail service
- [ ] Gmail service can fetch emails
- [ ] Token refresh works automatically

**Edge Cases**:
- [ ] Expired tokens
- [ ] Invalid credentials
- [ ] Network failures
- [ ] Rate limiting

**Test File**: `tests/integration/test_auth_gmail_integration.py`

### 7. Database → Thread Analysis → Database Update

**Test Flow**:
```
Database → Load Emails → Analyze Threads → Update Thread Table
```

**Test Requirements**:
- [ ] Threads correctly identified
- [ ] Thread metadata extracted
- [ ] Thread relationships stored
- [ ] Thread updates work

**Edge Cases**:
- [ ] Emails without thread_id
- [ ] Very long threads
- [ ] Orphaned emails

**Test File**: `tests/integration/test_db_thread_analysis_integration.py`

### 8. Database → Summarization → Database Update

**Test Flow**:
```
Database → Load Email → Summarize → Update Summary Field
```

**Test Requirements**:
- [ ] Email loaded from database
- [ ] Summary generated correctly
- [ ] Summary stored in database
- [ ] Summary quality acceptable

**Edge Cases**:
- [ ] Empty emails
- [ ] Very long emails
- [ ] LLM service failures

**Test File**: `tests/integration/test_db_summarization_integration.py`

---

## Integration Test Standards

### Test Database Setup

```python
# tests/conftest.py
import pytest
from src.db.database import Base, engine, SessionLocal

@pytest.fixture(scope="function")
def test_db():
    """Create test database for each test"""
    # Create test database
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture
def sample_emails_in_db(test_db):
    """Create sample emails in test database"""
    emails = [create_test_email() for _ in range(10)]
    test_db.add_all(emails)
    test_db.commit()
    return emails
```

### Real Component Testing

```python
# Use real components, not mocks
def test_real_integration():
    """Test with real components"""
    # Use real database
    db = get_test_db_session()
    
    # Use real Gmail service (with test credentials)
    gmail_service = GmailService(test_credentials)
    
    # Use real parser
    parser = EmailParser()
    
    # Test real integration
    email_id = gmail_service.list_emails(max_results=1)[0]
    email_data = gmail_service.get_email(email_id)
    parsed = parser.parse_message(email_data)
    
    # Store in real database
    email = Email(**parsed)
    db.add(email)
    db.commit()
    
    # Verify
    stored = db.query(Email).filter_by(gmail_id=parsed['gmail_id']).first()
    assert stored is not None
    assert stored.subject == parsed['subject']
```

### Data Integrity Verification

```python
def verify_data_integrity(source_data, target_data):
    """Verify data integrity through integration"""
    # Check required fields preserved
    assert target_data.gmail_id == source_data['gmail_id']
    assert target_data.subject == source_data['subject']
    
    # Check data transformations correct
    assert len(target_data.body_text) > 0
    
    # Check relationships maintained
    if 'thread_id' in source_data:
        assert target_data.thread_id == source_data['thread_id']
```

---

## Performance Requirements

### Integration Test Performance

- **Single Integration Test**: <5 seconds
- **Test Suite**: <10 minutes
- **Database Operations**: <1 second per operation
- **API Calls**: <2 seconds per call

### Load Testing

```python
def test_batch_processing_performance():
    """Test batch processing performance"""
    import time
    
    start = time.time()
    # Process 100 emails
    process_batch(100)
    duration = time.time() - start
    
    # Should complete in reasonable time
    assert duration < 60  # 60 seconds for 100 emails
    assert duration / 100 < 1  # <1 second per email
```

---

## Error Handling Integration Tests

### Error Propagation

```python
def test_error_propagation_through_pipeline():
    """Test errors propagate correctly"""
    # Simulate error at one stage
    with patch('src.services.gmail_service.GmailService.get_email') as mock:
        mock.side_effect = Exception("API Error")
        
        # Error should propagate
        with pytest.raises(Exception) as exc_info:
            pipeline.process_email("invalid_id")
        
        assert "API Error" in str(exc_info.value)
```

### Recovery Testing

```python
def test_pipeline_recovery_after_error():
    """Test pipeline recovers after error"""
    # First email fails
    with patch('src.parsers.email_parser.parse_message') as mock:
        mock.side_effect = [Exception("Parse error"), None]
        
        # Should skip failed email and continue
        results = pipeline.process_batch([email1, email2])
        
        assert len(results['success']) == 1
        assert len(results['failed']) == 1
```

---

## Verification Checklist

- [ ] All integration points tested
- [ ] Data flow verified
- [ ] Error propagation tested
- [ ] Performance acceptable
- [ ] Real components used (not all mocks)
- [ ] Database state managed correctly
- [ ] Tests clean up after themselves
- [ ] Tests are independent

---

## Success Criteria

✅ **Integration Tests Complete When**:
- [ ] All integration points have tests
- [ ] Data flow verified end-to-end
- [ ] Error handling tested
- [ ] Performance requirements met
- [ ] Tests use real components where possible
- [ ] Database operations tested
- [ ] Full pipeline tested

---

**Next**: [Database Testing Prompt](./03_database_testing_prompt.md)
