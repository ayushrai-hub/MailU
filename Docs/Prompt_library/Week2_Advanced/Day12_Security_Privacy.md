# Day 12: Security & Privacy - Execution Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions
**Role**: You are a Senior Security Engineer and Privacy Specialist specializing in authentication security, data encryption, and privacy compliance.

**System Context**: You are working on MailU. Day 11 completed performance optimization. Today's objective is to harden security, implement encryption, and add privacy features.

**Execution Mode**: Follow this prompt systematically. Security is non-negotiable - implement all security measures. Each section must be completed, verified, and audited before proceeding.

**Quality Standard**: Production-ready security with encrypted tokens, secure storage, and comprehensive privacy controls. Must be compliant and secure.

---

## Phase 1: Token Security (Hours 1-4)

### Implementation: Secure Token Storage
**Role**: Security Engineer
**Task**: Encrypt OAuth tokens

**Requirements**:
- [ ] Encrypt OAuth tokens:
  - Use `cryptography.fernet`
  - Generate encryption key
  - Encrypt token.json
  - Store key in environment variable
- [ ] Implement token rotation:
  - Rotate tokens periodically
  - Auto-refresh before expiration
- [ ] Add .env for secrets:
  - Create `.env.example` file
  - Store: CLIENT_ID, CLIENT_SECRET, ENCRYPTION_KEY
  - Use `python-dotenv` to load
- [ ] Add .gitignore entries:
  - `.env`
  - `token.json`
  - `*.enc`
  - `client_secret_*.json`

**Verification Steps**:
1. [ ] Test encryption: Verify tokens encrypted
2. [ ] Test decryption: Verify tokens decrypt correctly
3. [ ] Test .gitignore: Verify secrets not committed
4. [ ] **AUDIT**: Verify security measures work

---

## Phase 2: Data Protection (Hours 5-8)

### Implementation: Privacy Features
**Role**: Privacy Specialist
**Task**: Add privacy and data protection

**Requirements**:
- [ ] Database encryption (optional):
  - Use SQLCipher for SQLite encryption
  - Encrypt database file
- [ ] Secure attachment storage:
  - Encrypt sensitive attachments
  - Secure file permissions
- [ ] Add data deletion feature:
  - `delete_all_data()` function
  - Delete: Emails, attachments, threads, embeddings
  - Complete data wipe
- [ ] Implement privacy controls:
  - Opt-out of analytics
  - Data export feature
  - Privacy settings UI

**Verification Steps**:
1. [ ] Test data deletion: Verify complete deletion
2. [ ] Test privacy controls: Verify all work
3. [ ] Test data export: Verify export works
4. [ ] **AUDIT**: Verify privacy features work

---

## Phase 3: Error Handling (Hours 9-12)

### Implementation: Comprehensive Error Handling
**Role**: Backend Developer
**Task**: Add robust error handling

**Requirements**:
- [ ] Comprehensive try-catch blocks:
  - All API calls wrapped
  - All database operations wrapped
  - All file operations wrapped
- [ ] User-friendly error messages:
  - Clear, actionable messages
  - No technical jargon
  - Helpful suggestions
- [ ] Logging system:
  - Use Python `logging` module
  - Log levels: DEBUG, INFO, WARNING, ERROR
  - Log to file: `logs/app.log`
- [ ] Log rotation:
  - Rotate logs daily
  - Keep 30 days
  - Compress old logs

**Verification Steps**:
1. [ ] Test error handling: Verify all errors caught
2. [ ] Test error messages: Verify user-friendly
3. [ ] Test logging: Verify logs created
4. [ ] **AUDIT**: Verify production-grade stability

---

## End of Day Verification & Audit

### Security Audit
**Role**: Security Engineer
**Tasks**:
1. [ ] Verify tokens encrypted
2. [ ] Verify secrets not in code
3. [ ] Verify .gitignore correct
4. [ ] Test security measures

### Privacy Audit
**Role**: Privacy Specialist
**Tasks**:
1. [ ] Verify data deletion works
2. [ ] Verify privacy controls work
3. [ ] Verify data export works

### Code Quality Audit
**Role**: Senior Code Reviewer
**Tasks**:
1. [ ] Run linter: `ruff check src/`
2. [ ] Fix all linting errors
3. [ ] Verify error handling comprehensive

### Documentation
**Role**: Technical Writer
**Tasks**:
1. [ ] Document security measures
2. [ ] Document privacy features
3. [ ] Update `README.md`
4. [ ] Update `development_timeline_task_goal.md` with Day 12 completion

### Git Commit
**Role**: Version Control Manager
**Tasks**:
1. [ ] Review changes: `git status`
2. [ ] Stage files: `git add src/ .env.example`
3. [ ] Commit: `git commit -m "Day 12: Security hardening, encryption, privacy features"`

---

## Success Criteria

✅ **Day 12 Complete When**:
- [ ] OAuth tokens encrypted
- [ ] Secrets in environment variables
- [ ] Privacy features implemented
- [ ] Error handling comprehensive
- [ ] Logging system working
- [ ] All code committed to git
