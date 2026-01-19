# Product Development Workflow

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

Structured workflow for MailU development following the 17-day prompt system, ensuring systematic progress from Day 1 to Day 17.

## Daily Development Cycle

### Morning Setup (15 minutes)

```bash
# 1. Update from develop
git checkout develop
git pull origin develop

# 2. Create/switch to day branch
git checkout -b feature/day-X-description
# OR if branch exists
git checkout feature/day-X-description
git merge develop  # Sync latest changes

# 3. Open day prompt
open Docs/Prompt_library/WeekX_XXX/DayXX_Description.md

# 4. Review day objectives
# Read: Goals, Tasks, Success Criteria
```

### Development Phase (8-10 hours)

#### Phase-by-Phase Execution

1. **Read Phase Requirements**
   - Understand what to build
   - Note file paths and structure
   - Review integration points

2. **Implement Code**
   ```bash
   # Create files as specified
   touch src/module/file.py
   
   # Write code following requirements
   # Follow coding standards
   ```

3. **Test Implementation**
   ```bash
   # Run tests
   pytest tests/test_module.py
   
   # Manual testing
   python scripts/test_feature.py
   ```

4. **Commit Progress**
   ```bash
   git add src/module/
   git commit -m "feat(module): implement feature X"
   ```

5. **Verify Phase Completion**
   - Run verification steps from prompt
   - Complete audit tasks
   - Document any issues

### End of Phase (30 minutes)

```bash
# 1. Run quality checks
ruff check src/
pytest tests/

# 2. Update documentation
# Update relevant docs

# 3. Commit phase completion
git add .
git commit -m "feat(module): complete phase X verification"
```

### End of Day (1-2 hours)

#### Completion Checklist

- [ ] All phases completed
- [ ] All verification steps passed
- [ ] Code quality checks pass
- [ ] Tests passing
- [ ] Documentation updated
- [ ] Security checks passed

#### Pre-Push Verification

```bash
# 1. Run pre-push checks
./scripts/pre_push_check.sh

# 2. Review changes
git diff develop

# 3. Request permission (document approval)

# 4. Push to remote
git push origin feature/day-X-description
```

#### Day Completion

```bash
# 1. Update progress log
# Edit Docs/PROGRESS_LOG.md

# 2. Update development timeline
# Edit Docs/development_timeline_task_goal.md

# 3. Create PR if feature complete
# See: Pull Request Management

# 4. Prepare for next day
# Review next day's prompt
```

## Week 1 Workflow (Days 1-7)

### Day 1: Gmail API & Initial Extraction
- **Branch**: `feature/day-1-gmail-api-integration`
- **Focus**: OAuth, email fetching, parsing
- **Deliverable**: Can fetch and parse emails

### Day 2: Data Storage & Batch Processing
- **Branch**: `feature/day-2-database-storage`
- **Focus**: Database schema, batch processing
- **Deliverable**: All emails stored in database

### Day 3: Categorization System
- **Branch**: `feature/day-3-email-categorization`
- **Focus**: Rule-based + zero-shot classification
- **Deliverable**: >85% categorization accuracy

### Day 4: Embeddings & Vector Database
- **Branch**: `feature/day-4-embeddings-vectordb`
- **Focus**: Embeddings, ChromaDB, semantic search
- **Deliverable**: Semantic search working

### Day 5: Ollama & RAG Integration
- **Branch**: `feature/day-5-rag-integration`
- **Focus**: Ollama setup, RAG pipeline
- **Deliverable**: Conversational AI working

### Day 6: Thread Analysis & Summarization
- **Branch**: `feature/day-6-thread-summarization`
- **Focus**: Thread analysis, email summaries
- **Deliverable**: All emails summarized

### Day 7: Streamlit Interface MVP
- **Branch**: `feature/day-7-streamlit-mvp`
- **Focus**: UI implementation
- **Deliverable**: Working Streamlit app

## Week 2 Workflow (Days 8-14)

### Day 8: Document Generation
- **Branch**: `feature/day-8-report-generation`
- **Focus**: Report system, exports

### Day 9: Advanced Search & Filtering
- **Branch**: `feature/day-9-advanced-search`
- **Focus**: Multi-filter, attachments

### Day 10: UI/UX Enhancement
- **Branch**: `feature/day-10-ui-polish`
- **Focus**: Design, visualizations

### Day 11: Performance Optimization
- **Branch**: `feature/day-11-performance`
- **Focus**: Query optimization, caching

### Day 12: Security & Privacy
- **Branch**: `feature/day-12-security`
- **Focus**: Encryption, privacy features

### Day 13: Testing & Quality Assurance
- **Branch**: `feature/day-13-testing`
- **Focus**: Test suite, >80% coverage

### Day 14: Documentation & Deployment
- **Branch**: `feature/day-14-deployment`
- **Focus**: Docs, Docker, deployment

## Integration Points

### Between Days

1. **Day 1 → Day 2**
   - Email parser feeds database
   - Verify parser output matches schema

2. **Day 2 → Day 3**
   - Database provides emails for categorization
   - Verify database queries work

3. **Day 3 → Day 4**
   - Categorized emails ready for embedding
   - Verify categories stored correctly

4. **Day 4 → Day 5**
   - Embeddings enable semantic search for RAG
   - Verify search returns relevant results

5. **Day 5 → Day 6**
   - RAG system can summarize emails
   - Verify RAG context retrieval works

6. **Day 6 → Day 7**
   - All backend features ready for UI
   - Verify APIs work

### Testing Integration

After each day:
```bash
# Test integration with previous days
python scripts/test_integration.py

# Verify end-to-end flow
python scripts/test_e2e.py
```

## Progress Tracking

### Daily Progress Log

Update `Docs/PROGRESS_LOG.md`:

```markdown
## Day X: [Feature Name]
- [x] Phase 1: [Description]
- [x] Phase 2: [Description]
- [x] Phase 3: [Description]
- [x] End of Day Audit
- [x] Git Commit
- **Status**: ✅ Complete
- **Notes**: [Any issues or learnings]
```

### Development Timeline Updates

Update `Docs/development_timeline_task_goal.md`:
- Mark completed tasks with [x]
- Update status indicators
- Document blockers or issues

## Quality Gates

### Phase Gate
- Must pass before moving to next phase
- Verification steps completed
- Code quality checks pass

### Day Gate
- Must pass before marking day complete
- All phases complete
- Integration tests pass
- Documentation updated

### Week Gate
- Must pass before starting next week
- All days complete
- End-to-end tests pass
- Code review completed

## Handling Blockers

### Technical Blocker

1. **Document Issue**
   ```markdown
   ## Blocker: [Issue Description]
   - Day: X
   - Phase: Y
   - Impact: [What's blocked]
   - Attempted Solutions: [What you tried]
   ```

2. **Seek Help**
   - Review documentation
   - Check similar implementations
   - Use AI assistant
   - Research solutions

3. **Workaround**
   - Implement temporary solution
   - Document limitation
   - Plan proper fix

### Time Blocker

1. **Prioritize**
   - Focus on MVP features
   - Defer nice-to-have
   - Use buffer days

2. **Adjust Timeline**
   - Update development timeline
   - Document changes
   - Reassess priorities

## Best Practices

### Do's
✅ Follow day prompts systematically
✅ Complete verification steps
✅ Commit frequently (after each phase)
✅ Test before committing
✅ Document decisions
✅ Update progress logs

### Don'ts
❌ Skip verification steps
❌ Move to next phase without completing current
❌ Commit untested code
❌ Skip documentation
❌ Ignore integration points
❌ Work on multiple days simultaneously

---

**Next**: [Feature Addition Workflow](./05_feature_addition_workflow.md)
