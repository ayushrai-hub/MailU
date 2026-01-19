# Fix Plan - MailU Codebase Audit Issues

This document provides a day-by-day schedule for fixing all identified issues in priority order.

## Overview

- **Total Issues**: 38
- **Critical Issues**: 3 (Must fix before production)
- **High Priority Issues**: 8 (Fix this week)
- **Medium Priority Issues**: 15 (Fix this month)
- **Low Priority Issues**: 12 (Fix as time permits)

**Estimated Total Fix Time**: 85-100 hours

## Day-by-Day Schedule

### Day 1: Critical Security Fixes (8 hours)

**Goal**: Fix all critical security and error handling issues

#### Morning (4 hours)
- [ ] **ISSUE #001**: Encrypt OAuth token (30 min)
  ```bash
  python -c "from src.auth.token_encryption import encrypt_token; import json; from pathlib import Path; token_path = Path('token.json'); token_json = token_path.read_text() if token_path.exists() else None; encrypt_token(token_json, 'token.json') if token_json else None"
  ```
  - Test: Verify `token.json.enc` exists and `token.json` removed
  - Test: Verify authentication still works with encrypted token

- [ ] **ISSUE #004**: Add file permissions check (30 min)
  - Add `ensure_secure_permissions()` function to `token_encryption.py`
  - Call after token encryption/saving
  - Test: Verify token files have 600 permissions

- [ ] **ISSUE #002**: Fix bare except statements (2 hours)
  - Fix `src/parsers/email_parser.py` (lines 33, 157)
  - Fix `src/services/email_sync_service.py` (line 59)
  - Replace with specific exceptions
  - Add proper error logging
  - Test: Run affected functions with error conditions

- [ ] **ISSUE #010**: Add input sanitization (1 hour)
  - Create `sanitize_query()` function
  - Apply to RAG service and search service
  - Add suspicious pattern detection
  - Test: Try injection attempts

#### Afternoon (4 hours)
- [ ] **ISSUE #003**: Replace print statements with logging (3 hours)
  - Replace in `src/models/email_models.py` (lines 311, 344)
  - Replace in `src/db/migrations/create_tables.py` (lines 43-106)
  - Replace in `src/services/gmail_service.py` (lines 256, 263, 276, 278)
  - Keep print statements in test scripts (acceptable)
  - Test: Verify logs appear in log files

- [ ] **ISSUE #009**: Standardize logging configuration (1 hour)
  - Review and update `src/utils/logging_config.py`
  - Ensure all modules use consistent logging
  - Add log rotation configuration
  - Test: Verify logs work across all modules

**End of Day 1**: Critical issues fixed. System is significantly more secure and maintainable.

---

### Day 2: High Priority Functionality Fixes (8 hours)

**Goal**: Fix high-priority functionality and security issues

#### Morning (4 hours)
- [ ] **ISSUE #005**: Fix rate limiting placement (30 min)
  - Move rate limiting BEFORE API calls in `gmail_service.py`
  - Update all API call methods
  - Test: Verify rate limiting prevents quota issues

- [ ] **ISSUE #007**: Add input validation (3 hours)
  - Add validation to `gmail_service.py` (message_id, format)
  - Add validation to `email_sync_service.py` (date strings)
  - Add validation to `email_parser.py` (email data)
  - Use Pydantic models where appropriate
  - Test: Try invalid inputs, verify error handling

- [ ] **ISSUE #006**: Improve error context (30 min)
  - Add function names, parameters to error messages
  - Use `exc_info=True` for full tracebacks
  - Add structured logging with context
  - Test: Trigger errors, verify detailed logs

#### Afternoon (4 hours)
- [ ] **ISSUE #008**: Enable foreign key constraints (1 hour)
  - Update `get_engine()` in `database.py`
  - Enable SQLite foreign keys via PRAGMA
  - Test: Verify foreign key constraints enforced

- [ ] **ISSUE #011**: Implement caching layer (3 hours)
  - Create cache utility or use existing `src/utils/cache.py`
  - Add caching to frequently called functions:
    - Category counts
    - Email statistics
    - Search results (short-term)
  - Implement TTL for cache entries
  - Test: Verify cache improves performance

**End of Day 2**: High-priority functionality issues addressed. System is more robust and performant.

---

### Day 3: Medium Priority Improvements (8 hours)

**Goal**: Address medium-priority issues for production readiness

#### Morning (4 hours)
- [ ] **ISSUE #015**: Improve rate limiting with exponential backoff (2 hours)
  - Update `_api_call_with_retry()` in `gmail_service.py`
  - Implement exponential backoff for rate limit errors
  - Add jitter to prevent thundering herd
  - Test: Simulate rate limit errors

- [ ] **ISSUE #017**: Add Ollama fallback (2 hours)
  - Detect Ollama unavailability
  - Implement graceful degradation (return simple responses)
  - Add health check for Ollama
  - Test: Stop Ollama, verify graceful handling

#### Afternoon (4 hours)
- [ ] **ISSUE #020**: Add API rate limiting (2 hours)
  - Install and configure `slowapi` for FastAPI
  - Add rate limits to FastAPI endpoints
  - Configure limits per endpoint type
  - Test: Verify rate limiting works

- [ ] **ISSUE #022**: Add health check endpoint (1 hour)
  - Create `/health` endpoint in FastAPI
  - Check database connectivity
  - Check Ollama availability
  - Check ChromaDB availability
  - Test: Verify health check returns correct status

- [ ] **ISSUE #021**: Create Docker configuration (1 hour)
  - Create `Dockerfile`
  - Create `docker-compose.yml`
  - Add `.dockerignore`
  - Test: Build and run Docker container

**End of Day 3**: Deployment readiness significantly improved. System can be containerized and monitored.

---

### Days 4-5: Testing and Validation (16 hours)

**Goal**: Comprehensive testing of all fixes

#### Day 4 (8 hours)
- [ ] **Run all existing tests** (2 hours)
  ```bash
  pytest tests/ -v --cov=src --cov-report=html
  ```
  - Fix any tests broken by changes
  - Verify test coverage maintained/improved

- [ ] **Add edge case tests** (3 hours)
  - Empty database scenarios
  - Malformed email handling
  - Large email handling (>1MB)
  - Concurrent access scenarios
  - Rate limit scenarios

- [ ] **Security testing** (2 hours)
  - Test token encryption/decryption
  - Test input sanitization
  - Test file permissions
  - Test SQL injection prevention
  - Test rate limiting

- [ ] **Performance testing** (1 hour)
  - Test with 1000+ emails
  - Verify caching improves performance
  - Check memory usage
  - Verify no memory leaks

#### Day 5 (8 hours)
- [ ] **Integration testing** (4 hours)
  - End-to-end email sync flow
  - RAG query flow
  - Search flow
  - Report generation flow
  - UI workflow

- [ ] **Documentation updates** (2 hours)
  - Update README with fixes
  - Document new features (caching, rate limiting)
  - Update setup instructions
  - Add troubleshooting section

- [ ] **Final validation** (2 hours)
  - Run full audit checks again
  - Verify all critical/high issues fixed
  - Create validation report
  - Performance benchmarks

**End of Days 4-5**: System fully tested and validated. Ready for production deployment.

---

### Week 2: Medium Priority Issues (40 hours)

**Goal**: Address remaining medium-priority issues

#### Day 6-7: Code Quality (16 hours)
- [ ] **ISSUE #012**: Add missing type hints (4 hours)
- [ ] **ISSUE #013**: Add missing docstrings (4 hours)
- [ ] **ISSUE #014**: Improve exception handling (4 hours)
- [ ] **ISSUE #023**: Refactor long functions (4 hours)

#### Day 8-9: Performance & Features (16 hours)
- [ ] **ISSUE #016**: Optimize database connection pooling (2 hours)
- [ ] **ISSUE #018**: Add edge case test coverage (4 hours)
- [ ] **ISSUE #019**: Optimize large email handling (4 hours)
- [ ] **ISSUE #024**: Complete API documentation (4 hours)
- [ ] **ISSUE #025**: Add error boundary to Streamlit (2 hours)

#### Day 10: Final Improvements (8 hours)
- [ ] **ISSUE #026**: Implement lazy loading for email lists (4 hours)
- [ ] **Remaining medium priority issues** (4 hours)

---

### Week 3: Low Priority Issues (12 hours)

**Goal**: Polish and minor improvements

- [ ] Code style consistency
- [ ] Remove unused imports
- [ ] Add missing comments
- [ ] Documentation formatting
- [ ] UI/UX minor improvements
- [ ] Test organization
- [ ] Configuration cleanup

---

## Fix Validation Checklist

After each fix, verify:

- [ ] Code changes committed to git
- [ ] Tests pass (`pytest tests/`)
- [ ] Linting passes (`flake8 src/`)
- [ ] Type checking passes (`mypy src/`)
- [ ] Manual testing completed
- [ ] Documentation updated
- [ ] No new issues introduced

## Testing After Each Day

```bash
# Run full test suite
pytest tests/ -v --cov=src

# Run linting
flake8 src/ --max-line-length=120

# Run type checking
mypy src/ --ignore-missing-imports

# Run security check
bandit -r src/ -ll

# Check for remaining issues
grep -rn "except:" src/ --include="*.py" | grep -v "except [A-Z]"
grep -rn "print(" src/ --include="*.py" | grep -v "tests/" | grep -v "__main__"
```

## Deployment Checklist

Before production deployment:

- [ ] All critical issues fixed
- [ ] All high-priority issues fixed
- [ ] Tests passing with >90% coverage
- [ ] Security audit passed
- [ ] Performance benchmarks met
- [ ] Documentation complete
- [ ] Docker configuration working
- [ ] Health checks functional
- [ ] Monitoring setup complete
- [ ] Backup strategy in place

## Estimated Timeline

- **Week 1**: Critical and high-priority fixes (Days 1-5)
- **Week 2**: Medium-priority fixes (Days 6-10)
- **Week 3**: Low-priority fixes and polish

**Total Time**: ~100 hours (2.5 weeks full-time, 5 weeks part-time)

## Risk Mitigation

- **Test frequently**: Run tests after each fix
- **Commit often**: Small, focused commits
- **Document changes**: Update docs as you go
- **Review carefully**: Code review before merging
- **Backup data**: Backup database before major changes

## Success Criteria

✅ **All critical issues fixed**
✅ **All high-priority issues fixed**
✅ **Test coverage >90%**
✅ **No security vulnerabilities**
✅ **Performance targets met**
✅ **Documentation complete**
✅ **Production-ready**

---

**Next Steps**: Start with Day 1 tasks. Focus on critical security fixes first, then move to high-priority functionality fixes.
