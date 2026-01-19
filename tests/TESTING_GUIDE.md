# Testing Guide for MailU

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Test Suite Summary

Comprehensive test suite created for Day 1 & Day 2 functionality following the patterns in `Docs/testing/` folder.

## Test Files Created

### 1. Test Infrastructure
- ✅ `tests/conftest.py` - Shared fixtures and configuration
- ✅ `tests/pytest.ini` - Pytest configuration
- ✅ `tests/fixtures/__init__.py` - Fixtures module
- ✅ `tests/utils/test_helpers.py` - Test helper utilities

### 2. Unit Tests (Day 1 - Gmail API & Parsing)

**`tests/unit/test_email_parser.py`** - Email Parser Tests
- ✅ `test_decode_base64_normal` - Base64 decoding
- ✅ `test_decode_base64_with_padding` - Padding fallback
- ✅ `test_parse_headers_normal` - Header parsing
- ✅ `test_parse_headers_empty` - Empty headers
- ✅ `test_parse_date_valid` - Valid date parsing
- ✅ `test_parse_date_invalid` - Invalid date handling
- ✅ `test_parse_date_none` - None input handling
- ✅ `test_html_to_text_normal` - HTML to text conversion
- ✅ `test_html_to_text_removes_scripts` - Script/style removal
- ✅ `test_html_to_text_empty` - Empty HTML
- ✅ `test_html_to_text_invalid` - Invalid HTML handling
- ✅ `test_parse_email_body_simple_text` - Simple text email
- ✅ `test_parse_email_body_multipart` - Multipart email
- ✅ `test_parse_attachments_with_attachments` - Attachment extraction
- ✅ `test_parse_attachments_no_attachments` - No attachments
- ✅ `test_parse_message_complete` - Complete parsing
- ✅ `test_parse_message_extracts_thread_info` - Thread info extraction
- ✅ `test_parse_message_handles_missing_fields` - Missing fields handling

**`tests/unit/test_gmail_service.py`** - Gmail Service Tests
- ✅ `test_init_success` - Service initialization
- ✅ `test_list_emails_success` - Email listing
- ✅ `test_list_emails_with_pagination` - Pagination handling
- ✅ `test_list_emails_with_query` - Query filtering
- ✅ `test_list_emails_rate_limiting` - Rate limiting
- ✅ `test_get_email_success` - Email fetching
- ✅ `test_fetch_all_message_ids_empty` - Empty results
- ✅ `test_fetch_all_message_ids_with_limit` - Limit support

### 3. Unit Tests (Day 2 - Database & Batch Processing)

**`tests/unit/test_email_sync_service.py`** - Email Sync Service Tests
- ✅ `test_init_success` - Service initialization
- ✅ `test_email_exists_true` - Duplicate detection (exists)
- ✅ `test_email_exists_false` - Duplicate detection (not exists)
- ✅ `test_store_email_success` - Email storage
- ✅ `test_store_email_duplicate` - Duplicate handling
- ✅ `test_store_email_extracts_read_starred` - Read/starred extraction
- ✅ `test_store_attachments_success` - Attachment storage
- ✅ `test_update_thread_create_new` - Thread creation
- ✅ `test_update_thread_update_existing` - Thread updates
- ✅ `test_process_batch_success` - Batch processing

**`tests/unit/test_data_validator.py`** - Data Validator Tests
- ✅ `test_validate_email_valid` - Valid email validation
- ✅ `test_validate_email_missing_gmail_id` - Missing field validation
- ✅ `test_validate_email_invalid_email_format` - Email format validation
- ✅ `test_validate_email_future_date` - Future date detection
- ✅ `test_validate_email_missing_body` - Missing body validation
- ✅ `test_validate_all_emails_empty` - Empty database handling
- ✅ `test_clean_email_data_normal` - Data cleaning
- ✅ `test_fix_common_issues` - Auto-fix functionality

### 4. Database Tests

**`tests/database/test_models.py`** - Database Model Tests
- ✅ `test_create_email_success` - Email creation
- ✅ `test_email_unique_gmail_id` - Unique constraint
- ✅ `test_email_to_dict` - Serialization
- ✅ `test_email_repr` - Debug representation
- ✅ `test_create_attachment_success` - Attachment creation
- ✅ `test_attachment_cascade_delete` - Cascade delete
- ✅ `test_attachment_to_dict` - Serialization
- ✅ `test_create_thread_success` - Thread creation
- ✅ `test_thread_unique_gmail_thread_id` - Unique constraint
- ✅ `test_thread_to_dict` - Serialization
- ✅ `test_email_attachment_one_to_many` - Relationship
- ✅ `test_email_thread_many_to_one` - Relationship

### 5. Integration Tests

**`tests/integration/test_gmail_parser_db_integration.py`** - Integration Tests
- ✅ `test_full_pipeline_single_email` - End-to-end single email
- ✅ `test_full_pipeline_with_attachments` - Email with attachments
- ✅ `test_batch_sync_integration` - Batch processing integration
- ✅ `test_thread_creation_integration` - Thread management integration

## Installation

Install test dependencies:

```bash
pip install pytest pytest-cov pytest-mock
```

Or add to requirements.txt:
```txt
pytest==7.4.3
pytest-cov==4.1.0
pytest-mock==3.12.0
```

## Running Tests

### Run All Tests
```bash
pytest tests/
```

### Run with Coverage
```bash
pytest tests/ --cov=src --cov-report=html
```

### Run Specific Category
```bash
# Unit tests
pytest tests/unit/

# Database tests
pytest tests/database/

# Integration tests
pytest tests/integration/
```

## Test Coverage

Targets:
- **Overall**: >70%
- **Critical Modules**: >90%
- **New Code**: 100%

## Test Principles

1. **Brutal Testing**: Test every function, edge case, error path
2. **No Hardcoding**: Use fixtures and real data structures
3. **DRY**: Reuse test utilities and fixtures
4. **Real Testing**: Test actual functionality, not just mocks
5. **Documentation**: Each test documents what it tests
6. **Performance**: Tests run fast (<1 second per test file)
7. **Isolation**: Each test is independent

## Test Structure

Each test follows the pattern:
```python
def test_function_name(self):
    """
    Test: [Function Name] - [Scenario]
    Against: [Requirement Document/Specification]
    Expected: [Expected behavior]
    """
    # Arrange
    test_data = create_test_fixture()
    
    # Act
    result = function_to_test(test_data)
    
    # Assert
    assert result == expected_result
```

## Next Steps

1. Install pytest and dependencies
2. Run test suite to verify all tests pass
3. Check coverage reports
4. Add more edge case tests as needed
5. Add performance tests for batch processing
6. Add security tests for authentication

## Notes

- Tests use separate test database (`test_mailu.db`)
- Each test gets fresh database session
- External APIs are mocked where possible
- Integration tests may require valid OAuth token for full testing
