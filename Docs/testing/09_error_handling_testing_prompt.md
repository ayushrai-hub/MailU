# Error Handling Testing Implementation Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions

**Role**: You are a Senior Error Handling Test Engineer specializing in error scenario testing, exception handling verification, error recovery testing, and robustness validation.

**System Context**: You are implementing error handling tests for MailU to verify the system handles errors gracefully, recovers properly, and provides meaningful error messages.

**Execution Mode**: Follow this prompt systematically. Create tests that brutally test error scenarios, verify error handling, test recovery, and ensure system robustness.

**Quality Standard**: Production-ready error handling tests that verify graceful error handling, proper error messages, recovery mechanisms, and system stability.

---

## Error Handling Test Requirements

### Core Principles

1. **Graceful Degradation**: System handles errors without crashing
2. **Error Messages**: Clear, actionable error messages
3. **Error Recovery**: System recovers from errors
4. **Error Logging**: Errors logged appropriately
5. **User Experience**: Errors don't break user experience

### Test Structure

```python
"""
Error Handling Test: [Error Scenario]

Tests: [What error is tested]
Error Type: [Error category]
Expected: [How error is handled]
Recovery: [Recovery mechanism]
"""

import pytest
from src.module import Module

class TestErrorHandling:
    """Error handling tests"""
    
    def test_invalid_input_error(self):
        """
        Test: Invalid input error handling
        Error Type: ValueError
        Expected: Raises ValueError with clear message
        Recovery: User can correct input
        """
        # Arrange
        invalid_input = None
        
        # Act & Assert
        with pytest.raises(ValueError) as exc_info:
            module.process(invalid_input)
        
        assert "clear error message" in str(exc_info.value)
        assert exc_info.value is not None
```

---

## Error Scenarios to Test

### 1. Input Validation Errors

**Test Requirements**:
- [ ] Invalid data types
- [ ] Missing required fields
- [ ] Invalid formats
- [ ] Out of range values
- [ ] Null/None values

**Error Types**:
- [ ] ValueError
- [ ] TypeError
- [ ] ValidationError

**Test File**: `tests/error_handling/test_input_validation_errors.py`

### 2. Network Errors

**Test Requirements**:
- [ ] Connection timeouts
- [ ] Connection refused
- [ ] DNS failures
- [ ] SSL errors
- [ ] Rate limit exceeded

**Error Types**:
- [ ] TimeoutError
- [ ] ConnectionError
- [ ] HTTPError

**Test File**: `tests/error_handling/test_network_errors.py`

### 3. Database Errors

**Test Requirements**:
- [ ] Connection failures
- [ ] Query timeouts
- [ ] Constraint violations
- [ ] Transaction failures
- [ ] Deadlocks

**Error Types**:
- [ ] DatabaseError
- [ ] IntegrityError
- [ ] OperationalError

**Test File**: `tests/error_handling/test_database_errors.py`

### 4. API Errors

**Test Requirements**:
- [ ] Gmail API errors (400, 401, 403, 429, 500)
- [ ] Invalid responses
- [ ] Rate limiting
- [ ] Quota exceeded

**Error Types**:
- [ ] HTTPError
- [ ] APIError
- [ ] RateLimitError

**Test File**: `tests/error_handling/test_api_errors.py`

### 5. File System Errors

**Test Requirements**:
- [ ] File not found
- [ ] Permission denied
- [ ] Disk full
- [ ] Corrupted files

**Error Types**:
- [ ] FileNotFoundError
- [ ] PermissionError
- [ ] IOError

**Test File**: `tests/error_handling/test_filesystem_errors.py`

### 6. LLM/AI Service Errors

**Test Requirements**:
- [ ] Service unavailable
- [ ] Timeout errors
- [ ] Invalid responses
- [ ] Model loading failures

**Error Types**:
- [ ] ServiceUnavailableError
- [ ] TimeoutError
- [ ] ModelError

**Test File**: `tests/error_handling/test_llm_errors.py`

### 7. Memory Errors

**Test Requirements**:
- [ ] Out of memory
- [ ] Memory leaks
- [ ] Large data handling

**Error Types**:
- [ ] MemoryError
- [ ] ResourceWarning

**Test File**: `tests/error_handling/test_memory_errors.py`

---

## Error Handling Test Standards

### Error Message Testing

```python
def test_error_message_quality():
    """Test error messages are clear and actionable"""
    try:
        operation.process(invalid_input)
    except ValueError as e:
        error_message = str(e)
        
        # Error message should be clear
        assert len(error_message) > 0
        assert "clear description" in error_message.lower()
        
        # Error message should be actionable
        assert "suggestion" in error_message.lower() or "expected" in error_message.lower()
        
        # Error message should not expose internals
        assert "internal" not in error_message.lower()
        assert "traceback" not in error_message.lower()
```

### Error Recovery Testing

```python
def test_error_recovery():
    """Test system recovers from errors"""
    # First operation fails
    with patch('src.service.operation') as mock:
        mock.side_effect = [Exception("Error"), None]
        
        # System should recover and continue
        results = batch_processor.process_batch([item1, item2])
        
        assert len(results['success']) == 1
        assert len(results['failed']) == 1
        assert 'error' in results['failed'][0]
```

### Error Logging Testing

```python
def test_error_logging():
    """Test errors are logged appropriately"""
    import logging
    from io import StringIO
    
    log_capture = StringIO()
    handler = logging.StreamHandler(log_capture)
    logger = logging.getLogger('src.module')
    logger.addHandler(handler)
    
    # Trigger error
    try:
        operation.process(invalid_input)
    except Exception:
        pass
    
    # Verify error logged
    log_output = log_capture.getvalue()
    assert "ERROR" in log_output
    assert "error description" in log_output.lower()
    # Verify no sensitive data in logs
    assert "password" not in log_output.lower()
    assert "token" not in log_output.lower()
```

---

## Verification Checklist

- [ ] All error scenarios tested
- [ ] Error messages clear and actionable
- [ ] Error recovery works
- [ ] Errors logged appropriately
- [ ] No sensitive data in errors
- [ ] User experience maintained

---

## Success Criteria

✅ **Error Handling Tests Complete When**:
- [ ] All error scenarios tested
- [ ] Error messages quality verified
- [ ] Recovery mechanisms work
- [ ] System remains stable
- [ ] User experience maintained

---

**Next**: [End-to-End Testing Prompt](./10_e2e_testing_prompt.md)
