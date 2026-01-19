# Deployment Strategy

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

Deployment workflow for MailU ensuring safe, tested releases to production.

## Deployment Environments

### Development
- **Branch**: `develop`
- **Purpose**: Active development
- **Deploy**: Automatic on merge

### Staging
- **Branch**: `staging`
- **Purpose**: Pre-production testing
- **Deploy**: Manual after testing

### Production
- **Branch**: `main`
- **Purpose**: Live system
- **Deploy**: Manual after staging approval

## Deployment Process

### Pre-Deployment
- [ ] All tests passing
- [ ] Code review completed
- [ ] Security audit passed
- [ ] Documentation updated
- [ ] Backup created

### Deployment Steps
1. Merge to staging
2. Deploy to staging environment
3. Run smoke tests
4. User acceptance testing
5. Merge to main
6. Deploy to production
7. Monitor for issues

### Rollback Plan
- Keep previous version ready
- Database migration rollback scripts
- Quick revert procedure

---

**Next**: [Maintenance Workflow](./11_maintenance_workflow.md)
