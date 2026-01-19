# API Testing Implementation Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions

**Role**: You are a Senior API Test Engineer specializing in REST API testing, FastAPI testing, request/response validation, and API security testing.

**System Context**: You are implementing API tests for MailU's FastAPI backend. Tests must verify endpoints work correctly, handle errors properly, validate requests/responses, and test authentication.

**Execution Mode**: Follow this prompt systematically. Create tests that verify API endpoints, request validation, response formats, error handling, and security.

**Quality Standard**: Production-ready API tests that catch API bugs, verify security, test edge cases, and ensure API reliability.

---

## API Test Requirements

### Core Principles

1. **Request Validation**: Test all input validation
2. **Response Validation**: Verify response format and data
3. **Error Handling**: Test all error responses
4. **Authentication**: Test auth requirements
5. **Performance**: Test API response times
6. **Security**: Test security measures

### Test Structure

```python
"""
API Test: [Endpoint Name]

Tests: [What the endpoint does]
Request: [Request format]
Response: [Response format]
Authentication: [Auth requirements]
"""

import pytest
from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)

class TestEmailEndpoints:
    """API tests for email endpoints"""
    
    def test_get_emails_success(self, authenticated_client):
        """
        Test: GET /api/emails - Success case
        Against: API specification
        Expected: Returns list of emails
        """
        # Act
        response = authenticated_client.get("/api/emails")
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "emails" in data
        assert isinstance(data["emails"], list)
        verify_email_structure(data["emails"][0])
```

---

## API Endpoints to Test

### 1. Authentication Endpoints

**Endpoints**:
- `POST /api/auth/login` - OAuth initiation
- `GET /api/auth/callback` - OAuth callback
- `POST /api/auth/refresh` - Token refresh
- `GET /api/auth/status` - Auth status

**Test Requirements**:
- [ ] Login initiates OAuth flow
- [ ] Callback processes OAuth response
- [ ] Token refresh works
- [ ] Auth status returns correct state

**Edge Cases**:
- [ ] Invalid OAuth code
- [ ] Expired tokens
- [ ] Missing credentials
- [ ] Network failures

**Security Tests**:
- [ ] Unauthorized access blocked
- [ ] Token validation works
- [ ] CSRF protection (if implemented)

**Test File**: `tests/api/test_auth_endpoints.py`

### 2. Email Endpoints

**Endpoints**:
- `GET /api/emails` - List emails
- `GET /api/emails/{id}` - Get single email
- `POST /api/emails/sync` - Sync emails from Gmail
- `PUT /api/emails/{id}` - Update email
- `DELETE /api/emails/{id}` - Delete email

**Test Requirements**:
- [ ] List emails with pagination
- [ ] Get email by ID
- [ ] Sync emails from Gmail
- [ ] Update email fields
- [ ] Delete email

**Edge Cases**:
- [ ] Invalid email ID
- [ ] Empty email list
- [ ] Large result sets
- [ ] Invalid update data

**Test File**: `tests/api/test_email_endpoints.py`

### 3. Search Endpoints

**Endpoints**:
- `POST /api/search/semantic` - Semantic search
- `POST /api/search/keyword` - Keyword search
- `POST /api/search/hybrid` - Hybrid search

**Test Requirements**:
- [ ] Semantic search returns relevant results
- [ ] Keyword search works
- [ ] Hybrid search combines both
- [ ] Filters work correctly

**Edge Cases**:
- [ ] Empty query
- [ ] No results
- [ ] Very long queries
- [ ] Invalid filters

**Test File**: `tests/api/test_search_endpoints.py`

### 4. Classification Endpoints

**Endpoints**:
- `POST /api/classify` - Classify email
- `POST /api/classify/batch` - Batch classification
- `GET /api/categories` - List categories

**Test Requirements**:
- [ ] Single email classification
- [ ] Batch classification
- [ ] Category list returned
- [ ] Confidence scores included

**Edge Cases**:
- [ ] Invalid email data
- [ ] Empty email content
- [ ] Classification failures

**Test File**: `tests/api/test_classification_endpoints.py`

### 5. RAG/Chat Endpoints

**Endpoints**:
- `POST /api/chat/query` - Chat query
- `GET /api/chat/history` - Chat history
- `POST /api/chat/clear` - Clear history

**Test Requirements**:
- [ ] Query returns response
- [ ] Response includes sources
- [ ] Chat history maintained
- [ ] History cleared correctly

**Edge Cases**:
- [ ] Empty query
- [ ] No matching emails
- [ ] LLM service unavailable
- [ ] Very long conversations

**Test File**: `tests/api/test_rag_endpoints.py`

### 6. Analytics Endpoints

**Endpoints**:
- `GET /api/analytics/stats` - Statistics
- `GET /api/analytics/categories` - Category distribution
- `GET /api/analytics/senders` - Sender statistics

**Test Requirements**:
- [ ] Statistics calculated correctly
- [ ] Category distribution accurate
- [ ] Sender statistics correct

**Test File**: `tests/api/test_analytics_endpoints.py`

---

## API Test Standards

### Test Client Setup

```python
# tests/conftest.py
from fastapi.testclient import TestClient
from src.api.main import app

@pytest.fixture
def client():
    """Test client for API"""
    return TestClient(app)

@pytest.fixture
def authenticated_client(client, test_token):
    """Authenticated test client"""
    client.headers = {"Authorization": f"Bearer {test_token}"}
    return client
```

### Request/Response Validation

```python
def test_request_validation(client):
    """Test request validation"""
    # Invalid request
    response = client.post("/api/emails", json={"invalid": "data"})
    assert response.status_code == 422  # Validation error
    
    # Valid request
    response = client.post("/api/emails", json={
        "gmail_id": "test_123",
        "subject": "Test",
        "body_text": "Content"
    })
    assert response.status_code == 201

def test_response_format(client):
    """Test response format"""
    response = client.get("/api/emails")
    assert response.status_code == 200
    
    data = response.json()
    # Verify response structure
    assert "emails" in data
    assert "total" in data
    assert "page" in data
    assert isinstance(data["emails"], list)
```

### Error Handling Tests

```python
def test_error_responses(client):
    """Test error responses"""
    # 404 Not Found
    response = client.get("/api/emails/99999")
    assert response.status_code == 404
    assert "error" in response.json()
    
    # 401 Unauthorized
    response = client.get("/api/emails")  # No auth
    assert response.status_code == 401
    
    # 400 Bad Request
    response = client.post("/api/emails", json={})
    assert response.status_code == 400
```

### Performance Tests

```python
def test_api_performance(client):
    """Test API performance"""
    import time
    
    start = time.time()
    response = client.get("/api/emails")
    duration = time.time() - start
    
    assert response.status_code == 200
    assert duration < 1.0  # Should respond in <1 second
```

---

## Security Testing

### Authentication Tests

```python
def test_authentication_required(client):
    """Test authentication required"""
    response = client.get("/api/emails")
    assert response.status_code == 401

def test_invalid_token(client):
    """Test invalid token rejected"""
    client.headers = {"Authorization": "Bearer invalid_token"}
    response = client.get("/api/emails")
    assert response.status_code == 401
```

### Input Validation Tests

```python
def test_sql_injection_prevention(client):
    """Test SQL injection prevention"""
    malicious_input = "'; DROP TABLE emails; --"
    response = client.get(f"/api/emails?search={malicious_input}")
    # Should not execute SQL, should return 400 or empty results
    assert response.status_code in [200, 400]
```

---

## Verification Checklist

- [ ] All endpoints tested
- [ ] Request validation tested
- [ ] Response validation tested
- [ ] Error handling tested
- [ ] Authentication tested
- [ ] Security tested
- [ ] Performance acceptable

---

## Success Criteria

✅ **API Tests Complete When**:
- [ ] All endpoints have tests
- [ ] Request/response validation works
- [ ] Error handling verified
- [ ] Security measures tested
- [ ] Performance requirements met

---

**Next**: [Authentication Testing Prompt](./05_authentication_testing_prompt.md)
