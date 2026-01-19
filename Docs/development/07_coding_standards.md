# Coding Standards

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

MailU coding standards ensuring consistency, readability, and maintainability across the codebase.

## Python Style Guide

### PEP 8 Compliance

- **Line Length**: Maximum 100 characters (soft limit 88)
- **Indentation**: 4 spaces (no tabs)
- **Imports**: Grouped (stdlib, third-party, local)
- **Naming**: snake_case for functions/variables, PascalCase for classes

### Code Formatting

```bash
# Use ruff for formatting
ruff format src/

# Use ruff for linting
ruff check src/

# Use black (alternative)
black src/ --line-length 100
```

### Type Hints

```python
# Always use type hints
def process_email(email: Email, category: str) -> Dict[str, Any]:
    """Process email and return result"""
    pass

# Use Optional for nullable types
from typing import Optional

def get_email(email_id: str) -> Optional[Email]:
    """Get email by ID"""
    pass
```

### Docstrings

```python
# Google-style docstrings
def classify_email(email: Email) -> Tuple[str, float]:
    """Classify email into category.
    
    Args:
        email: Email object to classify
        
    Returns:
        Tuple of (category, confidence_score)
        
    Raises:
        ValueError: If email is invalid
    """
    pass
```

## File Structure

### Module Organization

```
src/
  auth/
    __init__.py
    gmail_oauth.py
  services/
    __init__.py
    gmail_service.py
  models/
    __init__.py
    email_models.py
```

### Import Organization

```python
# Standard library
import os
from typing import Dict, List, Optional

# Third-party
from fastapi import FastAPI
from sqlalchemy import Session

# Local
from src.models.email_models import Email
from src.services.gmail_service import GmailService
```

## Naming Conventions

### Files
- `snake_case.py` for modules
- `PascalCase.py` for classes (if single class file)

### Functions
- `snake_case()` for functions
- `_private_function()` for private functions

### Classes
- `PascalCase` for class names
- `_PrivateClass` for private classes

### Constants
- `UPPER_SNAKE_CASE` for constants

### Variables
- `snake_case` for variables
- `_private_var` for private variables

## Code Quality

### Complexity

- **Functions**: Maximum 50 lines
- **Classes**: Maximum 500 lines
- **Cyclomatic Complexity**: Maximum 10

### Best Practices

```python
# Good: Clear, readable
def get_user_emails(user_id: int) -> List[Email]:
    """Get all emails for user"""
    return session.query(Email).filter(Email.user_id == user_id).all()

# Bad: Unclear, complex
def gue(uid):
    return [e for e in emails if e.uid == uid]
```

### Error Handling

```python
# Always handle errors
try:
    result = risky_operation()
except SpecificError as e:
    logger.error(f"Operation failed: {e}")
    raise
except Exception as e:
    logger.exception("Unexpected error")
    raise
```

### Logging

```python
import logging

logger = logging.getLogger(__name__)

logger.debug("Detailed information")
logger.info("General information")
logger.warning("Warning message")
logger.error("Error message")
logger.critical("Critical error")
```

## Testing Standards

### Test Structure

```python
# tests/test_module.py
import pytest
from src.module import Module

class TestModule:
    def test_basic_functionality(self):
        """Test basic functionality"""
        pass
    
    def test_edge_case(self):
        """Test edge case"""
        pass
    
    def test_error_handling(self):
        """Test error handling"""
        pass
```

### Test Coverage

- **Minimum**: 80% coverage
- **Critical Paths**: 100% coverage
- **New Code**: 100% coverage

## Documentation Standards

### Inline Comments

```python
# Explain WHY, not WHAT
# Bad: x = x + 1  # Increment x
# Good: x = x + 1  # Account for zero-based indexing
```

### README Updates

- Update README when adding features
- Include usage examples
- Document configuration changes

## Security Standards

### Input Validation

```python
from pydantic import BaseModel, validator

class EmailRequest(BaseModel):
    email_id: str
    
    @validator('email_id')
    def validate_email_id(cls, v):
        if not v or len(v) < 1:
            raise ValueError('email_id required')
        return v
```

### Secret Management

```python
# Good: Use environment variables
api_key = os.getenv("API_KEY")

# Bad: Hardcode secrets
api_key = "sk-1234567890"
```

## Performance Standards

### Database Queries

```python
# Good: Efficient query
emails = session.query(Email).filter(Email.category == category).all()

# Bad: Load all then filter
all_emails = session.query(Email).all()
emails = [e for e in all_emails if e.category == category]
```

### Caching

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def expensive_operation(param: str) -> str:
    """Cached expensive operation"""
    pass
```

## Code Review Checklist

- [ ] Follows PEP 8
- [ ] Type hints present
- [ ] Docstrings present
- [ ] Tests written
- [ ] Error handling present
- [ ] Logging added
- [ ] No hardcoded secrets
- [ ] Performance considered
- [ ] Documentation updated

---

**Next**: [Testing Strategy](./08_testing_strategy.md)
