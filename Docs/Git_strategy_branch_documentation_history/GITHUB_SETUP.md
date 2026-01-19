# GitHub Repository Setup Guide

This guide walks you through setting up your GitHub repository with the branching strategy defined in `01_branching_strategy.md`.

## Prerequisites

- Git repository initialized locally (✓ Complete)
- GitHub account
- Repository created on GitHub (or ready to create)

## Step 1: Create GitHub Repository

### Option A: New Repository

1. Go to [GitHub](https://github.com/new)
2. Repository name: `MailU` (or your preferred name)
3. Description: "AI-powered email intelligence system"
4. Visibility: Private (recommended for initial development)
5. **Do NOT** initialize with README, .gitignore, or license (we already have these)
6. Click "Create repository"

### Option B: Existing Repository

If you already have a repository, ensure it's empty or you're ready to push your local code.

## Step 2: Connect Local Repository to GitHub

```bash
# Add GitHub remote (replace with your repository URL)
git remote add origin git@github.com:YOUR_USERNAME/MailU.git

# Or if using HTTPS:
git remote add origin https://github.com/YOUR_USERNAME/MailU.git

# Verify remote was added
git remote -v

# Push all branches to GitHub
git push -u origin main
git push -u origin develop
git push -u origin staging
```

## Step 3: Set Default Branch

1. Go to your repository on GitHub
2. Click **Settings** → **Branches**
3. Under "Default branch", ensure **main** is selected
4. Click "Update" if needed

## Step 4: Configure Branch Protection Rules

### Protect `main` Branch

1. Go to **Settings** → **Branches**
2. Click **Add branch protection rule**
3. Branch name pattern: `main`
4. Configure the following settings:

**Required Settings:**
- ✅ **Require a pull request before merging**
  - ✅ Require approvals: 1
  - ✅ Dismiss stale pull request approvals when new commits are pushed
  - ✅ Require review from Code Owners (optional)
- ✅ **Require status checks to pass before merging**
  - ✅ Require branches to be up to date before merging
  - Add status checks: tests, linting (after CI/CD setup)
- ✅ **Require conversation resolution before merging**
- ✅ **Require signed commits** (optional but recommended)
- ✅ **Do not allow bypassing the above settings**
- ✅ **Restrict who can push to matching branches** (select authorized users)

**Restrictions:**
- ✅ **Lock branch** (prevents all pushes, including admins) - Optional for solo dev
- ❌ **Allow force pushes** - Keep DISABLED
- ❌ **Allow deletions** - Keep DISABLED

5. Click **Create** or **Save changes**

### Protect `develop` Branch

1. Add another branch protection rule
2. Branch name pattern: `develop`
3. Configure similar settings:

**Required Settings:**
- ✅ **Require a pull request before merging**
  - ✅ Require approvals: 1 (can be relaxed for solo development)
- ✅ **Require status checks to pass before merging**
  - Add status checks: tests, linting
- ✅ **Require conversation resolution before merging**

**Less Strict Than Main:**
- Can allow force pushes in emergency (not recommended)
- Can allow direct pushes from authorized users (solo dev only)

4. Click **Create**

### Protect `staging` Branch

1. Add another branch protection rule
2. Branch name pattern: `staging`
3. Configure settings:

**Required Settings:**
- ✅ **Require a pull request before merging**
- ✅ **Require status checks to pass before merging**
  - Require full test suite
  - Require integration tests
- ✅ **Require conversation resolution before merging**

4. Click **Create**

## Step 5: Setup Branch Policies (Optional)

### Auto-delete Head Branches

1. Go to **Settings** → **General**
2. Scroll to "Pull Requests"
3. ✅ Enable **Automatically delete head branches**

This will auto-delete feature branches after PR merge.

### Merge Button Options

Configure merge strategies:

- ✅ **Allow merge commits** - For feature → develop
- ✅ **Allow squash merging** - For cleaning up commit history
- ✅ **Allow rebase merging** - For linear history
- Consider: Disable "Allow merge commits" to force squash/rebase

## Step 6: Setup GitHub Actions (Optional but Recommended)

Create `.github/workflows/ci.yml`:

```yaml
name: CI

on:
  pull_request:
    branches: [main, develop, staging]
  push:
    branches: [main, develop, staging]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest ruff
      - name: Run linter
        run: ruff check src/
      - name: Run tests
        run: pytest tests/ -v

  security:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run security scan
        run: |
          pip install safety
          safety check -r requirements.txt
```

This will automatically run tests and linting on all PRs.

## Step 7: Configure Repository Settings

### General Settings

1. Go to **Settings** → **General**
2. **Features**:
   - ✅ Issues
   - ✅ Projects (if using project boards)
   - ✅ Wiki (optional)
   - ❌ Discussions (optional)

### Collaborators (Team Setup)

1. Go to **Settings** → **Collaborators and teams**
2. Add team members with appropriate permissions:
   - **Admin**: Full access
   - **Maintain**: Merge without approval (use sparingly)
   - **Write**: Create branches, open PRs
   - **Read**: View only

## Step 8: Setup Code Owners (Optional)

Create `.github/CODEOWNERS`:

```
# Global owners
* @your-username

# Specific paths
/src/auth/ @auth-team-member
/src/db/ @database-team-member
/Docs/ @documentation-team-member
```

Code owners will automatically be requested for review on relevant PRs.

## Step 9: Setup Issue Templates (Optional)

Create `.github/ISSUE_TEMPLATE/bug_report.md`:

```markdown
---
name: Bug Report
about: Report a bug
title: '[BUG] '
labels: bug
assignees: ''
---

**Describe the bug**
A clear description of the bug.

**To Reproduce**
Steps to reproduce the behavior.

**Expected behavior**
What you expected to happen.

**Environment:**
- OS: [e.g., macOS 13.0]
- Python version: [e.g., 3.10]
- Browser: [if applicable]
```

Create `.github/ISSUE_TEMPLATE/feature_request.md`:

```markdown
---
name: Feature Request
about: Suggest a new feature
title: '[FEATURE] '
labels: enhancement
assignees: ''
---

**Feature Description**
Clear description of the proposed feature.

**Use Case**
Why is this feature needed?

**Proposed Solution**
How should this feature work?
```

## Step 10: Setup Pull Request Template

Create `.github/pull_request_template.md`:

```markdown
## Description
Brief description of changes.

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-reviewed code
- [ ] Commented complex logic
- [ ] Updated documentation
- [ ] No new warnings
- [ ] Added tests for new features
- [ ] All tests pass

## Related Issues
Closes #(issue number)
```

## Step 11: Verify Setup

### Check Branch Protection

```bash
# List protected branches (requires GitHub CLI)
gh api repos/:owner/:repo/branches/main/protection

# Or check via web interface
# Settings → Branches → Branch protection rules
```

### Test Workflow

1. Create a feature branch:
   ```bash
   ./scripts/git/create-feature-branch.sh test-setup
   ```

2. Make a small change:
   ```bash
   echo "# Test" > test.md
   git add test.md
   git commit -m "test: verify Git setup"
   ```

3. Push and create PR:
   ```bash
   git push origin feature/test-setup
   ```

4. Go to GitHub and create PR to `develop`

5. Verify:
   - Cannot merge without approval (if configured)
   - Status checks run (if configured)
   - Branch protection rules are enforced

6. Clean up:
   ```bash
   # Close PR without merging
   # Delete branch
   git checkout develop
   git branch -D feature/test-setup
   git push origin --delete feature/test-setup
   ```

## Step 12: Document Remote URLs

Update your team documentation with:

```bash
# SSH (recommended for development)
git@github.com:YOUR_USERNAME/MailU.git

# HTTPS (for CI/CD or temporary access)
https://github.com/YOUR_USERNAME/MailU.git
```

## Troubleshooting

### Cannot Push to Protected Branch

**Error**: `remote: error: GH006: Protected branch update failed`

**Solution**: You're trying to push directly to a protected branch. Create a feature branch instead:

```bash
git checkout -b feature/your-feature
git push origin feature/your-feature
# Create PR on GitHub
```

### Status Checks Not Running

**Issue**: GitHub Actions not triggering

**Solutions**:
1. Ensure `.github/workflows/ci.yml` exists
2. Check Actions tab on GitHub for errors
3. Verify workflow file syntax

### Force Push Needed (Emergency Only)

**Situation**: Accidentally pushed sensitive data

**Steps**:
1. Remove from history: `git filter-branch` or `BFG Repo-Cleaner`
2. Temporarily disable branch protection (Settings → Branches)
3. Force push: `git push --force origin main`
4. Re-enable branch protection immediately
5. Rotate any exposed credentials

⚠️ **Never force push without team coordination**

## Quick Reference

### Helper Scripts Available

```bash
# Create feature branch
./scripts/git/create-feature-branch.sh <description>

# Create hotfix branch
./scripts/git/create-hotfix-branch.sh <description>

# Finish feature (prepare for PR)
./scripts/git/finish-feature.sh

# Daily sync with develop
./scripts/git/daily-sync.sh

# Cleanup merged branches
./scripts/git/cleanup-branches.sh

# Setup commit template
./scripts/git/setup-commit-template.sh
```

### Common Commands

```bash
# Check remote
git remote -v

# Fetch all branches
git fetch --all

# List all branches (local + remote)
git branch -a

# Check branch protection (requires gh CLI)
gh repo view --web  # Opens repo settings in browser
```

## Next Steps

1. ✅ Repository created on GitHub
2. ✅ Local repository connected
3. ✅ All branches pushed
4. ✅ Branch protection rules configured
5. ✅ GitHub Actions setup (optional)
6. ✅ Team members added (if applicable)
7. Start development with feature branches!

**Ready to start development?** See [01_branching_strategy.md](./01_branching_strategy.md) for workflow guidelines.

---

**Last Updated**: January 2026
