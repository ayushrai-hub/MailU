# Database Security Testing Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions

**Role**: You are a Senior Database Security Engineer specializing in SQLite security, ChromaDB vector database security, data encryption, access controls, and database vulnerability assessment.

**System Context**: You are performing security assessment of MailU's database layer. The system uses SQLite for metadata storage and ChromaDB for vector embeddings. Security focus: SQL injection, unauthorized data access, encryption at rest/transit, backup security, and database file permissions.

**Execution Mode**: Follow this prompt systematically. Test each security vector methodically. Verify database configurations, query security, access controls, and data protection mechanisms.

**Quality Standard**: Production-grade database security testing that ensures data confidentiality, integrity, and availability against common database attack vectors.

---

## Security Testing Framework

### Test Structure

```python
"""
Database Security Test: [Vulnerability Type] - [Component]
Database: [SQLite/ChromaDB]
Severity: [Critical/High/Medium/Low]
Attack Vector: [How attack is performed]
Remediation: [How to fix]
"""
```

### Testing Tools

- SQLite3 CLI for manual testing
- Python sqlite3 module for automated tests
- ChromaDB Python client for vector DB testing
- Database file analysis tools

---

## SQLite Security Vectors

### 1. SQL Injection Prevention

**Test Requirements**:
- [ ] **Parameterized Queries**: Verify all queries use parameterization
  - Test: Search functions, filter operations, email retrieval
  - Test: User input in WHERE clauses, ORDER BY, LIMIT
  - Expected: 100% parameterized queries, no string concatenation

- [ ] **Raw SQL Queries**: Find and test any raw SQL
  - Test: `.execute()` vs `.execute()` with parameters
  - Test: String formatting in SQL (`.format()`, `%s`, f-strings)
  - Expected: Zero raw SQL queries with user input

**Vulnerable Pattern** (MUST FIX):
```python
# VULNERABLE
query = f"SELECT * FROM emails WHERE subject = '{user_input}'"
cursor.execute(query)

# SECURE
cursor.execute("SELECT * FROM emails WHERE subject = ?", (user_input,))
```

**Test Cases**:
```python
# SQL Injection attempt in search
malicious_input = "' OR '1'='1'--"
emails = email_service.search_emails(malicious_input)
# Should return empty or safe results, not all emails

# UNION-based injection
malicious_input = "' UNION SELECT * FROM users--"
result = email_service.get_email_by_id(malicious_input)
# Should fail safely
```

### 2. Database File Security

**Test Requirements**:
- [ ] **File Permissions**: Check database file permissions
  - Test: `ls -l emails.db`, `stat emails.db`
  - Expected: 600 (rw-------) or 640 with proper group ownership
  - Test: Database file not in web-accessible directories

- [ ] **Database Location**: Verify secure storage location
  - Test: Database path validation, path traversal prevention
  - Test: Database not in public directories or version control
  - Expected: Secure, private directory with restricted access

- [ ] **Backup Security**: Test backup file security
  - Test: Backup file permissions, backup encryption
  - Test: Backup location security
  - Expected: Encrypted backups, secure storage

**Test Cases**:
```python
import os
import stat

# Check file permissions
db_path = "data/emails.db"
file_stat = os.stat(db_path)
file_mode = stat.filemode(file_stat.st_mode)
# Should be -rw------- or -rw-r-----

# Check backup security
backup_path = "backups/emails.db.backup"
if os.path.exists(backup_path):
    assert os.stat(backup_path).st_mode & 0o077 == 0  # No world/group write
```

### 3. Access Control & Authorization

**Test Requirements**:
- [ ] **Row-Level Security**: Test user data isolation
  - Test: User A cannot access User B's emails via direct queries
  - Test: User ID validation in all queries
  - Expected: All queries filtered by authenticated user ID

- [ ] **Database Connection Security**: Test connection handling
  - Test: Connection pooling security, connection string exposure
  - Test: Database credentials in code/config files
  - Expected: No hardcoded credentials, secure connection strings

- [ ] **Privilege Separation**: Test database user privileges
  - Test: Application uses least privilege principle
  - Expected: Read/write only, no DROP/ALTER privileges if possible

**Test Cases**:
```python
# Test user isolation
user_a_id = 1
user_b_id = 2

# User A should only see their emails
emails_a = db.query(Email).filter(Email.user_id == user_a_id).all()
emails_b = db.query(Email).filter(Email.user_id == user_b_id).all()

# Attempt cross-user access
malicious_query = db.query(Email).filter(Email.user_id == user_b_id).all()
# Should be blocked by application logic if user is user_a
```

### 4. Data Encryption

**Test Requirements**:
- [ ] **Encryption at Rest**: Check database encryption
  - Test: SQLite encryption (SQLCipher) if implemented
  - Test: OAuth token encryption in database
  - Test: Sensitive email content encryption
  - Expected: Sensitive fields encrypted, encryption keys secured

- [ ] **Encryption in Transit**: Test connection encryption
  - Test: Database connections over secure channels
  - Test: Backup transfer encryption
  - Expected: All connections encrypted (if applicable)

**Test Cases**:
```python
# Check if sensitive fields are encrypted
from src.models.email_models import Email
email = db.query(Email).first()

# OAuth tokens should be encrypted
if hasattr(email, 'oauth_token'):
    assert email.oauth_token != raw_token_value  # Should be encrypted/hashed

# Check encryption key security
import os
encryption_key = os.getenv("ENCRYPTION_KEY")
assert encryption_key is not None
assert len(encryption_key) >= 32  # Adequate key length
```

### 5. Data Integrity & Validation

**Test Requirements**:
- [ ] **Input Validation**: Test data validation before database write
  - Test: SQL injection in all input fields
  - Test: XSS payloads in stored email content
  - Test: Large payloads causing buffer overflows
  - Expected: Validation before database insertion

- [ ] **Schema Validation**: Test database schema constraints
  - Test: NOT NULL constraints, foreign key constraints
  - Test: Data type validation, length limits
  - Expected: Proper schema constraints enforced

- [ ] **Transaction Security**: Test transaction handling
  - Test: Race conditions, transaction rollback on errors
  - Test: Atomic operations for multi-step processes
  - Expected: Proper transaction management, no partial writes

**Test Cases**:
```python
# Test input validation
malicious_email_content = "<script>alert('XSS')</script>"
malicious_subject = "'; DROP TABLE emails;--"

try:
    email_service.create_email(
        subject=malicious_subject,
        content=malicious_email_content
    )
except ValidationError:
    pass  # Should validate and reject

# Check schema constraints
try:
    db.session.add(Email(subject=None))  # Should fail NOT NULL
    db.session.commit()
except IntegrityError:
    db.session.rollback()  # Should rollback
```

---

## ChromaDB Security Vectors

### 1. Vector Database Injection

**Test Requirements**:
- [ ] **Query Injection**: Test vector query security
  - Test: Malformed embedding vectors, injection in metadata filters
  - Test: NoSQL injection patterns in ChromaDB queries
  - Expected: Input validation and sanitization

- [ ] **Metadata Security**: Test metadata field security
  - Test: SQL injection in metadata filters
  - Test: Script injection in metadata values
  - Expected: Metadata sanitization

**Test Cases**:
```python
# Test malicious embedding vector
malicious_vector = [float('inf')] * 384  # Invalid vector
try:
    results = chroma_service.query(
        query_embeddings=[malicious_vector],
        n_results=10
    )
except ValueError:
    pass  # Should validate vector format

# Test metadata injection
malicious_metadata = {"user_id": "'; DROP COLLECTION emails;--"}
results = chroma_service.query(
    query_embeddings=[valid_vector],
    where=malicious_metadata
)
# Should sanitize metadata
```

### 2. ChromaDB Access Control

**Test Requirements**:
- [ ] **Collection Isolation**: Test user data isolation
  - Test: User A cannot query User B's embeddings
  - Test: Collection naming and access control
  - Expected: Strict user-based collection isolation

- [ ] **ChromaDB Persistence Security**: Test storage security
  - Test: ChromaDB directory permissions
  - Test: Persistence path security
  - Expected: Secure storage, proper permissions

**Test Cases**:
```python
# Test collection isolation
user_a_collection = f"user_{user_a_id}_emails"
user_b_collection = f"user_{user_b_id}_emails"

# User A should not access User B's collection
try:
    results = chroma_client.get_collection(user_b_collection)
    # Should fail if user is user_a
except:
    pass  # Expected behavior
```

### 3. Embedding & Configuration Security

**Test Requirements**:
- [ ] **Embedding Validation**: Test embedding input security (malformed vectors, wrong dimensions)
- [ ] **SQLite Configuration**: Check pragma settings (`PRAGMA foreign_keys = ON`, `PRAGMA journal_mode`)
- [ ] **Migration Security**: Test migration scripts (no hardcoded credentials, rollback safety)

**Test Cases**:
```python
# Check pragma settings
cursor.execute("PRAGMA foreign_keys")
assert cursor.fetchone()[0] == 1  # Foreign keys enabled

# Test embedding validation
malicious_vector = [float('inf')] * 384
try:
    chroma_service.query(query_embeddings=[malicious_vector])
except ValueError:
    pass  # Should validate vector format
```

---

## Implementation Checklist

**Critical**: All SQL queries parameterized | DB file permissions 600 | User data isolation | Sensitive data encrypted | Input validation
**High**: DB file location secured | Backup encryption | Connection security | ChromaDB access control
**Medium**: Transaction security | Schema constraints | Migration security

---

## Reporting Template

**Severity**: [Critical/High/Medium/Low] | **Database**: [SQLite/ChromaDB] | **Component**: [Table/Collection]
**Attack Vector**: [How to exploit] | **Impact**: [Business impact] | **Remediation**: [How to fix]

---

## Quick Start Commands

```bash
ls -l data/emails.db && stat data/emails.db  # Check permissions
sqlite3 data/emails.db "SELECT * FROM emails WHERE subject = ''' OR '1'='1';"  # SQL injection test
sqlite3 data/emails.db ".schema"  # Check schema
pytest tests/security/test_database_security.py -v  # Run tests
```
