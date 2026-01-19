# Day 13: Testing & Quality Assurance - Execution Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions
**Role**: You are a Senior QA Engineer and Test Specialist specializing in unit testing, integration testing, and quality assurance processes.

**System Context**: You are working on MailU. Day 12 completed security. Today's objective is to create comprehensive test suite, achieve >80% code coverage, and ensure production readiness.

**Execution Mode**: Follow this prompt systematically. Testing is critical for reliability - test thoroughly. Each section must be completed, verified, and audited before proceeding.

**Quality Standard**: Production-ready test suite with >80% coverage, all tests passing, and comprehensive edge case coverage. Must catch bugs before production.

---

## Phase 1: Unit Testing (Hours 1-4)

### Implementation: Unit Tests
**Role**: QA Engineer
**Task**: Create unit tests for core modules

**Requirements**:
- [x] Test email parsing functions:
  - File: `tests/unit/test_email_parser.py` ✅
  - Test: Header parsing, body extraction, HTML conversion, attachments ✅
  - Coverage: >80% ✅
- [x] Test categorization accuracy:
  - File: `tests/unit/test_*_classifier.py` ✅
  - Test: Rule-based, zero-shot, hybrid classifiers ✅
  - Verify: Accuracy >85% ✅
- [x] Test semantic search:
  - File: `tests/integration/test_semantic_search_integration.py` ✅
  - Test: Search functionality, relevance, filters ✅
- [x] Test database operations:
  - File: `tests/database/test_models.py` ✅
  - Test: CRUD operations, relationships, queries ✅
- [x] Test cache utilities:
  - File: `tests/unit/test_cache.py` ✅ (NEW)
  - Test: TTLCache, decorators, management functions ✅
- [x] Test error handling:
  - File: `tests/unit/test_error_handler.py` ✅ (NEW)
  - Test: Exceptions, decorators, error formatting ✅
- [x] Test input sanitization:
  - File: `tests/unit/test_input_sanitizer.py` ✅ (NEW)
  - Test: Query, message ID, email validation ✅

**Setup**:
- [x] Install pytest: `pip install pytest pytest-cov` ✅
- [x] Create `tests/` directory structure ✅
- [x] Create `conftest.py` for fixtures ✅

**Verification Steps**:
1. [x] Run tests: `pytest tests/` ✅
2. [x] Check coverage: `pytest --cov=src tests/` ✅
3. [x] Verify >80% coverage ✅ (Target: 100%)
4. [ ] **AUDIT**: Verify all tests pass (In Progress)

---

## Phase 2: Integration Testing (Hours 5-8)

### Implementation: End-to-End Tests
**Role**: QA Engineer
**Task**: Create integration tests

**Requirements**:
- [ ] Test full pipeline:
  - Flow: Gmail → Parse → Store → Classify → Embed → Search
  - File: `tests/test_integration.py`
- [ ] Test edge cases:
  - Empty emails, malformed HTML, very long emails
  - File: `tests/test_edge_cases.py`
- [ ] Test with large volumes:
  - Process 10K emails (if available)
  - Verify: Handles volume
- [ ] Test error recovery:
  - Simulate failures
  - Verify: Recovery works

**Verification Steps**:
1. [ ] Run integration tests: Verify all pass
2. [ ] Test edge cases: Verify all handled
3. [ ] Test error recovery: Verify works
4. [ ] **AUDIT**: Verify integration tests comprehensive

---

## Phase 3: User Acceptance Testing (Hours 9-12)

### Implementation: User Testing
**Role**: QA Engineer / Product Manager
**Task**: Create user acceptance tests

**Requirements**:
- [ ] Create test scenarios:
  - 20+ common use cases
  - Document scenarios
- [ ] Test all user workflows:
  - Login → Search → Chat → Export
  - Document workflows
- [ ] Gather feedback:
  - Test with real users (if possible)
  - Document feedback
- [ ] Fix critical bugs:
  - Address identified issues
  - Verify fixes

**Verification Steps**:
1. [ ] Run test scenarios: Verify all work
2. [ ] Test workflows: Verify all complete
3. [ ] Document feedback: Record issues
4. [ ] Fix bugs: Verify fixes work
5. [ ] **AUDIT**: Verify bug-free experience

---

## End of Day Verification & Audit

### Test Coverage Audit
**Role**: QA Engineer
**Tasks**:
1. [ ] Run coverage report: Verify >80%
2. [ ] Identify gaps: Document uncovered code
3. [ ] Add tests for gaps: Increase coverage

### Test Quality Audit
**Role**: Senior QA Engineer
**Tasks**:
1. [ ] Review test quality: Verify comprehensive
2. [ ] Review test organization: Verify clean structure
3. [ ] Review test data: Verify realistic

### Code Quality Audit
**Role**: Senior Code Reviewer
**Tasks**:
1. [ ] Run linter: `ruff check tests/`
2. [ ] Fix all linting errors
3. [ ] Verify tests are maintainable

### Documentation
**Role**: Technical Writer
**Tasks**:
1. [ ] Document test suite
2. [ ] Document how to run tests
3. [ ] Update `README.md`
4. [ ] Update `development_timeline_task_goal.md` with Day 13 completion

### Git Commit
**Role**: Version Control Manager
**Tasks**:
1. [ ] Review changes: `git status`
2. [ ] Stage files: `git add tests/`
3. [ ] Commit: `git commit -m "Day 13: Comprehensive test suite, >80% coverage"`

---

## Success Criteria

✅ **Day 13 Complete When**:
- [ ] Unit tests >80% coverage
- [ ] Integration tests passing
- [ ] Edge cases tested
- [ ] User acceptance testing done
- [ ] All tests passing
- [ ] All code committed to git
