# API Documentation

## Overview

MailU API provides endpoints for email management, authentication, and AI-powered email intelligence features.

## Base URL

**Development**: `http://localhost:8080`  
**Production**: `https://api.mailu.example.com`

## Authentication

MailU uses OAuth 2.0 with Google for authentication. All API requests require valid OAuth tokens.

### OAuth Flow

1. **Start Authentication**: `GET /`
   - Redirects to Google consent screen
   
2. **Callback Handler**: `GET /callback`
   - Handles OAuth callback from Google
   - Saves encrypted token to `token.json`

### Token Management

Tokens are encrypted and stored securely. Use `src.auth.token_encryption` for token operations.

## Endpoints

### Health Check

**GET** `/health`

Returns server health status.

**Response**:
```json
{
  "status": "healthy",
  "service": "MailU OAuth Server"
}
```

### OAuth Authentication

**GET** `/`

Initiates OAuth flow. Redirects user to Google consent screen.

**GET** `/callback?code={code}&scope={scope}`

Handles OAuth callback. Automatically saves encrypted token.

## Error Responses

All errors follow this format:

```json
{
  "error": "Error message",
  "status_code": 400
}
```

## Rate Limiting

- Gmail API: 100ms between requests
- Exponential backoff for retries
- Batch requests when possible

## Future API Endpoints

### Email Management

- `GET /api/v1/emails` - List emails
- `GET /api/v1/emails/{id}` - Get email details
- `POST /api/v1/emails/search` - Search emails
- `GET /api/v1/emails/statistics` - Get email statistics

### Categories

- `GET /api/v1/categories` - List categories
- `POST /api/v1/categories` - Create category
- `PUT /api/v1/categories/{id}` - Update category

### RAG & Chat

- `POST /api/v1/chat` - Chat with email data
- `POST /api/v1/search/semantic` - Semantic search

## Development

### Running the API Server

```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8080
```

### Testing

```bash
pytest tests/unit/test_api.py
```

## Security Notes

- OAuth tokens are encrypted before storage
- All sensitive data uses environment variables
- HTTPS required in production
- Rate limiting prevents API quota exhaustion
