# Git Workflow Quick Reference

Quick command reference for MailU Git workflow.

## Daily Commands

```bash
# Start of day - sync with develop
./scripts/git/daily-sync.sh

# Create feature branch
./scripts/git/create-feature-branch.sh my-feature

# Check status
git status

# Stage changes
git add .                    # All files
git add path/to/file        # Specific file
git add -p                   # Interactive staging

# Commit
git commit                   # Opens editor with template
git commit -m "feat: message"  # Quick commit

# Push
git push origin feature/my-feature

# Finish feature (run tests, push)
./scripts/git/finish-feature.sh
```

## Branch Management

```bash
# List branches
git branch                   # Local branches
git branch -a                # All branches (local + remote)
git branch -r                # Remote branches only

# Switch branches
git checkout develop
git checkout main
git checkout feature/my-feature

# Create and switch
git checkout -b feature/new-feature

# Delete branch
git branch -d feature/old-feature     # Safe delete (merged only)
git branch -D feature/old-feature     # Force delete

# Clean up merged branches
./scripts/git/cleanup-branches.sh
```

## Viewing Changes

```bash
# See what changed
git status                   # File status
git diff                     # Unstaged changes
git diff --staged            # Staged changes
git diff develop             # Compare with develop

# View history
git log                      # Full log
git log --oneline            # Compact log
git log --graph --oneline    # Visual branch history
git log -p                   # Show patches

# Show specific commit
git show <commit-hash>
git show HEAD                # Latest commit
git show HEAD~1              # Previous commit
```

## Syncing with Remote

```bash
# Fetch changes (doesn't merge)
git fetch origin
git fetch --all

# Pull changes (fetch + merge)
git pull origin develop
git pull origin main

# Push changes
git push origin feature/my-feature
git push -u origin feature/my-feature  # Set upstream
git push --all                          # Push all branches

# Update feature branch from develop
./scripts/git/daily-sync.sh
# Or manually:
git checkout develop
git pull origin develop
git checkout feature/my-feature
git merge develop
```

## Stashing Changes

```bash
# Stash uncommitted changes
git stash
git stash save "description"

# List stashes
git stash list

# Apply stash
git stash pop                # Apply and remove
git stash apply              # Apply but keep in stash
git stash apply stash@{0}    # Apply specific stash

# Clear stashes
git stash drop               # Remove latest stash
git stash drop stash@{0}     # Remove specific stash
git stash clear              # Remove all stashes
```

## Undoing Changes

```bash
# Discard unstaged changes
git restore path/to/file
git restore .                # All files

# Unstage changes
git restore --staged path/to/file
git reset HEAD path/to/file

# Undo last commit (keep changes)
git reset --soft HEAD~1

# Undo last commit (discard changes) ⚠️
git reset --hard HEAD~1

# Amend last commit
git commit --amend           # Opens editor
git commit --amend -m "new message"  # Quick amend

# Revert commit (creates new commit)
git revert <commit-hash>
```

## Conflict Resolution

```bash
# When merge conflict occurs
# 1. See conflicted files
git status

# 2. Open and resolve conflicts in files
# Look for markers: <<<<<<<, =======, >>>>>>>

# 3. After resolving, stage files
git add path/to/resolved-file

# 4. Complete merge
git commit                   # For merge conflicts
git rebase --continue        # For rebase conflicts

# Abort merge/rebase
git merge --abort
git rebase --abort
```

## Working with Remotes

```bash
# View remotes
git remote -v

# Add remote (first time setup)
git remote add origin git@github.com:username/MailU.git

# Change remote URL
git remote set-url origin <new-url>

# Remove remote
git remote remove origin

# Fetch from remote
git fetch origin
git fetch --prune            # Remove deleted remote branches
```

## Tagging (Releases)

```bash
# Create tag
git tag v1.0.0
git tag -a v1.0.0 -m "Release version 1.0.0"

# List tags
git tag
git tag -l "v1.*"

# Push tags
git push origin v1.0.0
git push origin --tags       # Push all tags

# Delete tag
git tag -d v1.0.0            # Local
git push origin --delete v1.0.0  # Remote
```

## Hotfix Workflow

```bash
# 1. Create hotfix from main
./scripts/git/create-hotfix-branch.sh critical-bug

# 2. Fix and commit
git add .
git commit -m "hotfix: resolve critical issue"

# 3. Test thoroughly
pytest tests/

# 4. Push
git push origin hotfix/critical-bug

# 5. Create PRs to BOTH main and develop on GitHub

# 6. After merge, tag release
git checkout main
git pull
git tag -a v1.0.1 -m "Hotfix: critical bug fix"
git push origin v1.0.1
```

## Helper Scripts

```bash
# Create feature branch
./scripts/git/create-feature-branch.sh <name>

# Create hotfix branch
./scripts/git/create-hotfix-branch.sh <name>

# Finish feature (tests, push, ready for PR)
./scripts/git/finish-feature.sh

# Daily sync with develop
./scripts/git/daily-sync.sh

# Clean up merged branches
./scripts/git/cleanup-branches.sh

# Setup commit template (run once)
./scripts/git/setup-commit-template.sh
```

## Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types
- `feat` - New feature
- `fix` - Bug fix
- `docs` - Documentation
- `style` - Formatting
- `refactor` - Code refactoring
- `test` - Tests
- `chore` - Maintenance

### Examples
```bash
git commit -m "feat(auth): add OAuth authentication"
git commit -m "fix(db): resolve connection pool leak"
git commit -m "docs(api): update endpoint docs"
git commit -m "refactor(parser): simplify email parsing"
git commit -m "test(classifier): add unit tests"
git commit -m "chore(deps): update dependencies"
```

## Common Scenarios

### I made changes on the wrong branch

```bash
# Stash changes
git stash

# Switch to correct branch
git checkout correct-branch

# Apply changes
git stash pop
```

### I need to update my feature branch from develop

```bash
# Option 1: Use helper script
./scripts/git/daily-sync.sh

# Option 2: Manual merge
git checkout develop
git pull origin develop
git checkout feature/my-feature
git merge develop

# Option 3: Rebase (cleaner history)
git checkout feature/my-feature
git rebase develop
```

### I want to combine multiple commits

```bash
# Interactive rebase
git rebase -i HEAD~3         # Last 3 commits

# In editor, change 'pick' to 'squash' for commits to combine
# Save and close, then edit commit message
```

### I accidentally committed sensitive data

```bash
# If not pushed yet
git reset --soft HEAD~1
# Remove sensitive data
git add .
git commit -m "proper commit"

# If already pushed - CONTACT TEAM IMMEDIATELY
# Will need to rewrite history and force push
```

### I need to cherry-pick a commit

```bash
# Get commit hash from another branch
git log feature/other-branch

# Apply specific commit to current branch
git cherry-pick <commit-hash>
```

## Useful Aliases (Optional)

Add to `~/.gitconfig`:

```ini
[alias]
  st = status
  co = checkout
  br = branch
  ci = commit
  cm = commit -m
  ca = commit --amend
  df = diff
  lg = log --graph --oneline --decorate --all
  last = log -1 HEAD
  unstage = restore --staged
```

## Branch Status Quick Check

```bash
# Check if branch is up to date
git fetch origin
git status

# Compare with remote
git diff origin/develop
git log origin/develop..HEAD    # Commits ahead
git log HEAD..origin/develop    # Commits behind
```

## Emergency Commands ⚠️

**Use with caution - These can lose work**

```bash
# Discard ALL local changes
git reset --hard HEAD

# Restore file to last commit
git restore path/to/file

# Delete untracked files
git clean -n                 # Dry run (preview)
git clean -f                 # Delete files
git clean -fd                # Delete files and directories

# Force push (only for your feature branches)
git push --force origin feature/my-feature
```

## Getting Help

```bash
# Command help
git help <command>
git <command> --help

# Quick help
git <command> -h

# Examples
git help commit
git rebase --help
git status -h
```

## Additional Resources

- [Full Branching Strategy](../../Docs/Git_strategy_branch_documentation_history/01_branching_strategy.md)
- [Helper Scripts README](./README.md)
- [GitHub Setup Guide](../../Docs/Git_strategy_branch_documentation_history/GITHUB_SETUP.md)

---

**Tip**: Bookmark this file for quick reference during development!
