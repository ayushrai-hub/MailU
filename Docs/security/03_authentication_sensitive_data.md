# Authentication & Sensitive Data Security Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions

**Role**: You are a Senior Security Engineer specializing in OAuth 2.0 security, token management, credential storage, PII protection, and authentication protocol vulnerabilities.

**System Context**: You are performing security assessment of MailU's authentication system and sensitive data handling. The system uses Gmail OAuth 2.0, stores OAuth tokens, processes email content (PII), and handles API keys. Security focus: token theft, credential exposure, session hijacking, PII leakage, and authentication bypass.

**Execution Mode**: Follow this prompt systematically. Test each security vector methodically. Verify token storage security, OAuth flow security, credential management, and PII handling.

**Quality Standard**: Production-grade security testing that ensures authentication integrity and sensitive data protection against credential theft, token hijacking, and data exposure.

---

## Security Testing Framework

### Test Structure

```python
"""
Security Test: [Vulnerability Type] - [Component]
Severity: [Critical/High/Medium/Low]
Attack Vector: [How attack is performed]
Remediation: [How to fix]
"""
```

### Testing Tools

- OAuth 2.0 testing tools
- Token analysis tools
- Environment variable scanners
- Credential scanning tools

---

## OAuth 2.0 Security Vectors

### 1. OAuth Flow Security

**Test Requirements**:
- [ ] **Authorization Code Flow**: Verify secure implementation
  - Test: State parameter validation (CSRF protection)
  - Test: Authorization code single-use validation
  - Test: Redirect URI validation (exact match)
  - Expected: All OAuth security best practices followed

- [ ] **State Parameter**: Test CSRF protection
  - Test: Missing state parameter acceptance
  - Test: State parameter reuse after consumption
  - Test: State parameter tampering
  - Expected: State required, validated, single-use, cryptographically random

- [ ] **Redirect URI Validation**: Test redirect URI security
  - Test: Open redirect vulnerabilities
  - Test: Redirect URI mismatch attacks
  - Test: Wildcard redirect URIs
  - Expected: Exact redirect URI matching, whitelist validation

**Vulnerable Patterns** (MUST FIX):
```python
# VULNERABLE - No state validation
def oauth_callback(code):
    token = exchange_code_for_token(code)
    return token

# SECURE - State validation
def oauth_callback(code, state):
    if not validate_state(state):
        raise SecurityError("Invalid state")
    token = exchange_code_for_token(code)
    return token
```

**Test Cases**:
```python
# Test state parameter validation
response = client.get("/api/auth/callback", params={
    "code": "valid_code",
    "state": None  # Missing state
})
assert response.status_code == 400  # Should reject

# Test redirect URI manipulation
malicious_redirect = "https://attacker.com/callback"
response = client.get("/api/auth/login", params={
    "redirect_uri": malicious_redirect
})
# Should validate against whitelist
```

### 2. Token Storage Security

**Test Requirements**:
- [ ] **Token Encryption**: Verify tokens encrypted at rest
  - Test: OAuth tokens in database/files
  - Test: Encryption algorithm (AES-256 recommended)
  - Test: Encryption key security and rotation
  - Expected: All tokens encrypted, keys secured

- [ ] **Token File Security**: Test token.json security
  - Test: File permissions (should be 600)
  - Test: File location (not in public directories)
  - Test: Token file in .gitignore
  - Expected: Secure file storage

- [ ] **Token In-Memory Security**: Test runtime token security
  - Test: Tokens not logged or printed
  - Test: Token cleanup after use
  - Test: Secure memory handling
  - Expected: Minimal token exposure in memory

**Test Cases**:
```python
import os
import stat

# Check token file permissions
token_file = "token.json"
if os.path.exists(token_file):
    file_stat = os.stat(token_file)
    file_mode = stat.filemode(file_stat.st_mode)
    assert file_mode == "-rw-------"  # 600 permissions

# Check token encryption
from src.auth.gmail_oauth import GmailOAuth
oauth = GmailOAuth()
token = oauth.load_token()

# Token should be encrypted in storage
with open("token.json", "r") as f:
    raw_token = f.read()
    # Should not contain plaintext access_token
    assert "access_token" not in raw_token or is_encrypted(raw_token)
```

### 3. Token Refresh Security

**Test Requirements**:
- [ ] **Refresh Token Security**: Test refresh token handling
  - Test: Refresh token rotation
  - Test: Refresh token single-use validation
  - Test: Refresh token expiration handling
  - Expected: Secure refresh token management

- [ ] **Token Expiration**: Test token expiration handling
  - Test: Automatic token refresh on expiration
  - Test: Graceful handling of expired tokens
  - Test: Token expiration validation
  - Expected: Proper expiration handling

- [ ] **Token Revocation**: Test token revocation
  - Test: Revoke token endpoint security
  - Test: Revoked token acceptance
  - Expected: Proper revocation handling

**Test Cases**:
```python
# Test token refresh
from src.auth.gmail_oauth import GmailOAuth
oauth = GmailOAuth()

# Expire token manually and test refresh
expired_token = {"access_token": "expired", "expires_at": 0}
oauth.save_token(expired_token)

# Should automatically refresh
new_token = oauth.get_valid_token()
assert new_token != expired_token

# Test refresh token rotation
old_refresh = oauth.refresh_token
new_token = oauth.refresh_access_token()
# Refresh token should rotate (if implemented)
```

### 4. Session Management

**Test Requirements**: Session ID generation (cryptographically random), timeout configuration, fixation attacks, session data encryption, storage location security

---

## Credential & Secret Management

### 1. Environment Variables Security

**Test Requirements**:
- [ ] **Secret Exposure**: Scan for exposed secrets
  - Test: API keys in code files
  - Test: Secrets in version control history
  - Test: Secrets in log files
  - Expected: Zero secrets in code/logs

- [ ] **Environment File Security**: Test .env file security
  - Test: .env file permissions (should be 600)
  - Test: .env in .gitignore
  - Test: .env.example without real secrets
  - Expected: Secure environment variable management

**Test Cases**:
```python
import os, re
code_files = ["src/**/*.py"]
secret_patterns = [r"api[_-]?key\s*=\s*['\"][\w-]{20,}", r"secret\s*=\s*['\"][\w-]{20,}", r"password\s*=\s*['\"][\w-]{10,}"]
for file in code_files:
    content = open(file).read()
    for pattern in secret_patterns:
        assert len(re.findall(pattern, content, re.IGNORECASE)) == 0  # No hardcoded secrets
if os.path.exists(".env"): assert oct(os.stat(".env").st_mode)[-3:] == "600"
```

### 2. API Key Security

**Test Requirements**: Gmail API credentials (not in code, stored securely, rotation capability), LLM API keys (encrypted in storage, rotation, scope limitations)

**Test Cases**:
```python
from src.config import settings
assert settings.gmail_client_id.startswith("env:")
assert ".env" in open(".gitignore").read() and "token.json" in open(".gitignore").read()
```

---

## PII & Sensitive Data Protection

### 1. Email Content Security

**Test Requirements**:
- [ ] **PII in Email Content**: Test PII handling
  - Test: Email addresses, phone numbers, SSNs in emails
  - Test: PII in database storage (encryption)
  - Test: PII in logs (redaction)
  - Expected: PII identified, encrypted, redacted in logs

- [ ] **Email Content Encryption**: Test email storage encryption
  - Test: Email body encryption at rest
  - Test: Email attachment encryption
  - Expected: Sensitive email content encrypted

**Test Cases**:
```python
from src.utils.pii_detector import detect_pii
test_email = "Contact me at john.doe@example.com or 555-123-4567. My SSN is 123-45-6789."
pii_found = detect_pii(test_email)
assert "email" in pii_found and "phone" in pii_found and "ssn" in pii_found
log_content = capture_log_output()
assert "@example.com" not in log_content and "***-***-****" in log_content  # PII redacted
```

### 2. Data Minimization & Access Controls

**Test Requirements**:
- [ ] **Data Collection**: Test minimal data collection (only necessary fields, no unnecessary PII)
- [ ] **Data Retention**: Test data retention policies (old email deletion, account removal cleanup)
- [ ] **Access Logging**: Test access logging (sensitive data access logged, log tampering prevention)
- [ ] **Data Export Security**: Test export file encryption and access controls

---

## Authentication Bypass Testing

### 1. Token Manipulation

**Test Requirements**:
- [ ] **JWT Token Security**: Test JWT token handling (if used)
  - Test: Algorithm confusion attacks
  - Test: Signature validation
  - Test: Token expiration validation
  - Expected: Secure JWT implementation

- [ ] **Token Replay**: Test token replay attacks
  - Test: Expired token acceptance
  - Test: Token reuse after logout
  - Expected: Proper token validation

**Test Cases**:
```python
# Test expired token rejection
expired_token = create_token(expires_in=-3600)  # Expired 1 hour ago
response = client.get("/api/emails", headers={
    "Authorization": f"Bearer {expired_token}"
})
assert response.status_code == 401

# Test token tampering
token = get_valid_token()
tampered_token = token[:-5] + "XXXXX"  # Tamper signature
response = client.get("/api/emails", headers={
    "Authorization": f"Bearer {tampered_token}"
})
assert response.status_code == 401
```

### 2. Authentication Logic Flaws

**Test Requirements**:
- [ ] **MFA Security**: Test MFA bypass attempts and code validation (if implemented)
- [ ] **Account Lockout**: Test brute force protection and account lockout mechanism

---

## Implementation Checklist

**Critical**: OAuth state validated | Redirect URI validation | Tokens encrypted at rest | Token file 600 | No secrets in code/logs
**High**: Token refresh security | PII detection/encryption | Environment variables secured | Session management secure
**Medium**: Access logging | Data retention policies | Account lockout mechanism

---

## Reporting Template

**Severity**: [Critical/High/Medium/Low] | **Component**: [OAuth/Auth/Storage] | **Location**: `path/to/file.py:line_number`
**Attack Vector**: [How to exploit] | **Impact**: [Business impact] | **Remediation**: [How to fix]

---

## Quick Start Commands

```bash
git log --all --full-history --source -- "*secret*" "*key*" "*password*"  # Check exposed secrets
ls -l token.json && stat token.json  # Check token permissions
grep -r "api_key\|secret\|password" --include="*.py" src/  # Scan for hardcoded secrets
python scripts/test_oauth_security.py && pytest tests/security/test_authentication.py -v
```
