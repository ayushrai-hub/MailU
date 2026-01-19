# MailU Testing Suite - Implementation Prompts

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

This directory contains comprehensive testing implementation prompts for building a production-ready, brutal, and thorough testing suite for MailU. Each prompt uses meta prompting, role-based prompting, system prompting, and security-focused prompting strategies.

## Testing Prompts

### Core Testing
1. **[Unit Testing Prompt](./01_unit_testing_prompt.md)** - Individual function/class testing
2. **[Integration Testing Prompt](./02_integration_testing_prompt.md)** - Component interaction testing
3. **[Database Testing Prompt](./03_database_testing_prompt.md)** - Database operations testing
4. **[API Testing Prompt](./04_api_testing_prompt.md)** - FastAPI endpoint testing

### Specialized Testing
5. **[Authentication Testing Prompt](./05_authentication_testing_prompt.md)** - OAuth and security testing
6. **[Frontend Testing Prompt](./06_frontend_testing_prompt.md)** - Streamlit UI testing
7. **[Security Testing Prompt](./07_security_testing_prompt.md)** - Vulnerability and attack testing
8. **[Performance Testing Prompt](./08_performance_testing_prompt.md)** - Performance and load testing
9. **[Error Handling Testing Prompt](./09_error_handling_testing_prompt.md)** - Error scenario testing
10. **[End-to-End Testing Prompt](./10_e2e_testing_prompt.md)** - Complete workflow testing

### Implementation
11. **[Testing Implementation Guide](./11_testing_implementation_guide.md)** - Step-by-step implementation guide
12. **[Testing Strategy](./08_testing_strategy.md)** - Overall testing strategy

## Quick Start

1. **Read**: [Testing Implementation Guide](./11_testing_implementation_guide.md)
2. **Start**: [Unit Testing Prompt](./01_unit_testing_prompt.md)
3. **Follow**: Each prompt systematically
4. **Verify**: Coverage and quality targets met

## Testing Standards

### Coverage Targets
- **Overall**: >80%
- **Critical Modules**: >90%
- **New Code**: 100%

### Quality Standards
- ✅ Brutal testing of all edge cases
- ✅ No hardcoded test data
- ✅ Real functionality testing
- ✅ DRY principles followed
- ✅ Industry standard patterns
- ✅ Self-documenting tests
- ✅ Fast execution (<10 min full suite)

### Test Requirements
- ✅ Document what is tested
- ✅ Document against what requirements
- ✅ Test error handling
- ✅ Test edge cases
- ✅ Test performance
- ✅ Test security
- ✅ Follow coding standards

## Test Organization

```
tests/
├── unit/              # Unit tests
├── integration/       # Integration tests
├── database/         # Database tests
├── api/              # API tests
├── auth/             # Authentication tests
├── frontend/         # Frontend tests
├── security/         # Security tests
├── performance/      # Performance tests
├── error_handling/   # Error handling tests
├── e2e/              # End-to-end tests
├── fixtures/         # Test fixtures
├── utils/            # Test utilities
└── helpers/          # Test helpers
```

## Implementation Workflow

1. **Read Prompt**: Understand requirements
2. **Create Structure**: Set up test files
3. **Implement Tests**: Follow prompt guidelines
4. **Run Tests**: Verify they pass
5. **Check Coverage**: Ensure targets met
6. **Review Quality**: Ensure standards met
7. **Move to Next**: Continue with next prompt

## Success Criteria

✅ **Testing Suite Complete When**:
- [ ] All prompts implemented
- [ ] >80% code coverage
- [ ] All tests passing
- [ ] Performance targets met
- [ ] Security verified
- [ ] Error handling tested
- [ ] E2E workflows tested

---

**Start Implementation**: [Testing Implementation Guide](./11_testing_implementation_guide.md)
