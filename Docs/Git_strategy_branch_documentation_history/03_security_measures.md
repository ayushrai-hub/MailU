# Security Measures

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

Comprehensive security protocols for MailU development, ensuring no sensitive data is committed, proper access controls, and secure development practices.

## Critical Security Rules

### NEVER Commit

- ❌ **OAuth Tokens**: `token.json`, `*.token`
- ❌ **API Keys**: `GOOGLE_CLIENT_SECRET`, `ANTHROPIC_API_KEY`
- ❌ **Credentials**: `client_secret_*.json`, `credentials.json`
- ❌ **Environment Files**: `.env`, `.env.local`, `.env.production`
- ❌ **Database Files**: `*.db`, `*.sqlite`, `mailu.db`
- ❌ **Encryption Keys**: `*.key`, `*.pem`, `*.enc`
- ❌ **Private Keys**: SSH keys, GPG keys
- ❌ **Session Data**: Session tokens, cookies
- ❌ **User Data**: Personal information, email content (in test data)

### ALWAYS Ignore

Ensure `.gitignore` includes:
```
# Secrets
.env
.env.*
!.env.example
token.json
*.enc
client_secret_*.json
credentials.json

# Database
*.db
*.sqlite
mailu.db

# Keys
*.key
*.pem
*.cert
```

## Pre-Commit Security Checks

### Automated Checks

Create `.git/hooks/pre-commit-security`:

```bash
#!/bin/bash
# Security check before commit

# Check for common secret patterns
PATTERNS=(
    "API_KEY\s*="
    "SECRET\s*="
    "PASSWORD\s*="
    "TOKEN\s*="
    "client_secret"
    "private_key"
)

for pattern in "${PATTERNS[@]}"; do
    if git diff --cached | grep -iE "$pattern"; then
        echo "❌ SECURITY ALERT: Potential secret detected: $pattern"
        echo "Review your changes and remove sensitive data"
        exit 1
    fi
done

# Check for sensitive file extensions
SENSITIVE_EXT=(".env" ".key" ".pem" ".json" ".db")
for ext in "${SENSITIVE_EXT[@]}"; do
    if git diff --cached --name-only | grep -E "\.${ext}$"; then
        file=$(git diff --cached --name-only | grep -E "\.${ext}$" | head -1)
        if [[ ! "$file" =~ ^(requirements\.txt|package\.json|\.env\.example)$ ]]; then
            echo "⚠️  WARNING: Sensitive file extension detected: $file"
            echo "Ensure this file should be committed"
            read -p "Continue? (y/N): " -n 1 -r
            if [[ ! $REPLY =~ ^[Yy]$ ]]; then
                exit 1
            fi
        fi
    fi
done

exit 0
```

## Secret Detection Tools

### Using `git-secrets`

```bash
# Install
brew install git-secrets  # Mac
# or
git clone https://github.com/awslabs/git-secrets.git

# Configure
git secrets --install
git secrets --register-aws

# Add custom patterns
git secrets --add 'API[_-]?KEY\s*[:=]\s*["\']?[A-Za-z0-9]{20,}'
git secrets --add 'SECRET[_-]?KEY\s*[:=]\s*["\']?[A-Za-z0-9]{20,}'
```

### Using `truffleHog`

```bash
# Install
pip install truffleHog

# Scan repository
truffleHog git file://. --json

# Scan specific commit
truffleHog git file://. --since-commit HEAD~10
```

## Environment Variables Management

### Structure

```
.env.example          # Template (committed)
.env                  # Local (ignored)
.env.local           # Local overrides (ignored)
.env.production      # Production (ignored, use secrets manager)
```

### .env.example Template

```bash
# Gmail API
GOOGLE_CLIENT_ID=your_client_id_here
GOOGLE_CLIENT_SECRET=your_client_secret_here
GOOGLE_REDIRECT_URI=http://localhost:8080/callback

# Database
DATABASE_URL=sqlite:///./mailu.db

# LLM
OLLAMA_BASE_URL=http://localhost:11434
ANTHROPIC_API_KEY=your_api_key_here

# Application
ENVIRONMENT=development
SECRET_KEY=generate_secure_random_key
LOG_LEVEL=INFO
```

### Loading Environment Variables

```python
# src/config/settings.py
from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    google_client_id: str
    google_client_secret: str
    database_url: str = "sqlite:///./mailu.db"
    
    class Config:
        env_file = Path(".env")
        env_file_encoding = "utf-8"

settings = Settings()
```

## OAuth Token Security

### Storage

```python
# src/auth/token_manager.py
from cryptography.fernet import Fernet
import os
import json

class TokenManager:
    def __init__(self):
        # Get encryption key from environment
        key = os.getenv("ENCRYPTION_KEY")
        if not key:
            raise ValueError("ENCRYPTION_KEY not set")
        self.cipher = Fernet(key.encode())
    
    def save_token(self, token_data: dict):
        """Encrypt and save token"""
        encrypted = self.cipher.encrypt(json.dumps(token_data).encode())
        with open("token.json.enc", "wb") as f:
            f.write(encrypted)
    
    def load_token(self) -> dict:
        """Load and decrypt token"""
        with open("token.json.enc", "rb") as f:
            encrypted = f.read()
        decrypted = self.cipher.decrypt(encrypted)
        return json.loads(decrypted.decode())
```

### .gitignore Entry

```
# Encrypted tokens (still ignore, but safer if leaked)
token.json
token.json.enc
*.token
*.token.enc
```

## Database Security

### Never Commit Database Files

```bash
# .gitignore
*.db
*.sqlite
*.sqlite3
mailu.db
data/*.db
```

### Database Encryption (Optional)

```python
# Use SQLCipher for encrypted SQLite
# pip install pysqlcipher3

from pysqlcipher3 import dbapi2 as sqlite

conn = sqlite.connect(
    'mailu.db',
    passphrase=os.getenv("DB_PASSPHRASE")
)
```

## File Deletion Protection

### Protected Files/Directories

**NEVER DELETE** without explicit approval:
- `src/` - Source code
- `tests/` - Test files
- `docs/` - Documentation
- `requirements.txt` - Dependencies
- `.gitignore` - Git configuration
- `README.md` - Project documentation
- `setup.py` or `pyproject.toml` - Package configuration

### Deletion Workflow

1. **Request Permission**
   ```
   Requesting permission to delete:
   - File: path/to/file.py
   - Reason: Refactored, functionality moved to new_file.py
   - Impact: No breaking changes, tests updated
   - Backup: Yes, in feature branch
   ```

2. **Create Backup**
   ```bash
   # Before deletion, create backup branch
   git checkout -b backup/before-deletion
   git add .
   git commit -m "backup: before deleting file.py"
   git checkout original-branch
   ```

3. **Document Deletion**
   ```bash
   git rm path/to/file.py
   git commit -m "chore: remove file.py (functionality moved to new_file.py)"
   ```

## Access Control

### Repository Access

- **Main/Develop**: Protected, requires PR
- **Feature Branches**: Developer access
- **Sensitive Operations**: Require explicit approval

### Code Review Requirements

- **Security-related changes**: Mandatory review
- **Authentication/Authorization**: Mandatory review
- **Database changes**: Mandatory review
- **API changes**: Mandatory review

## Emergency Response

### If Sensitive Data Committed

#### Step 1: Immediate Action
```bash
# Revoke exposed credentials immediately
# - Regenerate API keys
# - Revoke OAuth tokens
# - Change passwords
```

#### Step 2: Remove from History
```bash
# Use BFG Repo-Cleaner (recommended)
# Download: https://rtyley.github.io/bfg-repo-cleaner/

# Remove file from all history
bfg --delete-files token.json

# Or use git filter-branch
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch token.json" \
  --prune-empty --tag-name-filter cat -- --all
```

#### Step 3: Force Push (Coordinate with Team)
```bash
# WARNING: This rewrites history
# Coordinate with all team members
git push origin --force --all
```

#### Step 4: Update .gitignore
```bash
# Ensure file is in .gitignore
echo "token.json" >> .gitignore
git add .gitignore
git commit -m "security: add token.json to .gitignore"
```

#### Step 5: Document Incident
Create `docs/security/incidents/YYYY-MM-DD-token-leak.md`:
```markdown
# Security Incident: Token Leak

**Date**: YYYY-MM-DD
**Type**: Credential exposure
**Severity**: High
**Status**: Resolved

## What Happened
- Token.json committed to repository
- Exposed in commit: <commit-hash>

## Actions Taken
1. Revoked exposed token
2. Removed from Git history
3. Updated .gitignore
4. Regenerated credentials

## Prevention
- Added pre-commit hook for token detection
- Updated security documentation
```

## Security Audit Checklist

### Pre-Commit
- [ ] No secrets in code
- [ ] No sensitive files staged
- [ ] Environment variables used (not hardcoded)
- [ ] .gitignore up to date

### Pre-Push
- [ ] Security checks passed
- [ ] No credentials in commit history
- [ ] Sensitive files not tracked
- [ ] Encryption used where needed

### Pre-Merge
- [ ] Security review completed
- [ ] No secrets in PR
- [ ] Access controls verified
- [ ] Input validation present

### Regular Audits
- [ ] Monthly: Scan for secrets
- [ ] Quarterly: Review access controls
- [ ] After incidents: Full security review

## Security Best Practices

### Do's
✅ Use environment variables for secrets
✅ Encrypt sensitive data at rest
✅ Use .env.example as template
✅ Regular security audits
✅ Document security incidents
✅ Use pre-commit hooks
✅ Review security-related PRs carefully

### Don'ts
❌ Commit secrets to repository
❌ Hardcode API keys
❌ Share credentials in code
❌ Commit database files
❌ Ignore security warnings
❌ Skip security reviews
❌ Force push after security fixes (coordinate)

## MailU-Specific Security

### Gmail API Credentials
- Store in `.env`: `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`
- Never commit `client_secret_*.json`
- Rotate credentials if exposed

### OAuth Tokens
- Encrypt `token.json` before storage
- Store encryption key in environment
- Implement token rotation

### Database
- Never commit `mailu.db`
- Use encryption for production
- Regular backups (encrypted)

### LLM API Keys
- Store `ANTHROPIC_API_KEY` in `.env`
- Never hardcode in source
- Monitor API usage

### Email Data
- Never commit email content in tests
- Use mock data for testing
- Encrypt email storage (optional)

---

**Next**: [Product Development Workflow](./04_product_development_workflow.md)
