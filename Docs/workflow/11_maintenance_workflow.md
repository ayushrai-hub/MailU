# Maintenance Workflow

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

Ongoing maintenance procedures for MailU after initial development.

## Maintenance Tasks

### Regular Maintenance
- **Weekly**: Code cleanup, dependency updates
- **Monthly**: Security audits, performance reviews
- **Quarterly**: Major updates, feature planning

### Dependency Updates
```bash
# Check for updates
pip list --outdated

# Update requirements
pip install --upgrade package-name
pip freeze > requirements.txt
```

### Code Cleanup
- Remove unused code
- Update deprecated functions
- Improve documentation
- Refactor as needed

---

**Next**: [Fallback Strategy](./12_fallback_strategy.md)
