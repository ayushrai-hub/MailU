# Testing Implementation Guide

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

This guide provides step-by-step instructions for implementing the complete testing suite for MailU using all the testing prompts.

## Implementation Order

### Phase 1: Foundation (Days 1-2)
1. **Unit Tests** - Start with core modules
   - Email Parser
   - Database Models
   - Authentication

### Phase 2: Integration (Days 3-4)
2. **Integration Tests** - Test component interactions
   - Gmail → Parser → Database
   - Database → Classification
   - Database → Embeddings → ChromaDB

### Phase 3: System (Days 5-6)
3. **Database Tests** - Complete database testing
4. **API Tests** - All API endpoints
5. **Authentication Tests** - Security and OAuth

### Phase 4: Frontend & Security (Days 7-8)
6. **Frontend Tests** - Streamlit UI
7. **Security Tests** - Vulnerability testing

### Phase 5: Performance & E2E (Days 9-10)
8. **Performance Tests** - Benchmarks and load
9. **Error Handling Tests** - All error scenarios
10. **E2E Tests** - Complete workflows

## Quick Start

### 1. Setup Test Environment

```bash
# Install test dependencies
pip install pytest pytest-cov pytest-mock pytest-asyncio
pip install httpx  # For API testing
pip install streamlit-testing  # For Streamlit testing

# Create test structure
mkdir -p tests/{unit,integration,database,api,auth,frontend,security,performance,error_handling,e2e}
mkdir -p tests/{fixtures,utils,helpers}
```

### 2. Create Test Configuration

```python
# pytest.ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = 
    -v
    --cov=src
    --cov-report=html
    --cov-report=term-missing
    --strict-markers
markers =
    unit: Unit tests
    integration: Integration tests
    slow: Slow running tests
```

### 3. Implement Tests Systematically

Follow each prompt file in order:
1. Read the prompt completely
2. Understand requirements
3. Create test file structure
4. Implement tests following standards
5. Run tests and verify
6. Achieve coverage targets

## Test Execution

### Run All Tests
```bash
pytest tests/ -v
```

### Run by Category
```bash
# Unit tests
pytest tests/unit/ -v -m unit

# Integration tests
pytest tests/integration/ -v -m integration

# All except slow
pytest tests/ -v -m "not slow"
```

### Coverage Reports
```bash
# Terminal report
pytest --cov=src --cov-report=term-missing

# HTML report
pytest --cov=src --cov-report=html
open htmlcov/index.html
```

## Success Metrics

- **Coverage**: >80% overall, >90% critical modules
- **Test Count**: 500+ tests
- **Execution Time**: <10 minutes for full suite
- **All Tests Passing**: 100% pass rate

---

**Complete Testing Suite Ready for Implementation!**
