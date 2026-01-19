# Git Commands Reference

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Daily Commands

### Starting Work
```bash
# Update from develop
git checkout develop
git pull origin develop

# Create feature branch
git checkout -b feature/day-X-description
```

### During Development
```bash
# Check status
git status

# Stage changes
git add src/module/file.py
git add .  # All changes

# Commit
git commit -m "feat(module): implement feature"

# View changes
git diff
git diff --staged
```

### Pushing Code
```bash
# Push to remote
git push origin feature/branch-name

# Push with tracking
git push -u origin feature/branch-name
```

### Syncing
```bash
# Fetch latest
git fetch origin

# Merge develop into feature
git checkout feature/branch-name
git merge develop

# Rebase on develop
git rebase develop
```

## Branch Management

```bash
# List branches
git branch
git branch -a  # All branches

# Delete branch
git branch -d feature/old-branch
git push origin --delete feature/old-branch
```

## History & Logs

```bash
# View commits
git log
git log --oneline
git log --graph --oneline --all

# View file history
git log -- path/to/file.py
```

## Emergency Commands

```bash
# Undo last commit (keep changes)
git reset --soft HEAD~1

# Undo last commit (discard changes)
git reset --hard HEAD~1

# Revert commit
git revert <commit-hash>
```

---

**Complete Git Strategy Documentation Ready!**
