# Testing Strategy

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

Comprehensive testing strategy ensuring code quality, reliability, and preventing regressions.

## Test Types

### Unit Tests
- **Scope**: Individual functions/classes
- **Location**: `tests/unit/`
- **Coverage**: 100% for new code
- **Run**: `pytest tests/unit/`

### Integration Tests
- **Scope**: Component interactions
- **Location**: `tests/integration/`
- **Coverage**: Critical paths
- **Run**: `pytest tests/integration/`

### End-to-End Tests
- **Scope**: Full workflows
- **Location**: `tests/e2e/`
- **Coverage**: User journeys
- **Run**: `pytest tests/e2e/`

## Testing Workflow

### Before Commit
```bash
# Run relevant tests
pytest tests/unit/test_module.py
pytest tests/integration/test_module_integration.py

# Check coverage
pytest --cov=src/module tests/
```

### Before Push
```bash
# Run all tests
pytest tests/

# Check overall coverage
pytest --cov=src --cov-report=html tests/
```

### Before Merge
```bash
# Full test suite
pytest tests/ -v

# Coverage report
pytest --cov=src --cov-report=term-missing tests/
```

## Test Requirements

### New Features
- [ ] Unit tests for all functions
- [ ] Integration tests for components
- [ ] E2E tests for user flows
- [ ] Edge case coverage
- [ ] Error handling tests

### Bug Fixes
- [ ] Test reproducing bug
- [ ] Test verifying fix
- [ ] Regression tests

## Test Quality

### Test Structure
```python
def test_feature_should_do_something():
    """Test description"""
    # Arrange
    setup_data = create_test_data()
    
    # Act
    result = feature_under_test(setup_data)
    
    # Assert
    assert result == expected_result
```

### Test Coverage Goals
- **Overall**: >80%
- **Critical Modules**: >90%
- **New Code**: 100%

---

**Next**: [Deployment Strategy](./10_deployment_strategy.md)
