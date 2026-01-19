# Fallback Strategy

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

Recovery and rollback procedures for MailU when issues occur.

## Rollback Procedures

### Code Rollback
```bash
# Revert last commit
git revert HEAD

# Rollback to specific commit
git revert <commit-hash>

# Emergency rollback (if not pushed)
git reset --hard <good-commit-hash>
```

### Database Rollback
```bash
# Restore from backup
cp backups/mailu_YYYYMMDD_HHMMSS.db mailu.db
```

### Deployment Rollback
1. Identify last good version
2. Revert code changes
3. Restore database backup
4. Redeploy previous version

## Emergency Procedures

### Production Issue
1. **Assess**: Determine severity
2. **Rollback**: If critical, immediate rollback
3. **Fix**: Develop fix in hotfix branch
4. **Test**: Thorough testing
5. **Deploy**: Deploy fix

---

**Next**: [Merging Strategies](./14_merging_strategies.md)
