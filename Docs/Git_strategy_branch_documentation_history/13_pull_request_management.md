# Pull Request Management

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

Process for creating, reviewing, and merging pull requests ensuring code quality and collaboration.

## PR Creation

### Before Creating PR

- [ ] Feature complete and tested
- [ ] All tests passing
- [ ] Code quality checks pass
- [ ] Documentation updated
- [ ] No sensitive data

### PR Template

```markdown
## Description
Brief description of changes

## Type
- [ ] Feature
- [ ] Bugfix
- [ ] Hotfix
- [ ] Refactor
- [ ] Documentation

## Changes
- Change 1
- Change 2

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests pass
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guide
- [ ] Self-review completed
- [ ] Comments added for complex code
- [ ] Documentation updated
- [ ] No new warnings
```

### PR Commands

```bash
# Create PR (GitHub CLI)
gh pr create --title "feat: add feature X" --body "PR description"

# Or via web interface
# Push branch, then create PR on GitHub
```

## PR Review Process

### Reviewer Checklist
- [ ] Code quality
- [ ] Tests adequate
- [ ] Documentation updated
- [ ] No security issues
- [ ] Performance considered

### Review Feedback
- Be constructive
- Suggest improvements
- Approve when ready

## PR Merge

### Merge Requirements
- [ ] At least 1 approval
- [ ] All CI checks pass
- [ ] No conflicts
- [ ] Tests passing

### Merge Strategies
- **Squash and Merge**: For feature branches (clean history)
- **Merge Commit**: For important features (preserve context)
- **Rebase and Merge**: For linear history (use carefully)

---

**Next**: [Merging Strategies](./14_merging_strategies.md)
