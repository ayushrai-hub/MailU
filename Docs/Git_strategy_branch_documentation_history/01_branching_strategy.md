# Branching Strategy

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

MailU uses a Git Flow-inspired branching strategy optimized for solo and small team development, with clear separation between development, staging, and production.

## Branch Types

### Main Branches

#### `main` (Production)
- **Purpose**: Production-ready code only
- **Protection**: Protected, requires PR approval
- **Merges From**: `develop` → `staging` → `main`
- **Tags**: All releases tagged (e.g., `v1.0.0`)
- **Never**: Direct commits, force push, or deletion

#### `develop` (Development)
- **Purpose**: Integration branch for features
- **Protection**: Protected, requires PR for merges
- **Merges From**: Feature branches, hotfix branches
- **Status**: Always deployable to staging
- **Never**: Direct commits without review

#### `staging` (Pre-Production)
- **Purpose**: Pre-production testing environment
- **Protection**: Protected
- **Merges From**: `develop` (for releases)
- **Status**: Production-ready candidate
- **Testing**: Full integration testing before merge to `main`

### Supporting Branches

#### Feature Branches
- **Naming**: `feature/day-X-description` or `feature/component-name`
- **Examples**: 
  - `feature/day-1-gmail-auth`
  - `feature/semantic-search`
  - `feature/email-categorization`
- **Source**: `develop`
- **Merge To**: `develop` (via PR)
- **Lifetime**: Delete after merge
- **Convention**: One feature per branch

#### Hotfix Branches
- **Naming**: `hotfix/issue-description` or `hotfix/critical-bug`
- **Examples**:
  - `hotfix/oauth-token-expiry`
  - `hotfix/security-vulnerability`
- **Source**: `main` (for production fixes)
- **Merge To**: `main` and `develop`
- **Priority**: High - immediate fixes
- **Lifetime**: Delete after merge

#### Bugfix Branches
- **Naming**: `bugfix/issue-description`
- **Examples**:
  - `bugfix/email-parsing-error`
  - `bugfix/search-performance`
- **Source**: `develop`
- **Merge To**: `develop` (via PR)
- **Priority**: Medium - non-critical fixes

#### Release Branches
- **Naming**: `release/vX.Y.Z` or `release/week-X`
- **Examples**:
  - `release/v1.0.0`
  - `release/week-1-mvp`
- **Source**: `develop`
- **Merge To**: `main` and `develop`
- **Purpose**: Final testing, version bumping
- **Lifetime**: Delete after merge

## Branch Workflow

### Starting Development

```bash
# 1. Ensure develop is up to date
git checkout develop
git pull origin develop

# 2. Create feature branch
git checkout -b feature/day-1-gmail-auth

# 3. Verify branch creation
git branch
```

### Daily Development

```bash
# Start of day: Update from develop
git checkout develop
git pull origin develop
git checkout feature/your-branch
git merge develop  # Resolve conflicts if any

# During development: Regular commits
git add .
git commit -m "feat: implement OAuth authentication"

# End of day: Push to remote
git push origin feature/your-branch
```

### Completing a Feature

```bash
# 1. Ensure all tests pass
pytest tests/
ruff check src/

# 2. Update documentation
# 3. Create PR to develop
# 4. After merge, delete local branch
git checkout develop
git pull origin develop
git branch -d feature/your-branch
```

## Branch Naming Conventions

### Format
```
<type>/<scope>/<description>
```

### Types
- `feature/` - New features
- `bugfix/` - Bug fixes
- `hotfix/` - Critical production fixes
- `release/` - Release preparation
- `refactor/` - Code refactoring
- `docs/` - Documentation only
- `test/` - Test additions/changes
- `chore/` - Maintenance tasks

### Examples
```
feature/day-1-gmail-auth
feature/email-categorization
bugfix/parsing-encoding-error
hotfix/security-token-leak
refactor/database-connection-pool
docs/api-documentation-update
```

## Branch Protection Rules

### `main` Branch
- ✅ Require pull request reviews (1 approval minimum)
- ✅ Require status checks to pass
- ✅ Require branches to be up to date
- ✅ No force push
- ✅ No deletion
- ✅ Require signed commits (optional but recommended)

### `develop` Branch
- ✅ Require pull request reviews
- ✅ Require status checks (tests, linting)
- ✅ No force push
- ✅ No direct commits (except hotfixes)

### `staging` Branch
- ✅ Require pull request reviews
- ✅ Require full test suite to pass
- ✅ No force push

## Branch Lifecycle

### Feature Branch Lifecycle
1. **Create** from `develop`
2. **Develop** feature with regular commits
3. **Test** locally and in CI
4. **Create PR** to `develop`
5. **Review** and address feedback
6. **Merge** via PR
7. **Delete** branch after merge

### Hotfix Branch Lifecycle
1. **Create** from `main`
2. **Fix** critical issue
3. **Test** thoroughly
4. **Create PR** to `main` and `develop`
5. **Merge** to both branches
6. **Tag** release if needed
7. **Delete** branch after merge

## Branch Cleanup

### Regular Cleanup
```bash
# List merged branches
git branch --merged develop

# Delete local merged branches
git branch -d feature/old-feature

# Delete remote merged branches
git push origin --delete feature/old-feature
```

### Cleanup Schedule
- **Weekly**: Remove merged feature branches
- **After Release**: Remove release branches
- **After Hotfix**: Remove hotfix branches

## Conflict Resolution

### When Conflicts Occur
1. **Stop** current work
2. **Fetch** latest changes: `git fetch origin`
3. **Rebase** or merge: `git rebase develop` or `git merge develop`
4. **Resolve** conflicts manually
5. **Test** after resolution
6. **Continue** development

### Conflict Resolution Strategy
- **Prefer rebase** for cleaner history (feature branches)
- **Use merge** for shared branches (develop, main)
- **Never force push** to shared branches
- **Document** resolution in commit message

## Best Practices

### Do's
✅ Create descriptive branch names
✅ Keep branches focused (one feature per branch)
✅ Regularly sync with develop
✅ Delete merged branches
✅ Use meaningful commit messages
✅ Test before creating PR

### Don'ts
❌ Work directly on `main` or `develop`
❌ Force push to shared branches
❌ Create branches from outdated develop
❌ Leave branches unmerged for weeks
❌ Use generic branch names
❌ Commit sensitive data

## Integration with Day Prompts

When following day prompts:
1. **Day Start**: Create feature branch `feature/day-X-description`
2. **During Day**: Regular commits on feature branch
3. **Day End**: Push to remote, create PR if feature complete
4. **After Review**: Merge to develop

Example:
```bash
# Day 1 start
git checkout develop
git pull
git checkout -b feature/day-1-gmail-api-integration

# During day
git add src/auth/
git commit -m "feat(auth): implement Gmail OAuth authentication"

# Day 1 end
git push origin feature/day-1-gmail-api-integration
# Create PR to develop
```

## Emergency Procedures

### If Branch Gets Corrupted
```bash
# Create backup
git branch backup-branch-name

# Reset to last known good commit
git reset --hard <commit-hash>

# Or restore from remote
git fetch origin
git reset --hard origin/branch-name
```

### If Accidentally Committed to Wrong Branch
```bash
# Stash changes
git stash

# Switch to correct branch
git checkout correct-branch

# Apply stash
git stash pop

# Remove from wrong branch (if not pushed)
git checkout wrong-branch
git reset --hard HEAD~1
```

---

**Next**: [Code Push Strategy](./02_code_push_strategy.md)
