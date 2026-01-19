# Frontend Security Testing Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions

**Role**: You are a Senior Frontend Security Engineer specializing in Streamlit security, XSS prevention, CSRF protection, client-side security, and web application vulnerability assessment.

**System Context**: You are performing security assessment of MailU's Streamlit frontend. The system displays email content, handles user inputs, interacts with FastAPI backend, and processes sensitive data. Security focus: XSS attacks, CSRF, clickjacking, insecure data handling, and client-side security flaws.

**Execution Mode**: Follow this prompt systematically. Test each security vector methodically. Verify input sanitization, output encoding, secure communication, and client-side protection mechanisms.

**Quality Standard**: Production-grade frontend security testing that ensures protection against common web vulnerabilities, data leakage, and client-side attacks.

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

- Browser DevTools for manual testing
- OWASP ZAP / Burp Suite for automated scanning
- Custom Streamlit testing scripts
- XSS payload collections

---

## XSS (Cross-Site Scripting) Prevention

### 1. Stored XSS Testing

**Test Requirements**:
- [ ] **Email Content Rendering**: Test email body/header display
  - Test: Script tags in email content
  - Test: Event handlers in email HTML
  - Test: JavaScript URLs in email links
  - Expected: All user content properly escaped/encoded

- [ ] **User Input Fields**: Test all input fields
  - Test: Search queries, filter inputs, form fields
  - Test: XSS payloads in all inputs
  - Expected: Input sanitization and output encoding

**XSS Payloads to Test**:
```javascript
// Basic XSS
<script>alert('XSS')</script>
<img src=x onerror=alert('XSS')>
<svg onload=alert('XSS')>

// Event handlers
<body onload=alert('XSS')>
<input onfocus=alert('XSS') autofocus>

// JavaScript URLs
javascript:alert('XSS')
<a href="javascript:alert('XSS')">Click</a>

// Encoded payloads
&#60;script&#62;alert('XSS')&#60;/script&#62;
%3Cscript%3Ealert('XSS')%3C/script%3E
```

**Test Cases**:
```python
# Test email content XSS
xss_payload = "<script>alert('XSS')</script>"
malicious_email = create_email(content=xss_payload)

# Render email in Streamlit
email_display = render_email(malicious_email)
assert "<script>" not in email_display
assert "&lt;script&gt;" in email_display  # Should be HTML encoded

# Test search input XSS
xss_search = "<img src=x onerror=alert('XSS')>"
response = streamlit_app.search_emails(xss_search)
# Should sanitize input, no script execution
```

### 2. Reflected XSS Testing

**Test Requirements**:
- [ ] **URL Parameters**: Test reflected parameters
  - Test: Query parameters, path parameters
  - Test: Error messages reflecting user input
  - Expected: All reflected content properly encoded

- [ ] **Error Messages**: Test error message security
  - Test: User input in error messages
  - Test: Stack traces in error pages
  - Expected: Generic error messages, no input reflection

**Test Cases**:
```python
# Test reflected XSS in URL
xss_param = "<script>alert('XSS')</script>"
url = f"/search?query={xss_param}"
response = client.get(url)

# Check response doesn't execute script
assert "<script>" not in response.text
# Or if reflected, should be encoded
assert "&lt;script&gt;" in response.text
```

### 3. DOM-based XSS Testing

**Test Requirements**:
- [ ] **Client-Side Scripting**: Test DOM manipulation
  - Test: JavaScript using user input
  - Test: InnerHTML usage with user data
  - Test: Document.write with user input
  - Expected: Safe DOM manipulation, no innerHTML with user data

---

## CSRF (Cross-Site Request Forgery) Protection

**Test Requirements**:
- [ ] **State-Changing Operations**: Test CSRF protection
  - Test: Email sync, email deletion, settings update
  - Test: CSRF token implementation
  - Test: SameSite cookie attribute
  - Expected: CSRF tokens on state-changing requests

**Test Cases**:
```python
# Test CSRF protection
# Request without CSRF token
response = client.post("/api/emails/sync", json={})
assert response.status_code == 403  # Should reject

# Request with invalid CSRF token
response = client.post(
    "/api/emails/sync",
    json={},
    headers={"X-CSRF-Token": "invalid_token"}
)
assert response.status_code == 403

# Valid CSRF token should work
csrf_token = get_csrf_token()
response = client.post(
    "/api/emails/sync",
    json={},
    headers={"X-CSRF-Token": csrf_token}
)
assert response.status_code == 200
```

---

## Clickjacking Protection

**Test Requirements**:
- [ ] **X-Frame-Options Header**: Test frame embedding protection
  - Test: X-Frame-Options header presence
  - Test: DENY or SAMEORIGIN setting
  - Expected: Proper X-Frame-Options header

- [ ] **Content Security Policy**: Test CSP frame-ancestors
  - Test: CSP frame-ancestors directive
  - Expected: Restrictive CSP

**Test Cases**:
```python
# Test X-Frame-Options header
response = client.get("/")
assert "X-Frame-Options" in response.headers
assert response.headers["X-Frame-Options"] in ["DENY", "SAMEORIGIN"]

# Test in iframe (manual test)
# Create HTML file:
# <iframe src="https://mailu.com"></iframe>
# Should be blocked or require user interaction
```

---

## Secure Communication

### 1. HTTPS Enforcement

**Test Requirements**:
- [ ] **HTTPS Redirect**: Test HTTP to HTTPS redirect
  - Test: HTTP requests redirect to HTTPS
  - Test: HSTS header presence
  - Expected: All traffic over HTTPS

- [ ] **Mixed Content**: Test mixed content prevention
  - Test: HTTP resources on HTTPS pages
  - Expected: All resources over HTTPS

**Test Cases**:
```python
# Test HTTPS redirect
response = client.get("http://mailu.com", allow_redirects=False)
assert response.status_code == 301 or response.status_code == 308
assert response.headers["Location"].startswith("https://")

# Test HSTS header
response = client.get("https://mailu.com")
assert "Strict-Transport-Security" in response.headers
```

### 2. Security Headers

**Test Requirements**:
- [ ] **Security Headers**: Verify all security headers
  - Test: X-Content-Type-Options: nosniff
  - Test: X-XSS-Protection (legacy, but check)
  - Test: Content-Security-Policy
  - Test: Referrer-Policy
  - Expected: Comprehensive security headers

**Required Headers**:
```
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'
Referrer-Policy: strict-origin-when-cross-origin
Strict-Transport-Security: max-age=31536000; includeSubDomains
```

**Test Cases**:
```python
# Test security headers
response = client.get("/")
headers = response.headers

assert headers["X-Content-Type-Options"] == "nosniff"
assert "X-Frame-Options" in headers
assert "Content-Security-Policy" in headers
assert "Referrer-Policy" in headers
```

---

## Input Validation & Sanitization

### 1. Client-Side Validation

**Test Requirements**:
- [ ] **Input Length Limits**: Test input size validation
  - Test: Extremely long inputs causing DoS
  - Test: Input length limits enforced
  - Expected: Reasonable input limits

- [ ] **Input Type Validation**: Test type checking
  - Test: Email format validation
  - Test: Numeric input validation
  - Test: Date format validation
  - Expected: Proper input type validation

**Test Cases**:
```python
large_input = "A" * 1000000  # 1MB input
assert client.post("/api/search", json={"query": large_input}).status_code == 400
invalid_emails = ["notanemail", "@example.com", "user@", "user @example.com"]
for email in invalid_emails:
    assert client.post("/api/emails", json={"to": email}).status_code == 400
```

### 2. Output Encoding

**Test Requirements**: HTML encoding (user content in HTML context, attribute encoding), JavaScript encoding (user data in JS context)

**Test Cases**:
```python
user_input = "<script>alert('XSS')</script>"
assert html_escape(user_input) == "&lt;script&gt;alert('XSS')&lt;/script&gt;"
user_input = '" onmouseover="alert(\'XSS\')'
encoded = attribute_escape(user_input)
assert '"' not in encoded or "&quot;" in encoded
```

---

## Session & Cookie Security

### 1. Cookie Security

**Test Requirements**: Secure flag (HTTPS only), HttpOnly flag (JS inaccessible), SameSite attribute (CSRF protection)

**Test Cases**:
```python
cookies = client.get("/").cookies
for cookie in cookies:
    assert cookie.secure == True and cookie.has_nonstandard_attr('HttpOnly')
    assert 'SameSite' in cookie._rest or cookie.has_nonstandard_attr('SameSite')
```

### 2. Session Management & Data Exposure

**Test Requirements**:
- [ ] **Session Security**: Test session timeout and fixation attacks (session ID rotation on login)
- [ ] **Client-Side Secrets**: Check for exposed secrets (API keys, tokens in code, credentials in comments)
- [ ] **Information Disclosure**: Test error messages (no stack traces), debug mode (disabled in production)
- [ ] **Streamlit Security**: Test widget security, session state isolation, CORS settings

**Test Cases**:
```python
# Scan for exposed secrets in frontend
import re
frontend_files = ["ui/**/*.py", "streamlit_app.py"]
secret_patterns = [r"api[_-]?key\s*=\s*['\"][\w-]{20,}", r"token\s*=\s*['\"][\w-]{20,}"]
for file in frontend_files:
    with open(file) as f:
        for pattern in secret_patterns:
            assert len(re.findall(pattern, f.read(), re.IGNORECASE)) == 0
```

---

## Implementation Checklist

**Critical**: HTML encoding | XSS prevention | CSRF protection | Security headers | HTTPS enforcement
**High**: Cookie security flags | Input validation | Session security | No secrets in client code
**Medium**: Clickjacking protection | Error message security | Content Security Policy

---

## Reporting Template

**Severity**: [Critical/High/Medium/Low] | **Component**: [Streamlit/API/Frontend] | **Location**: `path/to/file.py:line_number`
**Attack Vector**: [How to exploit] | **Impact**: [Business impact] | **Remediation**: [How to fix]

---

## Quick Start Commands

```bash
python scripts/test_xss.py  # Test XSS
curl -I https://mailu.com | grep -i "x-\|content-security"  # Check security headers
pytest tests/security/test_frontend_security.py -v  # Run tests
grep -r "api_key\|secret\|password" --include="*.py" ui/ streamlit_app.py  # Scan secrets
```
