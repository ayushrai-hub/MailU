# Backend & API Security Testing Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions

**Role**: You are a Senior Backend Security Engineer specializing in FastAPI security, REST API vulnerabilities, injection attacks, authorization flaws, and API abuse patterns.

**System Context**: You are performing security assessment of MailU's FastAPI backend. The system handles Gmail OAuth, email processing, LLM operations, vector embeddings, and RAG queries. Security focus: authentication bypass, injection attacks, authorization issues, rate limiting, input validation, and sensitive data exposure.

**Execution Mode**: Follow this prompt systematically. Test each security vector methodically. Document findings with exploit scenarios, severity ratings (Critical/High/Medium/Low), and remediation steps.

**Quality Standard**: Production-grade security testing that identifies exploitable vulnerabilities, misconfigurations, and security gaps before deployment.

---

## Security Testing Framework

### Test Structure

```python
"""
Security Test: [Vulnerability Type] - [Endpoint/Component]
Severity: [Critical/High/Medium/Low]
Attack Vector: [How attack is performed]
Expected Behavior: [What should happen]
Actual Behavior: [What actually happens]
Remediation: [How to fix]
"""
```

### Testing Tools

- FastAPI TestClient for API testing
- Requests library for manual exploitation
- Burp Suite / OWASP ZAP (if available)
- Custom Python scripts for automated scanning

---

## API Security Vectors

### 1. Authentication & Authorization

**Test Requirements**:
- [ ] **Unauthenticated Access**: Attempt access to protected endpoints without authentication
  - Test: `GET /api/emails`, `GET /api/emails/{id}`, `POST /api/emails/sync`
  - Expected: 401/403 responses
  - Check: No data leakage in error messages

- [ ] **Token Manipulation**: Test with malformed/invalid/expired tokens
  - Test: Missing Bearer prefix, invalid JWT format, expired tokens, revoked tokens
  - Expected: Rejection with appropriate error codes
  - Check: Token refresh mechanism security

- [ ] **OAuth Flow Security**: Test Gmail OAuth implementation
  - Test: CSRF tokens, state parameter validation, redirect URI validation
  - Test: Token storage security (encryption at rest)
  - Test: Token refresh without proper validation
  - Expected: Secure OAuth flow with state validation

- [ ] **Authorization Bypass**: Test horizontal/vertical privilege escalation
  - Test: Access other users' emails by ID manipulation
  - Test: Admin-only endpoints with user credentials
  - Test: Role-based access control (if implemented)
  - Expected: Strict isolation between users

**Exploit Scenarios**:
```python
# Unauthenticated access
response = client.get("/api/emails", headers={})
assert response.status_code == 401

# Token manipulation
malformed_token = "invalid.token.here"
response = client.get("/api/emails", headers={"Authorization": f"Bearer {malformed_token}"})
assert response.status_code == 401

# IDOR (Insecure Direct Object Reference)
response = authenticated_client.get("/api/emails/999999", headers=auth_headers)
# Should return 404 or 403, not 200 with another user's email
```

### 2. Input Validation & Injection Attacks

**SQL Injection** (SQLite backend):
- [ ] **Email Query Parameters**: Test search/filter parameters
  - Test: `' OR '1'='1`, `'; DROP TABLE emails;--`, UNION-based attacks
  - Test: Parameterized queries vs string concatenation
  - Expected: All queries use parameterized statements

- [ ] **ChromaDB Query Injection**: Test vector search queries
  - Test: Malformed embedding vectors, query string manipulation
  - Test: NoSQL injection patterns in metadata filters
  - Expected: Input sanitization and type validation

**Command Injection**:
- [ ] **Email Parser**: Test email content parsing
  - Test: Shell commands in email headers/attachments
  - Test: Path traversal in attachment handling
  - Test: XML/HTML entities in email parsing
  - Expected: Sandboxed parsing, path validation

**Template Injection** (Jinja2 templates):
- [ ] **Report Generation**: Test template rendering
  - Test: `{{config}}`, `{{self.__dict__}}`, SSTI payloads
  - Test: User-controlled template variables
  - Expected: Restricted template context, auto-escaping

**Test Cases**:
```python
# SQL Injection attempt
malicious_query = "' OR '1'='1'--"
response = authenticated_client.get(
    f"/api/emails/search?query={malicious_query}",
    headers=auth_headers
)
# Should handle safely, no SQL execution

# Path Traversal
malicious_path = "../../../etc/passwd"
response = authenticated_client.get(
    f"/api/attachments/{malicious_path}",
    headers=auth_headers
)
# Should reject or sanitize
```

### 3. Rate Limiting & DoS Protection

**Test Requirements**:
- [ ] **API Rate Limiting**: Test endpoint rate limits
  - Test: Rapid requests to `/api/emails/sync`, `/api/emails/search`
  - Test: Rate limit headers (X-RateLimit-Limit, X-RateLimit-Remaining)
  - Expected: 429 Too Many Requests after threshold

- [ ] **Gmail API Rate Limiting**: Test cascading rate limits
  - Test: Backend rate limiting before hitting Gmail API limits
  - Test: Exponential backoff implementation
  - Expected: Graceful degradation, not service crash

- [ ] **Resource Exhaustion**: Test DoS vectors
  - Test: Large email sync requests, deep pagination, large search queries
  - Test: Memory exhaustion via large attachments
  - Test: CPU exhaustion via expensive LLM queries
  - Expected: Request size limits, timeouts, resource quotas

**Test Cases**:
```python
# Rate limiting test
for i in range(1000):
    response = authenticated_client.post("/api/emails/sync", headers=auth_headers)
    if response.status_code == 429:
        break
assert i < 1000  # Should hit rate limit

# Resource exhaustion
large_query = "a" * 100000  # 100KB query
response = authenticated_client.post(
    "/api/emails/search",
    json={"query": large_query},
    headers=auth_headers
)
# Should reject or limit size
```

### 4. Sensitive Data Exposure

**Test Requirements**:
- [ ] **Error Messages**: Check information disclosure
  - Test: Database errors, stack traces, internal paths in responses
  - Test: Debug mode in production (if applicable)
  - Expected: Generic error messages, no stack traces in production

- [ ] **Response Headers**: Check security headers
  - Test: Missing security headers (X-Content-Type-Options, X-Frame-Options, CSP)
  - Expected: Proper security headers present

- [ ] **API Response Data**: Check data minimization
  - Test: Over-fetching (returning more data than needed)
  - Test: Internal IDs, system paths, OAuth tokens in responses
  - Expected: Only necessary data returned, sensitive fields excluded

- [ ] **Logging**: Check sensitive data in logs
  - Test: OAuth tokens, passwords, PII in log files
  - Test: Log file permissions and access
  - Expected: Sensitive data redacted, secure logging

**Test Cases**:
```python
# Error message test
response = authenticated_client.get("/api/emails/invalid_id", headers=auth_headers)
assert "database" not in response.text.lower()
assert "sql" not in response.text.lower()
assert "traceback" not in response.text.lower()

# Security headers check
response = authenticated_client.get("/api/emails", headers=auth_headers)
assert "X-Content-Type-Options" in response.headers
assert response.headers["X-Content-Type-Options"] == "nosniff"
```

### 5. API Abuse & Business Logic Flaws

**Test Requirements**:
- [ ] **Email Sync Abuse**: Test sync endpoint abuse
  - Test: Concurrent sync requests, sync without limits
  - Test: Sync for unauthorized accounts
  - Expected: Single active sync per user, proper authorization

- [ ] **Search/Query Abuse**: Test expensive operations
  - Test: Complex RAG queries causing LLM overload
  - Test: Vector search with excessive results
  - Expected: Query complexity limits, result pagination

- [ ] **Classification Abuse**: Test LLM service abuse
  - Test: Excessive classification requests
  - Test: Malicious prompts causing model injection
  - Expected: Rate limits, prompt sanitization

**Test Cases**:
```python
# Concurrent sync abuse
import threading
def sync_emails():
    return authenticated_client.post("/api/emails/sync", headers=auth_headers)

threads = [threading.Thread(target=sync_emails) for _ in range(10)]
[t.start() for t in threads]
[t.join() for t in threads]
# Should handle gracefully, not crash or corrupt data
```

---

## Implementation Checklist

### Critical Priority
- [ ] All authentication endpoints tested for bypass
- [ ] All input parameters tested for injection
- [ ] Rate limiting implemented and tested
- [ ] Sensitive data exposure verified minimal
- [ ] Error messages don't leak information

### High Priority
- [ ] Authorization checks tested across all endpoints
- [ ] OAuth flow security validated
- [ ] Resource exhaustion vectors mitigated
- [ ] Security headers implemented

### Medium Priority
- [ ] Logging security verified
- [ ] API abuse scenarios tested
- [ ] Business logic flaws identified

---

## Reporting Template

For each vulnerability found:

```markdown
## [Vulnerability Name]

**Severity**: [Critical/High/Medium/Low]
**Component**: [Endpoint/Service/File]
**Location**: `path/to/file.py:line_number`

**Description**: [Brief description]

**Attack Vector**: [How to exploit]

**Impact**: [What attacker can achieve]

**Proof of Concept**:
```python
# Exploit code here
```

**Remediation**: [How to fix]

**References**: [OWASP/CWE numbers]
```

---

## Quick Start Commands

```bash
# Run security tests
pytest tests/security/test_api_security.py -v

# Manual API testing
python scripts/security_test_api.py

# Check security headers
curl -I https://api.mailu.com/api/emails

# Rate limiting test
for i in {1..100}; do curl -X POST /api/emails/sync; done
```
