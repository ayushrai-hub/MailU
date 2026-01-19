# Prompt Execution Guide - How to Run MailU Development Prompts

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

This guide provides step-by-step instructions for executing the 17 day-specific prompts in the MailU Prompt Library. Follow this guide to systematically build MailU from Day 1 to Day 17.

---

## Quick Start

### Prerequisites

Before starting, ensure you have:
- ✅ Python 3.10+ installed
- ✅ Git repository initialized
- ✅ Virtual environment created (`venv/`)
- ✅ Dependencies installed (`pip install -r requirements.txt`)
- ✅ Google Cloud Project set up (for Gmail API)
- ✅ OAuth credentials downloaded (`client_secret_*.json`)

### First Time Setup

```bash
# 1. Navigate to project root
cd /Users/ayushrai/MailU

# 2. Activate virtual environment
source venv/bin/activate  # Mac/Linux
# OR
venv\Scripts\activate     # Windows

# 3. Verify setup
python --version  # Should be 3.10+
which python     # Should show venv path

# 4. Install dependencies
pip install -r requirements.txt
```

---

## Daily Execution Workflow

### Step 1: Start of Day Preparation (5 minutes)

1. **Open the Day's Prompt File**
   ```bash
   # Example for Day 1
   open Docs/Prompt_library/Week1_Infrastructure/Day01_Gmail_API_Initial_Extraction.md
   # OR use your preferred editor
   code Docs/Prompt_library/Week1_Infrastructure/Day01_Gmail_API_Initial_Extraction.md
   ```

2. **Read Meta Instructions Section**
   - Understand your role for the day
   - Review system context
   - Note execution mode
   - Check quality standards

3. **Review Success Criteria**
   - Scroll to bottom of prompt
   - Understand what "complete" means for this day
   - Note integration points with previous days

4. **Check Dependencies**
   - Verify previous day's work is complete
   - Ensure required files/modules exist
   - Check for any blockers

### Step 2: Execute Prompt Phases (8-10 hours)

#### Phase-by-Phase Execution

For each phase in the prompt:

1. **Read Phase Requirements**
   - Understand what needs to be built
   - Note file paths and class/method names
   - Review code examples if provided

2. **Implement the Code**
   - Create files as specified
   - Write code following requirements
   - Follow code style guidelines (PEP 8, type hints, docstrings)

3. **Complete Verification Steps**
   - Run all verification commands
   - Test functionality
   - Fix any issues found
   - **DO NOT SKIP VERIFICATION STEPS**

4. **Run Audit Checkpoints**
   - Complete audit tasks listed
   - Verify code quality
   - Check integration points

5. **Move to Next Phase**
   - Only proceed when current phase is complete and verified

#### Example: Day 1, Phase 1 Execution

```bash
# 1. Read Phase 1 requirements (OAuth Authentication)
# 2. Create the file
touch src/auth/gmail_oauth.py

# 3. Implement the code (follow prompt requirements)
# 4. Run verification
python -c "from src.auth.gmail_oauth import GmailOAuth; auth = GmailOAuth(); print('Success')"

# 5. Complete audit tasks
# 6. Move to Phase 2
```

### Step 3: End of Day Verification (30-60 minutes)

At the end of each day, complete ALL of these:

#### Code Quality Audit
```bash
# Run linter
ruff check src/  # or pylint, flake8

# Fix all errors
ruff check src/ --fix

# Run type checker (if configured)
mypy src/
```

#### Integration Testing
```bash
# Test the day's features
python scripts/test_new_modules.py  # or create day-specific test

# Verify end-to-end flow works
# Example for Day 1: Auth → Fetch → Parse
```

#### Documentation Update
```bash
# Update README if needed
# Update development_timeline_task_goal.md with completion status
# Add code comments where needed
```

#### Git Commit
```bash
# Review changes
git status

# Stage files
git add src/ scripts/ docs/

# Commit with descriptive message
git commit -m "Day X: [Brief description of what was completed]"

# Example:
git commit -m "Day 1: Gmail API integration, OAuth auth, email fetching and parsing"
```

### Step 4: Verify Success Criteria

Before marking the day complete, verify:

- [ ] All phases completed
- [ ] All verification steps passed
- [ ] All audit tasks completed
- [ ] Code quality checks pass
- [ ] Integration tests pass
- [ ] Documentation updated
- [ ] Git commit made
- [ ] Success criteria checklist met

---

## Detailed Execution Instructions

### Day 1: Gmail API & Initial Extraction

**Estimated Time**: 12 hours

**Execution Steps**:

1. **Phase 1: Environment & Authentication (Hours 1-6)**
   ```bash
   # Verify environment
   python --version
   which python
   pip list | grep google
   
   # Create OAuth module
   mkdir -p src/auth
   # Create src/auth/gmail_oauth.py (follow prompt)
   
   # Test authentication
   python scripts/test_oauth.py
   ```

2. **Phase 2: Email Fetching (Hours 7-10)**
   ```bash
   # Create Gmail service
   mkdir -p src/services
   # Create src/services/gmail_service.py (follow prompt)
   
   # Test fetching
   python -c "from src.services.gmail_service import GmailService; ..."
   ```

3. **Phase 3: Email Parsing (Hours 11-12)**
   ```bash
   # Create parser
   mkdir -p src/parsers
   # Create src/parsers/email_parser.py (follow prompt)
   
   # Test parsing
   python scripts/test_new_modules.py
   ```

**End of Day Checklist**:
- [ ] OAuth working (token.json exists)
- [ ] Can fetch email IDs
- [ ] Can parse email structure
- [ ] All code committed

### Day 2: Data Storage & Batch Processing

**Estimated Time**: 12 hours

**Execution Steps**:

1. **Phase 1: Database Setup (Hours 1-4)**
   ```bash
   # Create models
   mkdir -p src/models src/db/migrations
   # Create models (follow prompt)
   
   # Run migration
   python src/db/migrations/create_tables.py
   
   # Verify database
   sqlite3 mailu.db ".tables"
   ```

2. **Phase 2: Batch Processing (Hours 5-8)**
   ```bash
   # Create sync service
   # Create src/services/email_sync_service.py (follow prompt)
   
   # Test batch processing
   python -c "from src.services.email_sync_service import EmailSyncService; ..."
   ```

3. **Phase 3: Data Validation (Hours 9-12)**
   ```bash
   # Create validator
   mkdir -p src/utils
   # Create src/utils/data_validator.py (follow prompt)
   
   # Run validation
   python -c "from src.utils.data_validator import DataValidator; ..."
   ```

**End of Day Checklist**:
- [ ] Database schema created
- [ ] Batch processing working
- [ ] Data validation >99% success
- [ ] All code committed

### Day 3-17: Follow Same Pattern

For each subsequent day:
1. Open the day's prompt file
2. Follow phase-by-phase execution
3. Complete verification steps
4. Run end-of-day audit
5. Commit work

---

## Using Prompts with AI Assistants

### Recommended Approach

When using prompts with AI assistants (like Cursor, ChatGPT, Claude):

1. **Copy the Entire Prompt**
   - Copy the full day's prompt content
   - Include all sections (Meta, Phases, Verification, Audit)

2. **Provide Context**
   ```
   I'm working on Day X of MailU development. Here's the prompt:
   [Paste full prompt]
   
   Please help me execute this systematically, following all verification 
   steps and ensuring production-ready code.
   ```

3. **Work Phase by Phase**
   - Execute one phase at a time
   - Complete verification before moving on
   - Ask for help if stuck

4. **Request Verification**
   ```
   I've completed Phase 1. Please verify:
   1. Code quality
   2. Functionality
   3. Integration points
   ```

### AI Assistant Commands

Useful commands to use with AI:

```
# Start of day
"Help me execute Day X prompt. Start with Phase 1."

# During implementation
"Review my implementation of [feature] against the prompt requirements."

# Verification
"Run verification steps for Phase X and identify any issues."

# End of day
"Complete end-of-day audit for Day X and verify success criteria."
```

---

## Progress Tracking

### Daily Progress Log

Create a file: `Docs/PROGRESS_LOG.md`

```markdown
# MailU Development Progress Log

## Day 1: Gmail API & Initial Extraction
- [x] Phase 1: Environment & Authentication
- [x] Phase 2: Email Fetching
- [x] Phase 3: Email Parsing
- [x] End of Day Audit
- [x] Git Commit
- **Status**: ✅ Complete
- **Notes**: OAuth working, can fetch and parse emails

## Day 2: Data Storage & Batch Processing
- [ ] Phase 1: Database Setup
- [ ] Phase 2: Batch Processing
- [ ] Phase 3: Data Validation
- **Status**: 🔄 In Progress
```

### Update Development Timeline

After each day, update:
- `Docs/development_timeline_task_goal.md` - Mark tasks complete
- `Docs/PROGRESS_LOG.md` - Log daily progress

---

## Troubleshooting

### Common Issues

#### Issue: Verification Step Fails

**Solution**:
1. Read error message carefully
2. Check if previous steps completed correctly
3. Review integration points
4. Check dependencies
5. Ask for help if stuck

#### Issue: Behind Schedule

**Solution**:
1. Prioritize MVP features (Days 1-7)
2. Use Days 15-17 as catch-up
3. Defer nice-to-have features
4. Focus on core functionality first

#### Issue: Code Quality Fails

**Solution**:
```bash
# Run linter with auto-fix
ruff check src/ --fix

# Fix type errors
mypy src/ --show-error-codes

# Review and fix manually
```

#### Issue: Integration Test Fails

**Solution**:
1. Check if previous day's work is complete
2. Verify dependencies are installed
3. Check database/data files exist
4. Review error logs
5. Test components individually

### Getting Help

If stuck:
1. Review the prompt's troubleshooting section
2. Check `Docs/development_timeline_task_goal.md` for details
3. Review previous day's implementation
4. Check error messages and logs
5. Use AI assistant with specific error

---

## Best Practices

### Code Organization

- Follow the prompt's file structure exactly
- Use consistent naming conventions
- Keep functions under 50 lines
- One class per file (except small helpers)

### Testing

- Test after each phase
- Don't skip verification steps
- Write tests for critical functions
- Test edge cases

### Documentation

- Update docs as you code
- Add docstrings immediately
- Update README when adding features
- Document decisions and trade-offs

### Git Workflow

- Commit after each phase (not just end of day)
- Use descriptive commit messages
- Don't commit secrets (token.json, .env)
- Review changes before committing

### Quality Standards

- Always run linter before committing
- Fix all linting errors
- Add type hints
- Write docstrings
- Handle errors gracefully

---

## Time Management

### Daily Schedule Suggestion

- **Morning (4 hours)**: Phase 1 implementation
- **Afternoon (4 hours)**: Phase 2-3 implementation
- **Evening (2 hours)**: Verification and audit
- **End of Day (1 hour)**: Documentation and commit

### If Running Behind

- Focus on core features first
- Skip nice-to-have features
- Use buffer days (15-17) for catch-up
- Prioritize MVP completion

### If Running Ahead

- Add polish to existing features
- Implement stretch goals
- Improve documentation
- Add more tests

---

## Success Metrics

### Week 1 Completion (Days 1-7)

By end of Day 7, you should have:
- ✅ Gmail API integrated
- ✅ Database with 8K emails
- ✅ Categorization working
- ✅ Semantic search working
- ✅ RAG system operational
- ✅ Streamlit MVP interface

### Week 2 Completion (Days 8-14)

By end of Day 14, you should have:
- ✅ All advanced features
- ✅ Performance optimized
- ✅ Security hardened
- ✅ Tests passing
- ✅ Documentation complete
- ✅ Deployment ready

---

## Next Steps After Completion

Once all 17 days are complete:

1. **Final Testing**
   - Run full test suite
   - Test with real data
   - Performance testing
   - Security audit

2. **Deployment**
   - Follow Day 14 deployment instructions
   - Test in production environment
   - Monitor for issues

3. **Maintenance**
   - Set up monitoring
   - Plan for updates
   - Document maintenance procedures

---

## Quick Reference

### Daily Checklist

- [ ] Read day's prompt completely
- [ ] Complete Phase 1 + verification
- [ ] Complete Phase 2 + verification
- [ ] Complete Phase 3 + verification
- [ ] Run code quality audit
- [ ] Run integration tests
- [ ] Update documentation
- [ ] Git commit
- [ ] Verify success criteria
- [ ] Review next day's prompt

### Common Commands

```bash
# Activate venv
source venv/bin/activate

# Run linter
ruff check src/

# Run tests
pytest tests/

# Check git status
git status

# Commit changes
git add .
git commit -m "Day X: Description"

# Run specific day's test
python scripts/test_dayX.py
```

---

## Support & Resources

- **Main Timeline**: `Docs/development_timeline_task_goal.md`
- **Development Plan**: `Docs/development_plan.md`
- **Prompt Library README**: `Docs/Prompt_library/README.md`
- **This Guide**: `Docs/Prompt_library/prompt_run.md`

---

**Ready to Start? Begin with Day 1!**

```bash
# Open Day 1 prompt
open Docs/Prompt_library/Week1_Infrastructure/Day01_Gmail_API_Initial_Extraction.md

# Or in your editor
code Docs/Prompt_library/Week1_Infrastructure/Day01_Gmail_API_Initial_Extraction.md
```

Good luck building MailU! 🚀
