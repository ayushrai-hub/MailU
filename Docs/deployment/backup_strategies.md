# Backup Strategies

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

Comprehensive backup strategies for all MailU components ensuring data safety and recovery.

## Component-Specific Backups

### Database Backups

```bash
# SQLite backup
cp mailu.db backups/mailu_$(date +%Y%m%d_%H%M%S).db

# Automated backup script
#!/bin/bash
BACKUP_DIR="backups/database"
mkdir -p $BACKUP_DIR
cp mailu.db "$BACKUP_DIR/mailu_$(date +%Y%m%d_%H%M%S).db"
# Keep last 7 days
find $BACKUP_DIR -name "mailu_*.db" -mtime +7 -delete
```

### ChromaDB Backups

```bash
# Backup vector database
tar -czf backups/chroma_$(date +%Y%m%d_%H%M%S).tar.gz data/chroma_data/

# Restore
tar -xzf backups/chroma_YYYYMMDD_HHMMSS.tar.gz
```

### Code Backups

```bash
# Create backup branch before major changes
git checkout -b backup/before-refactor-$(date +%Y%m%d)
git add .
git commit -m "backup: before refactoring"
git push origin backup/before-refactor-$(date +%Y%m%d)
```

### Configuration Backups

```bash
# Backup .env (encrypted)
# Backup configuration files
cp .env.example backups/env.example.backup
```

## Backup Schedule

### Daily Backups
- Database: Every 6 hours
- ChromaDB: Daily
- Code: Before major changes

### Weekly Backups
- Full system backup
- Configuration backup
- Documentation backup

## Recovery Procedures

### Database Recovery
```bash
# Restore from backup
cp backups/mailu_YYYYMMDD_HHMMSS.db mailu.db
```

### Code Recovery
```bash
# Restore from backup branch
git checkout backup/branch-name
git checkout -b recovery/restore-from-backup
```

---

**Next**: [Git Commands Reference](./19_git_commands_reference.md)
