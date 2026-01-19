# MailU System Architecture

## Overview

MailU is an AI-powered email intelligence system that extracts, categorizes, and provides intelligent search capabilities for Gmail accounts. The system uses local-first architecture with optional cloud LLM support for enhanced privacy.

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Interface                          │
│                        (Streamlit App)                          │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FastAPI Backend API                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐      │
│  │  Auth    │  │  Emails  │  │  Search  │  │   Chat   │      │
│  │ Endpoint │  │ Endpoint │  │ Endpoint │  │ Endpoint │      │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘      │
└────────────────────────────┬────────────────────────────────────┘
                             │
                ┌────────────┴────────────┐
                │                         │
                ▼                         ▼
┌──────────────────────────┐  ┌──────────────────────────┐
│    Gmail API Service     │  │   Core Services Layer    │
│  ┌────────────────────┐  │  │  ┌────────────────────┐  │
│  │  OAuth Auth        │  │  │  │  Email Parser      │  │
│  │  Email Extraction  │  │  │  │  Classification    │  │
│  │  Rate Limiting     │  │  │  │  Embedding Service │  │
│  └────────────────────┘  │  │  └────────────────────┘  │
└──────────────────────────┘  └──────────────────────────┘
                │                         │
                │                         ▼
                │              ┌──────────────────────────┐
                │              │   AI/ML Services         │
                │              │  ┌────────────────────┐  │
                │              │  │  Ollama (Local)    │  │
                │              │  │  Sentence Trans.   │  │
                │              │  │  RAG Pipeline      │  │
                │              │  └────────────────────┘  │
                │              └──────────────────────────┘
                │                         │
                └────────────┬────────────┘
                             │
                ┌────────────┴────────────┐
                ▼                         ▼
┌──────────────────────────┐  ┌──────────────────────────┐
│   SQLite Database        │  │   ChromaDB Vector DB     │
│  (Metadata Storage)      │  │   (Embeddings/Search)    │
│  ┌────────────────────┐  │  │  ┌────────────────────┐  │
│  │  Email Records     │  │  │  │  Email Embeddings  │  │
│  │  Categories        │  │  │  │  Metadata Index    │  │
│  │  Threads           │  │  │  │  Search Index      │  │
│  └────────────────────┘  │  │  └────────────────────┘  │
└──────────────────────────┘  └──────────────────────────┘
```

## Data Flow

### Email Extraction Flow

```
Gmail API → OAuth Auth → Gmail Service → Email Parser → 
Database Storage → Embedding Generation → Vector DB Storage
```

### Search Flow

```
User Query → Input Sanitization → Semantic Search (ChromaDB) → 
Result Retrieval → LLM Context Enhancement → Response Generation → User
```

### RAG Chat Flow

```
User Question → Query Embedding → Vector Similarity Search → 
Context Assembly → LLM Prompt → RAG Response → User
```

## Component Descriptions

### 1. Authentication Layer (`src/auth/`)
- **gmail_oauth.py**: Handles Google OAuth 2.0 flow
- **token_encryption.py**: Encrypts/decrypts OAuth tokens for security

### 2. Service Layer (`src/services/`)
- **gmail_service.py**: Gmail API integration with rate limiting and retry logic
- **email_sync_service.py**: Synchronizes emails from Gmail to local database
- **attachment_service.py**: Handles email attachments

### 3. Data Models (`src/models/`)
- **email_models.py**: SQLAlchemy ORM models for emails, threads, categories

### 4. Database Layer (`src/db/`)
- **database.py**: Database connection management and session handling
- **migrations/**: Database schema migrations

### 5. Parsing Layer (`src/parsers/`)
- **email_parser.py**: Parses raw email data into structured format

### 6. Classification Layer (`src/classification/`)
- **zero_shot_classifier.py**: Zero-shot email categorization
- **hybrid_classifier.py**: Combined rule-based and ML classification
- **rule_based_classifier.py**: Rule-based categorization

### 7. Embedding Layer (`src/embeddings/`)
- **embedding_service.py**: Generates embeddings using sentence-transformers
- **email_chunker.py**: Chunks emails for optimal embedding generation

### 8. Vector Database (`src/vector_db/`)
- ChromaDB integration for storing and querying embeddings

### 9. Search Layer (`src/search/`)
- **semantic_search.py**: Semantic search using vector similarity
- **smart_search.py**: Intelligent search with multiple strategies
- **advanced_filter.py**: Advanced filtering capabilities

### 10. RAG Layer (`src/rag/`)
- **rag_service.py**: RAG pipeline for intelligent question answering
- **prompt_templates.py**: LLM prompt templates
- **rag_optimizer.py**: Optimizes RAG queries

### 11. LLM Integration (`src/llm/`)
- **ollama_service.py**: Integration with Ollama for local LLM
- **system_prompts.py**: System prompts for LLM interactions
- **error_handling.py**: LLM error handling and retry logic

### 12. Reporting (`src/reports/`)
- **report_generator.py**: Generates email analytics and reports
- **export_service.py**: Exports data in various formats
- **action_item_extractor.py**: Extracts action items from emails

### 13. API Layer (`src/api/`)
- **endpoints/**: FastAPI route handlers
- **schemas/**: Pydantic models for request/response validation
- **middleware/**: Rate limiting, authentication middleware
- **dependencies/**: Dependency injection for database, auth

### 14. UI Layer (`app.py`, `src/ui/`)
- **app.py**: Streamlit main application
- **src/ui/**: UI components and visualization helpers

## Technology Stack

### Backend
- **Python 3.14**: Core language
- **FastAPI**: REST API framework
- **SQLAlchemy**: ORM for database operations
- **Pydantic**: Data validation

### Databases
- **SQLite**: Metadata storage (emails, categories, threads)
- **ChromaDB**: Vector database for embeddings

### AI/ML
- **sentence-transformers**: Embedding generation (all-MiniLM-L6-v2)
- **Ollama**: Local LLM inference (Llama 3.1)
- **transformers**: NLP model loading

### Frontend
- **Streamlit**: Web UI framework

### External APIs
- **Gmail API**: Email extraction (google-api-python-client)

## Security Architecture

### Authentication Flow
1. User initiates OAuth flow via FastAPI backend
2. Redirects to Google OAuth consent screen
3. Google returns authorization code
4. Backend exchanges code for access/refresh tokens
5. Tokens encrypted and stored locally

### Data Security
- OAuth tokens encrypted at rest
- Read-only Gmail API scope
- Input sanitization on all user inputs
- SQL injection protection via ORM
- Rate limiting on API endpoints

## Performance Considerations

### Caching Strategy
- Embedding cache to avoid regeneration
- Database query result caching
- API response caching where appropriate

### Optimization Techniques
- Batch embedding generation (32 emails per batch)
- Database connection pooling
- Indexed database queries
- Async operations for I/O-bound tasks

### Scalability
- Stateless API design
- Horizontal scaling support
- Database connection pooling
- Efficient vector search indexing

## Deployment Architecture

### Containerization
- Docker for application containerization
- Multi-stage builds for optimized image size
- Health check endpoints for monitoring

### Environment Configuration
- Environment variables for configuration
- Separate configs for dev/staging/production
- Secrets management via environment variables

### Monitoring
- Health check endpoints
- Structured logging
- Error tracking (optional)

## Design Patterns Used

1. **Repository Pattern**: Database abstraction via SQLAlchemy
2. **Service Layer Pattern**: Business logic separation
3. **Dependency Injection**: FastAPI dependency system
4. **Factory Pattern**: Database engine and session creation
5. **Strategy Pattern**: Multiple classification/search strategies
6. **Template Method**: RAG prompt templates
7. **Retry Pattern**: Exponential backoff for API calls

## Future Enhancements

1. **Microservices Architecture**: Split into separate services
2. **Message Queue**: Async email processing
3. **Distributed Caching**: Redis for shared cache
4. **API Gateway**: Unified API entry point
5. **Container Orchestration**: Kubernetes deployment

---

**Last Updated**: January 17, 2025
**Version**: 1.0.0
