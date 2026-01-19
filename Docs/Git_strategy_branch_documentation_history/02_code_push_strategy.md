# Code Push Strategy

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

This strategy ensures only verified, tested, and approved code reaches the repository. **Never push code without verification and explicit permission.**

## Pre-Push Checklist

### Mandatory Checks (ALL must pass)

- [ ] **Code Quality**
  - [ ] Linter passes: `ruff check src/` (no errors)
  - [ ] Type checker passes: `mypy src/` (if configured)
  - [ ] Code follows style guide (PEP 8)
  - [ ] All functions have docstrings

- [ ] **Testing**
  - [ ] All existing tests pass: `pytest tests/`
  - [ ] New code has tests (if applicable)
  - [ ] Integration tests pass (if applicable)
  - [ ] Manual testing completed

- [ ] **Security**
  - [ ] No sensitive data in code (API keys, tokens, passwords)
  - [ ] `.env` files not committed
  - [ ] `token.json` not committed
  - [ ] `client_secret_*.json` not committed
  - [ ] Database files not committed

- [ ] **Documentation**
  - [ ] Code is self-documenting
  - [ ] Complex logic has comments
  - [ ] README updated (if needed)
  - [ ] Changelog updated (if needed)

- [ ] **Git State**
  - [ ] Working directory clean: `git status`
  - [ ] No uncommitted changes (or intentionally staged)
  - [ ] Branch is up to date with remote
  - [ ] Commit messages are descriptive

## Pre-Push Verification Script

Create and run before every push:

```bash
#!/bin/bash
# scripts/pre_push_check.sh

echo "Running pre-push checks..."

# 1. Linter
echo "Checking code quality..."
ruff check src/
if [ $? -ne 0 ]; then
    echo "❌ Linter failed. Fix errors before pushing."
    exit 1
fi

# 2. Tests
echo "Running tests..."
pytest tests/ -v
if [ $? -ne 0 ]; then
    echo "❌ Tests failed. Fix tests before pushing."
    exit 1
fi

# 3. Security check
echo "Checking for sensitive data..."
if git diff --cached --name-only | grep -E "\.(env|json|key|pem)$"; then
    echo "❌ Sensitive files detected. Remove from staging."
    exit 1
fi

# 4. Check .gitignore
echo "Verifying .gitignore..."
if ! grep -q "token.json" .gitignore; then
    echo "⚠️  Warning: token.json not in .gitignore"
fi

echo "✅ All pre-push checks passed!"
```

## Permission Workflow

### Step 1: Local Verification
```bash
# Run pre-push checks
./scripts/pre_push_check.sh

# Review changes
git diff origin/your-branch

# Review commit history
git log --oneline -10
```

### Step 2: Request Permission
Before pushing, **explicitly request permission**:

**Format**:
```
Requesting permission to push:
- Branch: feature/day-1-gmail-auth
- Commits: 3
- Changes: OAuth authentication module
- Tests: ✅ All passing
- Linter: ✅ No errors
- Security: ✅ No sensitive data
- Ready for review: Yes/No
```

### Step 3: Get Approval
- **Self-review**: If solo development, review your own code
- **AI review**: Use AI assistant to review code
- **Peer review**: If team development, get peer approval

### Step 4: Push with Verification
```bash
# Only push after approval
git push origin feature/your-branch

# Verify push succeeded
git log origin/your-branch -1
```

## Push Commands by Branch Type

### Feature Branch Push
```bash
# 1. Verify local changes
git status
git diff

# 2. Run pre-push checks
./scripts/pre_push_check.sh

# 3. Request permission (document approval)

# 4. Push
git push origin feature/your-branch

# 5. Verify
git log origin/your-branch -1
```

### Develop Branch Push (via PR only)
```bash
# NEVER push directly to develop
# Always use Pull Request workflow
# See: Pull Request Management
```

### Main Branch Push (via PR only)
```bash
# NEVER push directly to main
# Always merge from staging via PR
# Requires: Approval + CI/CD passing
```

## Preventing Bad Pushes

### Git Hooks

#### Pre-Push Hook
Create `.git/hooks/pre-push`:

```bash
#!/bin/bash
# .git/hooks/pre-push

# Run linter
ruff check src/
if [ $? -ne 0 ]; then
    echo "Pre-push hook: Linter failed"
    exit 1
fi

# Run tests
pytest tests/ --tb=short
if [ $? -ne 0 ]; then
    echo "Pre-push hook: Tests failed"
    exit 1
fi

# Check for sensitive files
if git diff --cached --name-only | grep -E "\.(env|json|key)$"; then
    echo "Pre-push hook: Sensitive files detected"
    exit 1
fi

echo "Pre-push checks passed"
exit 0
```

Make executable:
```bash
chmod +x .git/hooks/pre-push
```

#### Pre-Commit Hook
Create `.git/hooks/pre-commit`:

```bash
#!/bin/bash
# .git/hooks/pre-commit

# Check for sensitive data patterns
if git diff --cached | grep -E "(API_KEY|SECRET|PASSWORD|TOKEN)\s*="; then
    echo "Pre-commit hook: Potential sensitive data detected"
    echo "Review your changes before committing"
    exit 1
fi

# Check file sizes (prevent large files)
git diff --cached --name-only | while read file; do
    size=$(git show :"$file" | wc -c)
    if [ $size -gt 10485760 ]; then  # 10MB
        echo "Pre-commit hook: Large file detected: $file"
        exit 1
    fi
done

exit 0
```

## Push Verification Checklist

Before every push, verify:

### Code Verification
- [ ] Code compiles/runs without errors
- [ ] No syntax errors
- [ ] No import errors
- [ ] No undefined variables
- [ ] No unused imports

### Functionality Verification
- [ ] Feature works as intended
- [ ] Edge cases handled
- [ ] Error handling implemented
- [ ] Logging added where needed

### Integration Verification
- [ ] Integrates with existing code
- [ ] No breaking changes (or documented)
- [ ] Database migrations work (if applicable)
- [ ] API changes backward compatible (if applicable)

### Security Verification
- [ ] No hardcoded secrets
- [ ] Input validation present
- [ ] SQL injection prevented (if applicable)
- [ ] XSS prevented (if applicable)
- [ ] Authentication/authorization correct

## Emergency Push Procedures

### If You Accidentally Pushed Bad Code

#### Option 1: Revert Commit (Recommended)
```bash
# Revert the bad commit
git revert <commit-hash>

# Push the revert
git push origin your-branch
```

#### Option 2: Reset and Force Push (Only for feature branches)
```bash
# Reset to last good commit
git reset --hard <good-commit-hash>

# Force push (ONLY if no one else has pulled)
git push --force origin your-branch
```

**Warning**: Never force push to `main`, `develop`, or `staging`

### If You Pushed Sensitive Data

**IMMEDIATE ACTION REQUIRED**:

1. **Revoke exposed credentials** (API keys, tokens)
2. **Remove from Git history**:
   ```bash
   # Use git filter-branch or BFG Repo-Cleaner
   git filter-branch --force --index-filter \
     "git rm --cached --ignore-unmatch path/to/sensitive-file" \
     --prune-empty --tag-name-filter cat -- --all
   ```
3. **Force push** (coordinate with team)
4. **Update .gitignore**
5. **Document incident** (see Security Measures)

## Push Frequency Guidelines

### Feature Branches
- **During Development**: Push daily or after significant milestones
- **Before PR**: Push final version with all tests passing
- **After Review**: Push fixes based on review feedback

### Develop Branch
- **Never push directly**: Always via PR
- **After Feature Merge**: Automatic via CI/CD
- **Frequency**: Multiple times per day (via PRs)

### Main Branch
- **Never push directly**: Always via PR from staging
- **After Release**: Tagged releases only
- **Frequency**: Weekly or per release cycle

## Push Message Format

When pushing, include context:

```bash
# Good push message
git push origin feature/day-1-gmail-auth \
  -m "Push: OAuth authentication complete, all tests passing"

# Or use git commit message in push
git push origin feature/day-1-gmail-auth
```

## Verification After Push

### Immediate Verification
```bash
# 1. Verify push succeeded
git log origin/your-branch -1

# 2. Check CI/CD status (if configured)
# Visit GitHub/GitLab CI/CD dashboard

# 3. Verify branch on remote
git ls-remote origin your-branch
```

### Post-Push Checklist
- [ ] Push succeeded (no errors)
- [ ] Branch visible on remote
- [ ] CI/CD pipeline started (if configured)
- [ ] No sensitive data exposed
- [ ] Documentation updated

## Best Practices

### Do's
✅ Always run pre-push checks
✅ Get permission before pushing
✅ Push small, logical commits
✅ Write descriptive commit messages
✅ Verify push succeeded
✅ Monitor CI/CD after push

### Don'ts
❌ Push without testing
❌ Push sensitive data
❌ Push large files
❌ Push broken code
❌ Force push to shared branches
❌ Push directly to main/develop
❌ Push without permission

## Integration with Day Prompts

When following day prompts:

1. **During Day**: Regular commits (not pushes)
2. **End of Phase**: Run pre-push checks
3. **Before Push**: Request permission
4. **After Approval**: Push to feature branch
5. **End of Day**: Final push with all work

Example workflow:
```bash
# During day (local commits only)
git add src/auth/gmail_oauth.py
git commit -m "feat(auth): implement OAuth flow"

# End of phase (before push)
./scripts/pre_push_check.sh
# Request permission
# Get approval

# Push after approval
git push origin feature/day-1-gmail-auth
```

---

**Next**: [Security Measures](./03_security_measures.md)
