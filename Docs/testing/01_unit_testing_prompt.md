# Unit Testing Implementation Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions

**Role**: You are a Senior QA Engineer and Test Architect specializing in comprehensive unit testing, test-driven development, and code quality assurance.

**System Context**: You are implementing unit tests for MailU, an intelligent email management system. Unit tests must be brutal, comprehensive, and test every function, method, and edge case. Tests must follow DRY principles, be maintainable, and achieve >90% code coverage.

**Execution Mode**: Follow this prompt systematically. Create tests for each module in the codebase. Each test must be independent, fast, and test real functionality, not hardcoded values.

**Quality Standard**: Production-ready unit tests that catch bugs, test edge cases, verify error handling, and ensure code reliability. Tests must be self-documenting and follow industry standards.

---

## Testing Requirements

### Core Principles

1. **Brutal Testing**: Test every function, every edge case, every error path
2. **No Hardcoding**: Use fixtures, factories, and real data structures
3. **DRY First**: Reuse test utilities, fixtures, and helpers
4. **Real Testing**: Test actual functionality, not mocks unless necessary
5. **Documentation**: Each test documents what it tests and against what requirements
6. **Performance**: Tests must run fast (<1 second per test file)
7. **Isolation**: Each test is independent and can run in any order

### Test Structure

```python
"""
Test Module: [Module Name]

Tests against: [Requirements Document/Specification]
Coverage Target: >90%
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from src.module import ModuleClass

class TestModuleClass:
    """Test suite for ModuleClass"""
    
    def test_function_normal_case(self):
        """
        Test: [Function Name] - Normal operation
        Against: Requirement [X] - [Description]
        Expected: [Expected behavior]
        """
        # Arrange
        test_data = create_test_fixture()
        
        # Act
        result = ModuleClass.function(test_data)
        
        # Assert
        assert result == expected_result
        assert isinstance(result, expected_type)
    
    def test_function_edge_case_empty_input(self):
        """
        Test: [Function Name] - Empty input handling
        Against: Error handling requirement
        Expected: Raises ValueError or returns appropriate default
        """
        # Arrange
        empty_input = ""
        
        # Act & Assert
        with pytest.raises(ValueError):
            ModuleClass.function(empty_input)
    
    def test_function_error_handling(self):
        """
        Test: [Function Name] - Error handling
        Against: Robustness requirement
        Expected: Graceful error handling with proper logging
        """
        # Arrange
        invalid_input = create_invalid_data()
        
        # Act
        with pytest.raises(ExpectedException) as exc_info:
            ModuleClass.function(invalid_input)
        
        # Assert
        assert "expected error message" in str(exc_info.value)
```

---

## Modules to Test

### 1. Authentication Module (`src/auth/gmail_oauth.py`)

**Test Requirements**:
- [ ] `authenticate()` - OAuth flow, token generation, refresh logic
- [ ] `refresh_token()` - Token refresh, expired token handling
- [ ] `get_credentials()` - Loading credentials, missing file handling
- [ ] `revoke_token()` - Token revocation

**Edge Cases**:
- [ ] Invalid credentials file
- [ ] Expired tokens
- [ ] Network failures
- [ ] User cancellation
- [ ] Corrupted token.json
- [ ] Missing environment variables

**Error Handling**:
- [ ] Invalid OAuth flow
- [ ] Token refresh failures
- [ ] File permission errors
- [ ] JSON parsing errors

**Test File**: `tests/unit/test_gmail_oauth.py`

### 2. Email Parser (`src/parsers/email_parser.py`)

**Test Requirements**:
- [ ] `parse_message()` - Complete email parsing
- [ ] `parse_headers()` - All header fields extraction
- [ ] `parse_email_body()` - HTML and plain text extraction
- [ ] `html_to_text()` - HTML conversion, encoding handling
- [ ] `parse_attachments()` - Attachment metadata extraction

**Edge Cases**:
- [ ] Empty emails
- [ ] Malformed MIME structures
- [ ] Nested multipart emails
- [ ] Very long emails (>10KB)
- [ ] Emails with only HTML
- [ ] Emails with only plain text
- [ ] Emails with encoding issues (UTF-8, ISO-8859-1)
- [ ] Emails with inline images
- [ ] Emails with missing headers

**Error Handling**:
- [ ] Invalid MIME structure
- [ ] Missing required headers
- [ ] Corrupted email data
- [ ] Encoding errors

**Test File**: `tests/unit/test_email_parser.py`

### 3. Gmail Service (`src/services/gmail_service.py`)

**Test Requirements**:
- [ ] `list_emails()` - Email ID listing, pagination
- [ ] `get_email()` - Single email retrieval
- [ ] `fetch_all_message_ids()` - Complete ID fetching
- [ ] `fetch_and_parse_emails()` - Batch processing

**Edge Cases**:
- [ ] Empty mailbox
- [ ] Rate limit exceeded
- [ ] Network timeouts
- [ ] Invalid message IDs
- [ ] Large result sets (>1000 emails)
- [ ] API quota exceeded

**Error Handling**:
- [ ] Gmail API errors (400, 401, 403, 429, 500)
- [ ] Network failures
- [ ] Timeout handling
- [ ] Retry logic verification

**Test File**: `tests/unit/test_gmail_service.py`

### 4. Database Models (`src/models/email_models.py`)

**Test Requirements**:
- [ ] Email model creation, validation
- [ ] Attachment model relationships
- [ ] Thread model relationships
- [ ] Model serialization (to_dict)
- [ ] Model constraints and validations

**Edge Cases**:
- [ ] NULL values in required fields
- [ ] Very long strings (>1000 chars)
- [ ] Invalid email addresses
- [ ] Invalid dates
- [ ] Foreign key constraints

**Error Handling**:
- [ ] Invalid data types
- [ ] Constraint violations
- [ ] Relationship errors

**Test File**: `tests/unit/test_email_models.py`

### 5. Classification (`src/classification/`)

**Test Requirements**:
- [ ] Rule-based classifier - keyword matching, domain detection
- [ ] Zero-shot classifier - model loading, classification
- [ ] Hybrid classifier - combination logic, confidence scoring

**Edge Cases**:
- [ ] Empty email content
- [ ] Very short emails (<10 words)
- [ ] Very long emails (>5000 words)
- [ ] Ambiguous categories
- [ ] Unknown categories
- [ ] Mixed language content

**Error Handling**:
- [ ] Model loading failures
- [ ] Memory errors
- [ ] Invalid input types

**Test File**: `tests/unit/test_classification.py`

### 6. Embeddings (`src/embeddings/embedding_service.py`)

**Test Requirements**:
- [ ] `generate_embedding()` - Single embedding generation
- [ ] `generate_embeddings_batch()` - Batch processing
- [ ] Model loading and initialization

**Edge Cases**:
- [ ] Empty text input
- [ ] Very long text (>512 tokens)
- [ ] Special characters, emojis
- [ ] Unicode text
- [ ] Batch size limits

**Error Handling**:
- [ ] Model loading failures
- [ ] Memory errors
- [ ] Invalid input types

**Test File**: `tests/unit/test_embedding_service.py`

### 7. Vector Database (`src/vector_db/chroma_service.py`)

**Test Requirements**:
- [ ] Collection creation and management
- [ ] Embedding storage and retrieval
- [ ] Query operations
- [ ] Metadata handling

**Edge Cases**:
- [ ] Empty collections
- [ ] Large collections (>10K embeddings)
- [ ] Duplicate IDs
- [ ] Invalid metadata
- [ ] Query with no results

**Error Handling**:
- [ ] Connection failures
- [ ] Invalid queries
- [ ] Storage errors

**Test File**: `tests/unit/test_chroma_service.py`

### 8. RAG Service (`src/rag/rag_service.py`)

**Test Requirements**:
- [ ] Context retrieval
- [ ] Prompt generation
- [ ] Response formatting
- [ ] Conversation history

**Edge Cases**:
- [ ] Empty query
- [ ] No matching emails
- [ ] Very long queries
- [ ] Ambiguous queries
- [ ] Multi-turn conversations

**Error Handling**:
- [ ] LLM service failures
- [ ] Timeout errors
- [ ] Invalid responses

**Test File**: `tests/unit/test_rag_service.py`

---

## Test Implementation Standards

### Fixtures and Factories

```python
# tests/conftest.py
import pytest
from src.models.email_models import Email, Attachment

@pytest.fixture
def sample_email_data():
    """Factory for email test data"""
    return {
        "gmail_id": "test_email_123",
        "thread_id": "thread_456",
        "from_email": "test@example.com",
        "subject": "Test Email",
        "body_text": "Test content",
        "date": datetime.now()
    }

@pytest.fixture
def sample_email(sample_email_data):
    """Create Email instance for testing"""
    return Email(**sample_email_data)

@pytest.fixture
def mock_gmail_service():
    """Mock Gmail service for testing"""
    with patch('src.services.gmail_service.GmailService') as mock:
        yield mock
```

### Test Utilities

```python
# tests/utils/test_helpers.py
def create_test_email(**kwargs):
    """Helper to create test email with defaults"""
    defaults = {
        "gmail_id": f"test_{uuid.uuid4()}",
        "subject": "Test Subject",
        "body_text": "Test body"
    }
    defaults.update(kwargs)
    return Email(**defaults)

def assert_email_structure(email):
    """Assert email has required structure"""
    assert hasattr(email, 'gmail_id')
    assert hasattr(email, 'subject')
    assert hasattr(email, 'body_text')
    # ... more assertions
```

### Mocking Strategy

```python
# Use real implementations when possible
# Mock only external dependencies:
# - Gmail API calls
# - LLM API calls
# - File I/O (when testing logic, not I/O)
# - Network requests

# Example: Mock Gmail API
@patch('src.services.gmail_service.build')
def test_fetch_emails(mock_build):
    """Test email fetching with mocked Gmail API"""
    # Setup mock
    mock_service = MagicMock()
    mock_build.return_value.users.return_value.messages.return_value = mock_service
    mock_service.list.return_value.execute.return_value = {
        'messages': [{'id': '123'}]
    }
    
    # Test
    service = GmailService(credentials)
    emails = service.list_emails()
    
    # Assert
    assert len(emails) == 1
    assert emails[0] == '123'
```

---

## Test Execution

### Running Tests

```bash
# Run all unit tests
pytest tests/unit/ -v

# Run specific test file
pytest tests/unit/test_email_parser.py -v

# Run with coverage
pytest tests/unit/ --cov=src --cov-report=html

# Run specific test
pytest tests/unit/test_email_parser.py::TestEmailParser::test_parse_headers -v
```

### Coverage Requirements

- **Overall Coverage**: >80%
- **Critical Modules**: >90%
- **New Code**: 100%
- **Error Handling**: 100% (all error paths tested)

### Test Performance

- **Individual Test**: <100ms
- **Test File**: <5 seconds
- **Full Suite**: <2 minutes

---

## Verification Checklist

Before marking unit tests complete:

- [ ] All functions have tests
- [ ] All edge cases covered
- [ ] All error paths tested
- [ ] No hardcoded test data (use fixtures)
- [ ] Tests are independent and can run in any order
- [ ] Tests are fast (<100ms each)
- [ ] Coverage >90% for tested modules
- [ ] Tests document what they test
- [ ] Tests follow DRY principles
- [ ] No duplicate test logic

---

## Success Criteria

✅ **Unit Tests Complete When**:
- [ ] All modules have comprehensive test suites
- [ ] >90% code coverage achieved
- [ ] All edge cases tested
- [ ] All error handling verified
- [ ] Tests run fast and reliably
- [ ] Tests are maintainable and well-documented
- [ ] No hardcoded values, use fixtures
- [ ] Tests follow industry standards

---

**Next**: [Integration Testing Prompt](./02_integration_testing_prompt.md)
