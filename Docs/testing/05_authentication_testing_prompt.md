# Authentication Testing Implementation Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions

**Role**: You are a Senior Security Test Engineer specializing in authentication systems, OAuth 2.0, token management, and security vulnerability testing.

**System Context**: You are implementing authentication tests for MailU's Gmail OAuth integration. Tests must verify OAuth flow, token management, security measures, and edge cases brutally.

**Execution Mode**: Follow this prompt systematically. Create tests that verify authentication works correctly, tokens are managed securely, and all security measures are enforced.

**Quality Standard**: Production-ready authentication tests that catch security vulnerabilities, verify token handling, test OAuth flow, and ensure authentication reliability.

---

## Authentication Test Requirements

### Core Principles

1. **Security First**: Test all security measures
2. **Token Management**: Verify token storage, refresh, revocation
3. **OAuth Flow**: Test complete OAuth 2.0 flow
4. **Error Handling**: Test authentication failures
5. **Edge Cases**: Test all edge cases brutally

### Test Structure

```python
"""
Authentication Test: [Feature]

Tests: [What is tested]
Security: [Security measures verified]
Edge Cases: [Edge cases covered]
"""

import pytest
from src.auth.gmail_oauth import GmailOAuth
from unittest.mock import patch, MagicMock

class TestOAuthAuthentication:
    """Tests for OAuth authentication"""
    
    def test_oauth_flow_success(self):
        """
        Test: Complete OAuth flow
        Against: OAuth 2.0 specification
        Expected: Token obtained and stored securely
        """
        # Arrange
        oauth = GmailOAuth()
        
        # Act
        with patch('webbrowser.open') as mock_browser:
            credentials = oauth.authenticate()
        
        # Assert
        assert credentials is not None
        assert credentials.valid
        verify_token_stored_securely()
```

---

## Authentication Tests

### 1. OAuth Flow Tests

**Test Requirements**:
- [ ] OAuth flow initiation
- [ ] Authorization URL generation
- [ ] Callback processing
- [ ] Token exchange
- [ ] Token storage

**Edge Cases**:
- [ ] User cancels authorization
- [ ] Invalid authorization code
- [ ] Network failures during flow
- [ ] Expired authorization code
- [ ] Multiple concurrent flows

**Test File**: `tests/auth/test_oauth_flow.py`

### 2. Token Management Tests

**Test Requirements**:
- [ ] Token storage (encrypted)
- [ ] Token loading
- [ ] Token refresh
- [ ] Token expiration handling
- [ ] Token revocation

**Edge Cases**:
- [ ] Expired tokens
- [ ] Corrupted token file
- [ ] Missing token file
- [ ] Invalid token format
- [ ] Token refresh failures

**Test File**: `tests/auth/test_token_management.py`

### 3. Token Security Tests

**Test Requirements**:
- [ ] Tokens encrypted at rest
- [ ] Tokens not logged
- [ ] Tokens not in error messages
- [ ] Token rotation works
- [ ] Token revocation works

**Security Tests**:
- [ ] No tokens in logs
- [ ] No tokens in error messages
- [ ] Encryption key management
- [ ] Token file permissions

**Test File**: `tests/auth/test_token_security.py`

### 4. Credential Validation Tests

**Test Requirements**:
- [ ] Valid credentials accepted
- [ ] Invalid credentials rejected
- [ ] Missing credentials handled
- [ ] Corrupted credentials handled

**Edge Cases**:
- [ ] Invalid client_secret file
- [ ] Missing client_secret file
- [ ] Wrong credentials format
- [ ] Expired credentials

**Test File**: `tests/auth/test_credential_validation.py`

### 5. Error Handling Tests

**Test Requirements**:
- [ ] Network errors handled
- [ ] API errors handled
- [ ] User cancellation handled
- [ ] Timeout errors handled

**Edge Cases**:
- [ ] Gmail API unavailable
- [ ] Rate limit exceeded
- [ ] Invalid redirect URI
- [ ] Scope mismatches

**Test File**: `tests/auth/test_auth_error_handling.py`

### 6. Session Management Tests

**Test Requirements**:
- [ ] Session creation
- [ ] Session validation
- [ ] Session expiration
- [ ] Session cleanup

**Edge Cases**:
- [ ] Expired sessions
- [ ] Concurrent sessions
- [ ] Session hijacking prevention

**Test File**: `tests/auth/test_session_management.py`

---

## Security-Focused Tests

### Token Leakage Prevention

```python
def test_no_tokens_in_logs():
    """Test tokens never appear in logs"""
    import logging
    from io import StringIO
    
    log_capture = StringIO()
    handler = logging.StreamHandler(log_capture)
    logger = logging.getLogger('src.auth')
    logger.addHandler(handler)
    
    # Perform authentication
    oauth.authenticate()
    
    # Check logs
    log_output = log_capture.getvalue()
    assert "token" not in log_output.lower()
    assert "refresh_token" not in log_output.lower()
```

### Encryption Verification

```python
def test_tokens_encrypted():
    """Test tokens are encrypted at rest"""
    oauth.authenticate()
    
    # Read token file
    with open("token.json.enc", "rb") as f:
        encrypted_data = f.read()
    
    # Verify it's encrypted (not plain JSON)
    assert not encrypted_data.startswith(b'{')
    assert not encrypted_data.startswith(b'[')
    
    # Verify decryption works
    decrypted = oauth.load_token()
    assert decrypted is not None
```

---

## Verification Checklist

- [ ] OAuth flow tested completely
- [ ] Token management tested
- [ ] Security measures verified
- [ ] Error handling tested
- [ ] Edge cases covered
- [ ] No security vulnerabilities

---

## Success Criteria

✅ **Authentication Tests Complete When**:
- [ ] OAuth flow works correctly
- [ ] Token management secure
- [ ] Security measures enforced
- [ ] Error handling robust
- [ ] No security vulnerabilities

---

**Next**: [Frontend Testing Prompt](./06_frontend_testing_prompt.md)
