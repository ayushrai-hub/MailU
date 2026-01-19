# Merging Strategies

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

Strategies for merging code ensuring clean history and proper integration.

## Merge Types

### Merge Commit
- **Use**: Important features, preserve context
- **Command**: `git merge feature/branch`
- **History**: Shows merge point

### Squash and Merge
- **Use**: Feature branches (default)
- **Command**: `git merge --squash feature/branch`
- **History**: Single commit

### Rebase and Merge
- **Use**: Linear history (use carefully)
- **Command**: `git rebase develop` then merge
- **History**: Linear, no merge commits

## Conflict Resolution

### When Conflicts Occur
1. Stop current work
2. Fetch latest: `git fetch origin`
3. Merge or rebase: `git merge develop`
4. Resolve conflicts manually
5. Test after resolution
6. Continue development

### Conflict Resolution Best Practices
- Understand both changes
- Test after resolution
- Document resolution if complex

---

**Next**: [Git History Documentation](./15_git_history_documentation.md)
