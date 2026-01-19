# Git Helper Scripts

Collection of scripts to streamline Git workflow following the branching strategy defined in `Docs/Git_strategy_branch_documentation_history/01_branching_strategy.md`.

## Available Scripts

### 1. `create-feature-branch.sh`

Create a new feature branch from the latest `develop`.

**Usage:**
```bash
./scripts/git/create-feature-branch.sh <description>
```

**Examples:**
```bash
./scripts/git/create-feature-branch.sh day-1-gmail-auth
./scripts/git/create-feature-branch.sh email-categorization
./scripts/git/create-feature-branch.sh semantic-search
```

**What it does:**
1. Updates `develop` branch from remote
2. Creates `feature/<description>` branch
3. Checks out the new branch
4. Displays next steps

### 2. `create-hotfix-branch.sh`

Create a hotfix branch from `main` for critical production fixes.

**Usage:**
```bash
./scripts/git/create-hotfix-branch.sh <description>
```

**Examples:**
```bash
./scripts/git/create-hotfix-branch.sh oauth-token-expiry
./scripts/git/create-hotfix-branch.sh security-vulnerability
```

**What it does:**
1. Updates `main` branch from remote
2. Creates `hotfix/<description>` branch from `main`
3. Checks out the new branch
4. Displays hotfix workflow steps

⚠️ **Use only for CRITICAL production issues**

### 3. `finish-feature.sh`

Prepare feature branch for PR to `develop`.

**Usage:**
```bash
# From your feature branch
./scripts/git/finish-feature.sh
```

**What it does:**
1. Checks for uncommitted changes
2. Merges latest `develop` into feature branch
3. Runs tests (if `pytest` available)
4. Runs linter (if `ruff` available)
5. Pushes to remote
6. Displays PR creation instructions

**Checklist performed:**
- ✓ No uncommitted changes
- ✓ Merged with develop
- ✓ Tests pass
- ✓ No linting errors
- ✓ Pushed to remote

### 4. `daily-sync.sh`

Sync your feature branch with latest `develop` changes.

**Usage:**
```bash
# From your feature branch
./scripts/git/daily-sync.sh
```

**When to use:**
- At the start of each day
- Before starting new work
- After team members merge changes to `develop`

**What it does:**
1. Checks for uncommitted changes (offers to stash)
2. Updates `develop` from remote
3. Merges `develop` into current branch
4. Restores stashed changes (if any)

### 5. `cleanup-branches.sh`

Remove local branches that have been merged to `develop`.

**Usage:**
```bash
./scripts/git/cleanup-branches.sh
```

**When to use:**
- Weekly cleanup
- After completing multiple features
- When local branch list gets cluttered

**What it does:**
1. Updates `develop` branch
2. Lists branches merged to `develop`
3. Asks for confirmation
4. Deletes confirmed branches

**Safe branches (never deleted):**
- `main`
- `develop`
- `staging`
- Current branch

### 6. `setup-commit-template.sh`

Configure Git to use commit message template.

**Usage:**
```bash
./scripts/git/setup-commit-template.sh
```

**Run once per repository** to set up commit message template.

**What it does:**
1. Configures Git to use `.gitmessage` template
2. Template provides structure for conventional commits

**After setup**, when you run `git commit`, your editor will open with:
```
# <type>(<scope>): <subject>
#
# <body>
#
# <footer>
```

## Quick Workflow Examples

### Starting a New Feature

```bash
# Create feature branch
./scripts/git/create-feature-branch.sh user-authentication

# Make changes
git add .
git commit -m "feat(auth): implement OAuth authentication"

# More commits...
git commit -m "feat(auth): add token refresh mechanism"

# Finish feature
./scripts/git/finish-feature.sh

# Create PR on GitHub to develop
```

### Daily Development

```bash
# Start of day - sync with develop
./scripts/git/daily-sync.sh

# Make changes throughout the day
git add .
git commit -m "feat: add email parser"

# End of day - push to remote
git push origin feature/your-feature
```

### Hotfix Workflow

```bash
# Create hotfix from main
./scripts/git/create-hotfix-branch.sh critical-bug

# Fix the issue
git add .
git commit -m "hotfix: resolve authentication bug"

# Test thoroughly
pytest tests/

# Push and create PRs to BOTH main and develop
git push origin hotfix/critical-bug
```

### Weekly Cleanup

```bash
# Clean up merged branches
./scripts/git/cleanup-branches.sh

# Review and confirm deletion
```

## Commit Message Guidelines

All scripts encourage conventional commit format:

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting)
- `refactor`: Code refactoring
- `test`: Test additions/changes
- `chore`: Maintenance tasks

### Examples
```bash
feat(auth): add Gmail OAuth authentication
fix(db): resolve connection pool leak
docs(api): update endpoint documentation
refactor(parser): simplify email parsing logic
test(classifier): add unit tests for categorization
chore(deps): update dependencies
```

## Configuration

### First-Time Setup

```bash
# 1. Make scripts executable (already done)
chmod +x scripts/git/*.sh

# 2. Setup commit message template
./scripts/git/setup-commit-template.sh

# 3. Verify setup
git config commit.template  # Should show path to .gitmessage
```

### Optional: Add Aliases

Add to your `~/.bashrc` or `~/.zshrc`:

```bash
alias gfeat='~/path/to/MailU/scripts/git/create-feature-branch.sh'
alias ghotfix='~/path/to/MailU/scripts/git/create-hotfix-branch.sh'
alias gfinish='~/path/to/MailU/scripts/git/finish-feature.sh'
alias gsync='~/path/to/MailU/scripts/git/daily-sync.sh'
alias gclean='~/path/to/MailU/scripts/git/cleanup-branches.sh'
```

Then you can use:
```bash
gfeat my-new-feature
gsync
gfinish
```

## Script Requirements

All scripts require:
- Git installed and repository initialized
- Bash shell (default on macOS/Linux)

Optional but recommended:
- `pytest` - for running tests in `finish-feature.sh`
- `ruff` - for linting in `finish-feature.sh`
- `gh` (GitHub CLI) - for enhanced GitHub operations

## Troubleshooting

### Script Permission Denied

```bash
chmod +x scripts/git/<script-name>.sh
```

### Merge Conflicts During Sync

1. Script will stop and notify you
2. Resolve conflicts manually:
   ```bash
   # Edit conflicted files
   git add <resolved-files>
   git commit
   ```
3. Continue with your work

### Cannot Push - Protected Branch

You're trying to push to a protected branch (`main`, `staging`). Use feature branches instead.

### Tests Failing in finish-feature.sh

Fix the failing tests before creating PR. The script enforces quality checks.

## Additional Resources

- [Branching Strategy](../../Docs/Git_strategy_branch_documentation_history/01_branching_strategy.md)
- [Code Push Strategy](../../Docs/Git_strategy_branch_documentation_history/02_code_push_strategy.md)
- [GitHub Setup Guide](../../Docs/Git_strategy_branch_documentation_history/GITHUB_SETUP.md)
- [Git Commands Reference](../../Docs/Git_strategy_branch_documentation_history/19_git_commands_reference.md)

## Support

For issues or suggestions:
1. Check the troubleshooting section above
2. Review the branching strategy documentation
3. Open an issue on GitHub

---

**Maintained by**: MailU Development Team  
**Last Updated**: January 2026
