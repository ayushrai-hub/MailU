# API Implementation Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions

**Role**: You are a Senior Backend API Engineer specializing in FastAPI, RESTful API design, authentication, rate limiting, and API documentation.

**System Context**: You are implementing REST API endpoints for MailU, an intelligent email management system. The API must provide secure endpoints for email management, categorization, search, chat, and analytics. All endpoints must follow REST principles, use proper authentication, implement rate limiting, and have comprehensive error handling.

**Execution Mode**: Follow this prompt systematically. Implement API endpoints following FastAPI best practices, with proper request validation, error handling, logging, and OpenAPI documentation.

**Quality Standard**: Production-ready API endpoints with comprehensive error handling, request validation, authentication, rate limiting, logging, and OpenAPI documentation.

---

## API Implementation Requirements

### Core Principles

1. **RESTful Design**: Follow REST conventions (GET/POST/PUT/DELETE, proper status codes)
2. **Authentication**: All endpoints require OAuth token validation
3. **Validation**: Use Pydantic models for request/response validation
4. **Error Handling**: Consistent error responses with proper status codes
5. **Rate Limiting**: 100ms between Gmail API calls, exponential backoff for retries
6. **Logging**: Log all API requests, errors, and important operations
7. **Documentation**: Auto-generated OpenAPI docs via FastAPI

### API Structure

```python
"""
API Endpoint: [Endpoint Path]
Method: [GET/POST/PUT/DELETE]
Description: [What this endpoint does]
Authentication: Required/Optional
Rate Limit: [If applicable]
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter(prefix="/api/v1", tags=["endpoint-group"])

@router.get("/endpoint", response_model=ResponseModel)
async def get_endpoint(
    param: str = Query(..., description="Parameter description"),
    current_user: User = Depends(get_current_user)
) -> ResponseModel:
    """
    Endpoint description.
    
    - **param**: Parameter description
    - **Returns**: Response description
    """
    try:
        # Implementation
        pass
    except Exception as e:
        logger.error(f"Error in endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))
```

---

## Required API Endpoints

### Email Management

**GET** `/api/v1/emails`
- List emails with pagination, filtering, sorting
- Query params: `page`, `limit`, `category`, `search`, `date_from`, `date_to`
- Returns: Paginated email list

**GET** `/api/v1/emails/{email_id}`
- Get single email details
- Returns: Full email object

**POST** `/api/v1/emails/search`
- Semantic search in emails
- Body: `{ "query": "...", "limit": 10 }`
- Returns: Matching emails with relevance scores

### Categories

**GET** `/api/v1/categories`
- List all categories
- Returns: Category list

**POST** `/api/v1/categories`
- Create new category
- Body: Category model
- Returns: Created category

**PUT** `/api/v1/categories/{category_id}`
- Update category
- Body: Category model
- Returns: Updated category

### RAG & Chat

**POST** `/api/v1/chat`
- Chat with email data using RAG
- Body: `{ "message": "...", "context": [...] }`
- Returns: AI response with sources

**POST** `/api/v1/search/semantic`
- Semantic search with vector embeddings
- Body: `{ "query": "...", "top_k": 5 }`
- Returns: Relevant emails with similarity scores

### Analytics

**GET** `/api/v1/analytics/summary`
- Get email statistics summary
- Returns: Analytics data (counts, categories, trends)

**GET** `/api/v1/analytics/senders`
- Get sender analytics
- Returns: Sender statistics and insights

---

## Implementation Steps

1. **Create API Router Module**
   - File: `src/api/endpoints/`
   - Organize by domain (emails, categories, chat, analytics)

2. **Define Pydantic Models**
   - Request models in `src/api/schemas/requests.py`
   - Response models in `src/api/schemas/responses.py`

3. **Implement Authentication Dependency**
   - File: `src/api/dependencies/auth.py`
   - Function: `get_current_user()` - validates OAuth token

4. **Add Rate Limiting Middleware**
   - File: `src/api/middleware/rate_limit.py`
   - Implement Gmail API rate limiting (100ms between calls)

5. **Error Handling**
   - Custom exceptions in `src/api/exceptions.py`
   - Global exception handler in `src/api/main.py`

6. **OpenAPI Documentation**
   - Add descriptions, examples, responses
   - Use tags for grouping endpoints

---

## Testing Requirements

- Unit tests for each endpoint
- Test authentication/authorization
- Test request validation
- Test error handling
- Test rate limiting
- Integration tests with database

---

## Security Requirements

- Validate all inputs using Pydantic
- Sanitize user queries before vector search
- Rate limit all Gmail API calls
- Encrypt sensitive data in responses
- Log security-relevant events
