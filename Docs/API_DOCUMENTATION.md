# MailU API Documentation

## Overview

MailU provides a FastAPI-based REST API for accessing email intelligence features. The API is designed to be RESTful, secure, and well-documented.

## Base URL

```
Development: http://localhost:8080
Production: https://your-domain.com
```

## Authentication

All API endpoints require OAuth 2.0 authentication via Google Gmail API.

### Authentication Flow

1. **Initiate OAuth Flow**
   ```
   GET /auth/login
   ```
   Redirects user to Google OAuth consent screen.

2. **OAuth Callback**
   ```
   GET /auth/callback?code={authorization_code}
   ```
   Exchanges authorization code for access token.

3. **Using API**
   Include OAuth token in Authorization header:
   ```
   Authorization: Bearer {access_token}
   ```

## API Endpoints

### Health Check

#### GET /health
Check API health status.

**Response**:
```json
{
  "status": "healthy",
  "timestamp": "2025-01-17T12:00:00Z",
  "version": "1.0.0"
}
```

### Email Endpoints

#### GET /api/v1/emails
Retrieve list of emails with pagination and filtering.

**Query Parameters**:
- `page` (int, optional): Page number (default: 1)
- `page_size` (int, optional): Items per page (default: 20, max: 100)
- `category` (str, optional): Filter by category
- `sender` (str, optional): Filter by sender email
- `start_date` (str, optional): Start date (ISO 8601 format)
- `end_date` (str, optional): End date (ISO 8601 format)
- `search` (str, optional): Search query

**Response**:
```json
{
  "emails": [
    {
      "id": 1,
      "gmail_id": "abc123",
      "subject": "Meeting Tomorrow",
      "sender": "john@example.com",
      "recipient": "you@example.com",
      "date": "2025-01-17T10:00:00Z",
      "category": "work",
      "thread_id": "thread_123",
      "body_preview": "Let's meet tomorrow at 2pm..."
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 100,
    "total_pages": 5
  }
}
```

#### GET /api/v1/emails/{email_id}
Get email details by ID.

**Path Parameters**:
- `email_id` (int): Email database ID

**Response**:
```json
{
  "id": 1,
  "gmail_id": "abc123",
  "subject": "Meeting Tomorrow",
  "sender": "john@example.com",
  "recipient": "you@example.com",
  "date": "2025-01-17T10:00:00Z",
  "category": "work",
  "thread_id": "thread_123",
  "body": "Full email body text...",
  "attachments": []
}
```

### Search Endpoints

#### POST /api/v1/search
Perform semantic search on emails.

**Request Body**:
```json
{
  "query": "meeting schedule",
  "limit": 10,
  "category": "work"
}
```

**Response**:
```json
{
  "results": [
    {
      "email": {
        "id": 1,
        "subject": "Meeting Tomorrow",
        "sender": "john@example.com",
        "date": "2025-01-17T10:00:00Z"
      },
      "score": 0.95,
      "snippet": "Let's meet tomorrow at 2pm..."
    }
  ],
  "total": 1
}
```

#### POST /api/v1/search/smart
Advanced smart search with multiple filters.

**Request Body**:
```json
{
  "query": "urgent tasks",
  "filters": {
    "category": "work",
    "sender": "boss@example.com",
    "date_range": {
      "start": "2025-01-01",
      "end": "2025-01-31"
    }
  },
  "limit": 20
}
```

### Category Endpoints

#### GET /api/v1/categories
List all email categories.

**Response**:
```json
{
  "categories": [
    {
      "name": "work",
      "count": 500,
      "description": "Work-related emails"
    },
    {
      "name": "personal",
      "count": 300,
      "description": "Personal emails"
    }
  ]
}
```

#### GET /api/v1/categories/{category_name}
Get category details and statistics.

**Path Parameters**:
- `category_name` (str): Category name

**Response**:
```json
{
  "name": "work",
  "count": 500,
  "description": "Work-related emails",
  "statistics": {
    "avg_response_time": 3600,
    "top_senders": [
      {"sender": "boss@example.com", "count": 50}
    ]
  }
}
```

### Chat/RAG Endpoints

#### POST /api/v1/chat
Ask questions about emails using RAG.

**Request Body**:
```json
{
  "question": "What are my pending action items?",
  "context_limit": 5,
  "include_emails": true
}
```

**Response**:
```json
{
  "answer": "Based on your emails, you have 3 pending action items...",
  "sources": [
    {
      "email_id": 1,
      "subject": "Action Required",
      "relevance_score": 0.92
    }
  ],
  "timestamp": "2025-01-17T12:00:00Z"
}
```

### Analytics Endpoints

#### GET /api/v1/analytics/summary
Get email analytics summary.

**Query Parameters**:
- `start_date` (str, optional): Start date
- `end_date` (str, optional): End date

**Response**:
```json
{
  "total_emails": 1000,
  "by_category": {
    "work": 500,
    "personal": 300,
    "spam": 200
  },
  "by_sender": [
    {"sender": "boss@example.com", "count": 50}
  ],
  "date_range": {
    "start": "2025-01-01",
    "end": "2025-01-31"
  }
}
```

#### GET /api/v1/analytics/trends
Get email volume trends over time.

**Query Parameters**:
- `period` (str, optional): Period (daily, weekly, monthly, default: daily)
- `start_date` (str, optional): Start date
- `end_date` (str, optional): End date

**Response**:
```json
{
  "trends": [
    {
      "date": "2025-01-17",
      "count": 25,
      "by_category": {
        "work": 15,
        "personal": 10
      }
    }
  ]
}
```

## Error Responses

### Standard Error Format

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": {}
  }
}
```

### Error Codes

- `400 Bad Request`: Invalid request parameters
- `401 Unauthorized`: Authentication required or invalid
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `429 Too Many Requests`: Rate limit exceeded
- `500 Internal Server Error`: Server error
- `503 Service Unavailable`: Service temporarily unavailable

### Example Error Response

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid email ID format",
    "details": {
      "field": "email_id",
      "value": "invalid",
      "expected": "integer"
    }
  }
}
```

## Rate Limiting

API requests are rate-limited to prevent abuse:

- **Standard**: 100 requests per minute
- **Search**: 20 requests per minute
- **Chat**: 10 requests per minute

Rate limit headers are included in responses:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1642420800
```

## Pagination

List endpoints support pagination via query parameters:

- `page`: Page number (starts at 1)
- `page_size`: Items per page (max 100)

Pagination metadata is included in responses.

## Filtering

Many endpoints support filtering via query parameters:

- **Exact match**: `?category=work`
- **Range**: `?start_date=2025-01-01&end_date=2025-01-31`
- **Search**: `?search=meeting`

## Sorting

List endpoints support sorting via `sort` parameter:

- `?sort=date` (ascending)
- `?sort=-date` (descending)

## Data Formats

### Dates
All dates are in ISO 8601 format: `YYYY-MM-DDTHH:MM:SSZ`

### Timezones
All times are in UTC.

## Examples

### Python Example

```python
import requests

# Base URL
base_url = "http://localhost:8080"
headers = {
    "Authorization": "Bearer YOUR_ACCESS_TOKEN"
}

# Get emails
response = requests.get(
    f"{base_url}/api/v1/emails",
    headers=headers,
    params={"page": 1, "page_size": 20}
)
emails = response.json()

# Semantic search
response = requests.post(
    f"{base_url}/api/v1/search",
    headers=headers,
    json={
        "query": "meeting schedule",
        "limit": 10
    }
)
results = response.json()

# RAG chat
response = requests.post(
    f"{base_url}/api/v1/chat",
    headers=headers,
    json={
        "question": "What are my pending action items?",
        "context_limit": 5
    }
)
answer = response.json()
```

### cURL Example

```bash
# Get emails
curl -X GET "http://localhost:8080/api/v1/emails?page=1&page_size=20" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# Semantic search
curl -X POST "http://localhost:8080/api/v1/search" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "meeting schedule", "limit": 10}'

# RAG chat
curl -X POST "http://localhost:8080/api/v1/chat" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"question": "What are my pending action items?"}'
```

## OpenAPI/Swagger Documentation

Interactive API documentation is available at:
- **Swagger UI**: `http://localhost:8080/docs`
- **ReDoc**: `http://localhost:8080/redoc`
- **OpenAPI JSON**: `http://localhost:8080/openapi.json`

## Versioning

API versioning is done via URL path:
- Current version: `/api/v1/`
- Future versions: `/api/v2/`, `/api/v3/`, etc.

## Support

For API support and issues:
- Documentation: See `Docs/` directory
- Issues: Create an issue in the repository
- Email: (See project README)

---

**Last Updated**: January 17, 2025
**API Version**: 1.0.0
