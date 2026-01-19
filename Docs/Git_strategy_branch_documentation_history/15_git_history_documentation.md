# Git History Documentation

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

Maintaining clear, meaningful Git history for MailU project.

## Commit Message Format

### Format
```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `style`: Formatting
- `refactor`: Code refactoring
- `test`: Tests
- `chore`: Maintenance

### Examples
```
feat(auth): implement Gmail OAuth authentication

Add OAuth 2.0 flow for Gmail API access.
Includes token refresh and secure storage.

Closes #123
```

## Changelog Maintenance

### CHANGELOG.md Format
```markdown
# Changelog

## [1.0.0] - 2024-01-01
### Added
- Gmail API integration
- Email categorization

### Changed
- Improved search performance

### Fixed
- OAuth token refresh issue
```

---

**Next**: [AI Code Quality](./16_ai_code_quality.md)
