# MailU Test Suite

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

Comprehensive test suite for MailU email intelligence system covering Day 1 (Gmail API integration) and Day 2 (Database storage & batch processing) functionality.

## Test Structure

```
tests/
├── conftest.py              # Shared fixtures and configuration
├── pytest.ini              # Pytest configuration
├── fixtures/               # Test fixtures
├── utils/                  # Test utilities
│   └── test_helpers.py     # Helper functions
├── unit/                   # Unit tests
│   ├── test_email_parser.py
│   ├── test_gmail_service.py
│   ├── test_email_sync_service.py
│   └── test_data_validator.py
├── integration/            # Integration tests
│   └── test_gmail_parser_db_integration.py
└── database/              # Database tests
    └── test_models.py
```

## Running Tests

### Run All Tests
```bash
cd /Users/ayushrai/MailU
source venv/bin/activate
pytest tests/
```

### Run Specific Test Categories
```bash
# Unit tests only
pytest tests/unit/

# Integration tests only
pytest tests/integration/

# Database tests only
pytest tests/database/
```

### Run with Coverage
```bash
pytest tests/ --cov=src --cov-report=html
```

### Run Specific Test File
```bash
pytest tests/unit/test_email_parser.py
```

### Run Specific Test
```bash
pytest tests/unit/test_email_parser.py::TestEmailParser::test_parse_message_complete
```

## Test Coverage

### Day 1 Tests (Gmail API & Parsing)

**Unit Tests:**
- ✅ Email Parser (`test_email_parser.py`)
  - Base64 decoding
  - Header parsing
  - Date parsing
  - HTML to text conversion
  - Email body extraction
  - Attachment extraction
  - Complete message parsing

- ✅ Gmail Service (`test_gmail_service.py`)
  - Service initialization
  - Email listing
  - Pagination
  - Query filtering
  - Email fetching
  - Rate limiting

### Day 2 Tests (Database & Batch Processing)

**Unit Tests:**
- ✅ Email Sync Service (`test_email_sync_service.py`)
  - Service initialization
  - Duplicate detection
  - Email storage
  - Attachment storage
  - Thread management
  - Batch processing

- ✅ Data Validator (`test_data_validator.py`)
  - Email validation
  - Required field checks
  - Email format validation
  - Date validation
  - Data cleaning
  - Auto-fix functionality

**Database Tests:**
- ✅ Models (`test_models.py`)
  - Email CRUD operations
  - Attachment CRUD operations
  - Thread CRUD operations
  - Unique constraints
  - Relationships (Email-Attachment, Email-Thread)
  - Cascade deletes

**Integration Tests:**
- ✅ Full Pipeline (`test_gmail_parser_db_integration.py`)
  - Gmail API → Parser → Database
  - Attachment handling
  - Batch processing
  - Thread creation

## Test Fixtures

All fixtures are defined in `conftest.py`:

- `test_db_session`: Fresh database session for each test
- `sample_email_data`: Sample email data dict
- `sample_parsed_email`: Sample parsed email dict
- `sample_gmail_message`: Sample Gmail API message
- `sample_attachment_data`: Sample attachment data
- `mock_gmail_service`: Mock Gmail service
- `temp_token_file`: Temporary OAuth token file

## Test Markers

Tests are marked with pytest markers:

- `@pytest.mark.unit`: Unit tests
- `@pytest.mark.integration`: Integration tests
- `@pytest.mark.database`: Database tests
- `@pytest.mark.slow`: Slow running tests
- `@pytest.mark.requires_api`: Tests requiring external API
- `@pytest.mark.requires_token`: Tests requiring OAuth token

## Coverage Targets

- **Overall**: >70%
- **Critical Modules**: >90%
- **New Code**: 100%

## Requirements

- pytest
- pytest-cov
- pytest-mock
- SQLAlchemy
- All project dependencies

## Notes

- Tests use a separate test database (`test_mailu.db`)
- Each test gets a fresh database session
- External APIs are mocked where possible
- Integration tests may require valid OAuth token

## Running Tests in CI/CD

```bash
# Install dependencies
pip install -r requirements.txt
pip install pytest pytest-cov pytest-mock

# Run tests with coverage
pytest tests/ --cov=src --cov-report=xml --cov-report=term

# Check coverage threshold
pytest tests/ --cov=src --cov-fail-under=70
```
