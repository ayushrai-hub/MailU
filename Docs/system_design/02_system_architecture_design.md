# MailU System Architecture Design

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Executive Summary

MailU is an intelligent email management system that provides AI-powered email categorization, semantic search, RAG-based chat, and analytics. The system follows a service-oriented architecture with clear separation of concerns, enabling horizontal scalability and maintainability.

**Version**: 1.0.0  
**Last Updated**: 2024  
**Status**: Production-Ready Design

---

## 1. Component Architecture Design

### 1.1 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         PRESENTATION LAYER                          │
├─────────────────────────────────────────────────────────────────────┤
│  Streamlit UI (Frontend)                                            │
│  - Email Dashboard                                                   │
│  - Search Interface                                                  │
│  - Chat Interface                                                    │
│  - Analytics & Reports                                               │
└────────────────────┬────────────────────────────────────────────────┘
                     │ HTTP/REST
┌────────────────────▼────────────────────────────────────────────────┐
│                         API LAYER                                    │
├─────────────────────────────────────────────────────────────────────┤
│  FastAPI REST API                                                    │
│  - /api/emails      (Email CRUD operations)                          │
│  - /api/categories  (Category management)                            │
│  - /api/chat        (RAG-based chat)                                 │
│  - /api/analytics   (Analytics & reports)                            │
│                                                                       │
│  Middleware:                                                          │
│  - Rate Limiting (Gmail API)                                         │
│  - CORS Handling                                                     │
│  - Authentication                                                    │
│  - Request Logging                                                   │
└────────────────────┬────────────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────────────┐
│                       SERVICE LAYER                                  │
├─────────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────┐               │
│  │   Gmail     │  │    Email     │  │ Classification│              │
│  │  Service    │  │ Sync Service │  │   Service    │               │
│  └─────────────┘  └──────────────┘  └─────────────┘               │
│                                                                       │
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────┐               │
│  │ Embedding   │  │     RAG      │  │   Search    │               │
│  │  Pipeline   │  │   Service    │  │   Service   │               │
│  └─────────────┘  └──────────────┘  └─────────────┘               │
│                                                                       │
│  ┌─────────────┐  ┌──────────────┐                                 │
│  │    LLM      │  │    Report    │                                 │
│  │  Service    │  │  Generator   │                                 │
│  └─────────────┘  └──────────────┘                                 │
└────────────────────┬────────────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────────────┐
│                        DATA LAYER                                    │
├─────────────────────────────────────────────────────────────────────┤
│  ┌──────────────────────┐      ┌──────────────────────┐            │
│  │  SQLite Database     │      │    ChromaDB          │            │
│  │  (Metadata Storage)  │      │  (Vector Storage)    │            │
│  ├──────────────────────┤      ├──────────────────────┤            │
│  │ - emails             │      │ - email_vectors      │            │
│  │ - attachments        │      │ - metadata_index     │            │
│  │ - threads            │      │                      │            │
│  │ - categories         │      │                      │            │
│  │ - search_history     │      │                      │            │
│  └──────────────────────┘      └──────────────────────┘            │
└────────────────────┬────────────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────────────┐
│                      EXTERNAL SERVICES                               │
├─────────────────────────────────────────────────────────────────────┤
│  - Gmail API (OAuth 2.0 + REST)                                     │
│  - Ollama (Local LLM)                                               │
│  - Anthropic API (Optional - Claude)                                │
└─────────────────────────────────────────────────────────────────────┘
```

### 1.2 Layer Responsibilities

#### **Presentation Layer (Streamlit)**
- **Purpose**: User interface and interaction
- **Responsibilities**:
  - Render email list, search results, chat interface
  - Handle user inputs and display outputs
  - Manage UI state and user sessions
- **Technology**: Streamlit
- **Deployment**: Single-instance or containerized

#### **API Layer (FastAPI)**
- **Purpose**: RESTful API endpoints and request handling
- **Responsibilities**:
  - Route HTTP requests to appropriate services
  - Validate request/response schemas (Pydantic)
  - Apply middleware (rate limiting, auth, CORS, logging)
  - Handle errors and return appropriate HTTP status codes
- **Technology**: FastAPI, Uvicorn
- **Deployment**: Horizontal scaling via multiple instances

#### **Service Layer**
- **Purpose**: Business logic and orchestration
- **Responsibilities**:
  - Implement business rules and workflows
  - Coordinate between multiple services
  - Handle transactions and error recovery
  - Cache frequently accessed data
- **Technology**: Python classes with dependency injection
- **Deployment**: Shares same process as API layer, can be separated for microservices

#### **Data Layer**
- **Purpose**: Persistent data storage
- **Responsibilities**:
  - Store email metadata (SQLite)
  - Store vector embeddings (ChromaDB)
  - Provide efficient query interfaces
  - Maintain data integrity and consistency
- **Technology**: SQLAlchemy ORM, ChromaDB client
- **Deployment**: File-based storage (can migrate to PostgreSQL/remote ChromaDB)

### 1.3 Component Details

#### **1.3.1 Authentication Components**

```
┌──────────────────────────────────────────────────────────┐
│                  Authentication Flow                      │
├──────────────────────────────────────────────────────────┤
│                                                           │
│  User → Streamlit → FastAPI OAuth Server                 │
│           ↓                                              │
│     Google OAuth 2.0                                     │
│           ↓                                              │
│     Token (encrypted)                                    │
│           ↓                                              │
│     GmailService (authenticated requests)                │
│                                                           │
└──────────────────────────────────────────────────────────┘
```

**Components**:
- `GmailOAuth`: OAuth 2.0 flow management
- `TokenEncryption`: AES-256 encryption for tokens
- `GmailService`: Authenticated Gmail API client

#### **1.3.2 Email Processing Pipeline**

```
┌──────────────────────────────────────────────────────────┐
│              Email Processing Pipeline                    │
├──────────────────────────────────────────────────────────┤
│                                                           │
│  1. Fetch (GmailService)                                 │
│     ↓                                                     │
│  2. Parse (EmailParser)                                  │
│     ↓                                                     │
│  3. Store (EmailSyncService → SQLite)                    │
│     ↓                                                     │
│  4. Classify (ClassificationService)                     │
│     ↓                                                     │
│  5. Generate Embeddings (EmbeddingService)               │
│     ↓                                                     │
│  6. Store Vectors (VectorDB → ChromaDB)                  │
│                                                           │
└──────────────────────────────────────────────────────────┘
```

**Components**:
- `GmailService`: Fetches emails from Gmail API
- `EmailParser`: Parses email content (headers, body, attachments)
- `EmailSyncService`: Stores emails in SQLite with deduplication
- `ClassificationService`: Categorizes emails using zero-shot classification
- `EmbeddingService`: Generates embeddings using sentence-transformers
- `VectorDB`: Stores and queries vector embeddings in ChromaDB

#### **1.3.3 Search & RAG Pipeline**

```
┌──────────────────────────────────────────────────────────┐
│                 Search & RAG Pipeline                     │
├──────────────────────────────────────────────────────────┤
│                                                           │
│  User Query                                               │
│     ↓                                                     │
│  1. Query Embedding (EmbeddingService)                   │
│     ↓                                                     │
│  2. Vector Search (VectorDB → ChromaDB)                  │
│     ↓                                                     │
│  3. Retrieve Top-K Emails                                │
│     ↓                                                     │
│  4. RAG Context Building (RAGService)                    │
│     ↓                                                     │
│  5. LLM Inference (OllamaService)                        │
│     ↓                                                     │
│  6. Response Generation                                   │
│                                                           │
└──────────────────────────────────────────────────────────┘
```

**Components**:
- `SemanticSearchService`: Performs vector similarity search
- `RAGService`: Builds context from retrieved emails
- `OllamaService`: Local LLM inference (Llama 3.1)
- `ChatService`: Orchestrates search + RAG + LLM flow

---

## 2. Data Flow Diagrams

### 2.1 Email Sync Flow

```
┌──────────┐
│  User    │
│  Trigger │
└────┬─────┘
     │
     ▼
┌─────────────────┐
│ Streamlit UI    │ → Initiate Sync
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│ FastAPI /sync   │ → POST /api/emails/sync
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│ EmailSyncService│
│ - Batch fetch   │
│ - Deduplication │
└────┬────────────┘
     │
     ├─────────────────┐
     ▼                 ▼
┌──────────┐    ┌──────────┐
│ Gmail    │    │ Email    │
│ Service  │───▶│ Parser   │
└──────────┘    └────┬─────┘
                     │
                     ▼
              ┌──────────────┐
              │   SQLite     │
              │   Database   │
              └──────────────┘
```

### 2.2 Search Query Flow

```
┌──────────┐
│  User    │
│  Query   │
└────┬─────┘
     │
     ▼
┌─────────────────┐
│ Streamlit UI    │ → "Show emails about meetings"
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│ FastAPI /search │ → POST /api/search
└────┬────────────┘
     │
     ├──────────────────┐
     ▼                  ▼
┌──────────┐     ┌──────────────┐
│ Embedding│     │   Keyword    │
│ Service  │     │   Search     │
│ (query)  │     │   (optional) │
└────┬─────┘     └──────────────┘
     │
     ▼
┌──────────┐
│ VectorDB │ → ChromaDB similarity search
│ (Chroma) │
└────┬─────┘
     │
     ▼
┌──────────┐
│ Retrieve│ → Top-K emails (metadata)
│ Metadata│
└────┬─────┘
     │
     ▼
┌──────────┐
│ SQLite   │ → Fetch full email content
│ Database │
└──────────┘
```

### 2.3 RAG Chat Flow

```
┌──────────┐
│  User    │
│ Question │ → "What did John say about the project?"
└────┬─────┘
     │
     ▼
┌─────────────────┐
│ FastAPI /chat   │ → POST /api/chat
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│ EmbeddingService│ → Query embedding
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│ VectorDB Search │ → Top-10 relevant emails
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│   RAG Service   │ → Build context prompt
│ - Extract text  │   - Format: email1, email2, ...
│ - Chunk if needed│
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│  Ollama Service │ → LLM inference
│  (Llama 3.1)    │   - Temperature: 0.7
│                 │   - Max tokens: 2000
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│   Response      │ → Stream to UI
└─────────────────┘
```

---

## 3. Service Interfaces

### 3.1 Service Interface Contracts

#### **GmailService Interface**

```python
class GmailService:
    """Interface for Gmail API operations"""
    
    def __init__(self, token_path: str = "token.json"):
        """Initialize with OAuth token"""
    
    def list_messages(
        self, 
        query: Optional[str] = None,
        max_results: int = 100
    ) -> List[Dict[str, Any]]:
        """List email message IDs"""
    
    def get_message(self, message_id: str) -> Dict[str, Any]:
        """Fetch full message content"""
    
    def get_attachment(
        self, 
        message_id: str, 
        attachment_id: str
    ) -> bytes:
        """Download attachment"""
```

#### **EmailSyncService Interface**

```python
class EmailSyncService:
    """Interface for email synchronization"""
    
    def sync_emails(
        self,
        max_emails: Optional[int] = None,
        batch_size: int = 100,
        query: Optional[str] = None,
        skip_existing: bool = True
    ) -> Dict[str, int]:
        """Sync emails from Gmail to database
        
        Returns:
            {
                'total_fetched': int,
                'stored': int,
                'skipped': int,
                'errors': int
            }
        """
    
    def get_sync_stats(self) -> Dict[str, int]:
        """Get synchronization statistics"""
```

#### **ClassificationService Interface**

```python
class ClassificationService:
    """Interface for email classification"""
    
    def classify_email(
        self, 
        email_id: int
    ) -> Dict[str, Any]:
        """Classify a single email
        
        Returns:
            {
                'category': str,
                'confidence': int (0-100),
                'reasoning': str
            }
        """
    
    def classify_all_emails(
        self,
        batch_size: int = 100,
        skip_classified: bool = True
    ) -> Dict[str, Any]:
        """Batch classify emails"""
```

#### **EmbeddingService Interface**

```python
class EmbeddingService:
    """Interface for embedding generation"""
    
    def generate_embedding(
        self, 
        text: str
    ) -> np.ndarray:
        """Generate embedding for text"""
    
    def generate_embeddings_batch(
        self, 
        texts: List[str],
        batch_size: int = 32
    ) -> List[np.ndarray]:
        """Generate embeddings in batches"""
```

#### **RAGService Interface**

```python
class RAGService:
    """Interface for RAG operations"""
    
    def build_context(
        self,
        query: str,
        top_k: int = 10,
        similarity_threshold: float = 0.7
    ) -> str:
        """Build RAG context from retrieved emails"""
    
    def chat(
        self,
        query: str,
        conversation_history: Optional[List[Dict]] = None
    ) -> str:
        """Generate chat response using RAG"""
```

#### **SearchService Interface**

```python
class SearchService:
    """Interface for email search"""
    
    def semantic_search(
        self,
        query: str,
        limit: int = 20,
        filters: Optional[Dict] = None
    ) -> List[Dict[str, Any]]:
        """Semantic search using vector similarity"""
    
    def hybrid_search(
        self,
        query: str,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Combines semantic + keyword search"""
```

### 3.2 Dependency Injection Pattern

Services use dependency injection for flexibility and testability:

```python
# Service initialization with dependencies
email_sync_service = EmailSyncService(
    gmail_service=GmailService(token_path="token.json"),
    database_url="sqlite:///./mailu.db"
)

# Or use defaults
email_sync_service = EmailSyncService()  # Creates dependencies internally
```

---

## 4. Database Schema Design

### 4.1 SQLite Schema (Metadata)

#### **emails Table**
```sql
CREATE TABLE emails (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    gmail_id VARCHAR(255) UNIQUE NOT NULL,
    thread_id VARCHAR(255),
    
    -- Headers
    subject TEXT,
    from_name VARCHAR(255),
    from_email VARCHAR(255),
    to_emails JSON,
    cc_emails JSON,
    bcc_emails JSON,
    
    -- Content
    body_text TEXT,
    body_html TEXT,
    
    -- Metadata
    date DATETIME,
    labels JSON,
    has_attachments BOOLEAN DEFAULT 0,
    read BOOLEAN DEFAULT 0,
    starred BOOLEAN DEFAULT 0,
    
    -- AI-generated
    category VARCHAR(50),
    category_confidence INTEGER,
    summary TEXT,
    
    -- Links
    gmail_link TEXT,
    
    -- Timestamps
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    -- Indexes
    INDEX idx_gmail_id (gmail_id),
    INDEX idx_thread_id (thread_id),
    INDEX idx_from_email (from_email),
    INDEX idx_date (date),
    INDEX idx_category (category)
);
```

#### **attachments Table**
```sql
CREATE TABLE attachments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email_id INTEGER NOT NULL,
    filename VARCHAR(255),
    size INTEGER,
    mime_type VARCHAR(255),
    gmail_attachment_id VARCHAR(255),
    content_id VARCHAR(255),
    
    FOREIGN KEY (email_id) REFERENCES emails(id) ON DELETE CASCADE,
    INDEX idx_email_id (email_id)
);
```

#### **threads Table**
```sql
CREATE TABLE threads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    gmail_thread_id VARCHAR(255) UNIQUE NOT NULL,
    subject TEXT,
    participants JSON,
    message_count INTEGER DEFAULT 0,
    first_message_date DATETIME,
    last_message_date DATETIME,
    
    INDEX idx_gmail_thread_id (gmail_thread_id)
);
```

#### **categories Table**
```sql
CREATE TABLE categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    color VARCHAR(7),  -- Hex color code
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

#### **search_history Table**
```sql
CREATE TABLE search_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    query TEXT NOT NULL,
    search_type VARCHAR(20),  -- 'semantic', 'keyword', 'hybrid'
    result_count INTEGER,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_timestamp (timestamp)
);
```

### 4.2 ChromaDB Schema (Vectors)

#### **Collection: email_vectors**
```python
collection = chroma_client.create_collection(
    name="email_vectors",
    metadata={"hnsw:space": "cosine"}  # Cosine similarity
)

# Document structure:
{
    "id": "email_{email_id}",           # ChromaDB ID
    "embedding": [0.123, 0.456, ...],   # 384-dim vector (sentence-transformers)
    "metadata": {
        "email_id": 123,                 # SQLite foreign key
        "gmail_id": "abc123",
        "subject": "Meeting tomorrow",
        "from_email": "john@example.com",
        "date": "2024-01-15T10:00:00Z",
        "category": "meeting",
        "chunk_index": 0                 # If email is chunked
    },
    "document": "Full email text content for retrieval"
}
```

### 4.3 Data Relationships

```
emails (1) ──< (N) attachments
emails (N) ──> (1) threads  [soft relationship via thread_id]
emails (N) ──> (1) categories [via category field]

emails (1) ──> (1) email_vectors [ChromaDB]
  - One email can have multiple vector entries if chunked
```

---

## 5. API Endpoint Design

### 5.1 REST API Endpoints

#### **Base URL**: `/api/v1`

#### **Email Endpoints**

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/emails` | List emails with pagination | Yes |
| GET | `/emails/{id}` | Get email by ID | Yes |
| POST | `/emails/sync` | Sync emails from Gmail | Yes |
| PUT | `/emails/{id}` | Update email (read/starred) | Yes |
| DELETE | `/emails/{id}` | Delete email | Yes |
| GET | `/emails/{id}/attachments` | List email attachments | Yes |

**Request Examples**:
```http
GET /api/v1/emails?page=1&limit=20&category=meeting
POST /api/v1/emails/sync
Content-Type: application/json
{
  "max_emails": 100,
  "query": "from:john@example.com"
}
```

#### **Search Endpoints**

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/search/semantic` | Semantic vector search | Yes |
| POST | `/search/hybrid` | Hybrid semantic + keyword | Yes |
| GET | `/search/history` | Search history | Yes |

**Request Examples**:
```http
POST /api/v1/search/semantic
Content-Type: application/json
{
  "query": "emails about project deadline",
  "limit": 20,
  "filters": {
    "category": "work",
    "date_from": "2024-01-01"
  }
}
```

#### **Chat Endpoints**

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/chat` | RAG-based chat | Yes |
| GET | `/chat/history` | Chat conversation history | Yes |

**Request Examples**:
```http
POST /api/v1/chat
Content-Type: application/json
{
  "query": "What did Sarah say about the budget?",
  "conversation_id": "conv_123"
}
```

#### **Analytics Endpoints**

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/analytics/summary` | Email statistics summary | Yes |
| GET | `/analytics/categories` | Category distribution | Yes |
| POST | `/analytics/report` | Generate custom report | Yes |

### 5.2 Response Schemas

#### **Standard Success Response**
```json
{
  "success": true,
  "data": { ... },
  "meta": {
    "page": 1,
    "limit": 20,
    "total": 100
  }
}
```

#### **Error Response**
```json
{
  "success": false,
  "error": {
    "code": "EMAIL_NOT_FOUND",
    "message": "Email with ID 123 not found",
    "details": {}
  }
}
```

### 5.3 Authentication

All endpoints require authentication via:
- **OAuth Token**: Bearer token in `Authorization` header
- **Session**: Cookie-based session (for Streamlit integration)

```http
Authorization: Bearer <encrypted_token>
```

---

## 6. Security Architecture

### 6.1 Security Layers

```
┌─────────────────────────────────────────────────────────┐
│                   Security Layers                        │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  1. Network Layer                                        │
│     - HTTPS/TLS encryption                               │
│     - Firewall rules                                     │
│                                                          │
│  2. Authentication Layer                                 │
│     - OAuth 2.0 (Google)                                │
│     - Token encryption (AES-256)                         │
│     - Token refresh mechanism                            │
│                                                          │
│  3. Authorization Layer                                  │
│     - API key validation                                 │
│     - Rate limiting                                      │
│     - Access control                                     │
│                                                          │
│  4. Data Layer                                           │
│     - Encrypted token storage                            │
│     - SQL injection prevention (SQLAlchemy ORM)          │
│     - Input validation (Pydantic)                        │
│                                                          │
│  5. Application Layer                                    │
│     - Secure coding practices                            │
│     - Error message sanitization                         │
│     - Logging (no sensitive data)                        │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

### 6.2 Token Encryption

```python
# Token Encryption Flow
Plain Token (token.json)
    ↓
AES-256 Encryption (Fernet)
    ↓
Encrypted Token (token.json.enc)
    ↓
File Permissions: 600 (owner read/write only)
```

**Implementation**:
- Library: `cryptography.fernet` (AES-256)
- Key Storage: Environment variable or key file (600 permissions)
- Key Generation: `PBKDF2HMAC` with 100,000 iterations

### 6.3 Rate Limiting

**Gmail API Rate Limits**:
- Queries per user per 100 seconds: 250
- Quota units per user per 100 seconds: 1,000,000,000

**Implementation**:
- Middleware: `GmailAPIRateLimitMiddleware`
- Strategy: Token bucket algorithm
- Default: 100ms delay between requests

### 6.4 Input Validation

**Pydantic Models**:
- All API requests validated via Pydantic schemas
- Type checking and coercion
- Custom validators for email formats, dates, etc.

### 6.5 Security Best Practices

1. **Never log sensitive data** (tokens, passwords, API keys)
2. **Environment variables** for all secrets
3. **`.gitignore`** for `.env`, `*.enc`, `token.json`
4. **SQL injection prevention** via SQLAlchemy ORM
5. **CORS configuration** for production (specific origins)
6. **HTTPS only** in production
7. **Token expiration** and refresh handling

---

## 7. Scalability Planning

### 7.1 Horizontal Scaling Strategy

#### **Current Architecture (Single Instance)**
```
┌─────────────────────────────────────┐
│   Streamlit + FastAPI + Services    │
│   (Single Process)                  │
└─────────────────────────────────────┘
```

#### **Scalable Architecture (Multi-Instance)**

```
┌──────────────┐      ┌──────────────┐      ┌──────────────┐
│  Instance 1  │      │  Instance 2  │      │  Instance N  │
│  (FastAPI)   │      │  (FastAPI)   │      │  (FastAPI)   │
└──────┬───────┘      └──────┬───────┘      └──────┬───────┘
       │                     │                     │
       └─────────────────────┼─────────────────────┘
                             │
                    ┌────────▼────────┐
                    │  Load Balancer  │
                    │   (Nginx/HAProxy)│
                    └─────────────────┘
                             │
       ┌─────────────────────┼─────────────────────┐
       │                     │                     │
┌──────▼──────┐      ┌──────▼──────┐      ┌──────▼──────┐
│   SQLite    │      │  ChromaDB   │      │   Gmail     │
│  (Shared)   │      │  (Shared)   │      │    API      │
│   or        │      │             │      │             │
│ PostgreSQL  │      │             │      │             │
└─────────────┘      └─────────────┘      └─────────────┘
```

### 7.2 Scaling Strategies by Component

#### **7.2.1 API Layer Scaling**
- **Current**: Single FastAPI instance
- **Scalable**: Multiple instances behind load balancer
- **Session Management**: Stateless (token-based auth)
- **Shared State**: None (stateless design)

#### **7.2.2 Service Layer Scaling**
- **Current**: In-process with API
- **Options**:
  1. **Microservices**: Separate services (Email, Search, Chat)
  2. **Background Workers**: Async processing (Celery, RQ)
  3. **Message Queue**: RabbitMQ, Redis for task queuing

#### **7.2.3 Database Scaling**

**SQLite → PostgreSQL Migration Path**:
```
Phase 1: SQLite (single instance)
Phase 2: PostgreSQL (single instance)
Phase 3: PostgreSQL with read replicas
Phase 4: PostgreSQL sharding (if needed)
```

**ChromaDB Scaling**:
- **Current**: Local file-based
- **Scalable**: ChromaDB Server (multi-tenant)
- **Alternative**: Managed vector DB (Pinecone, Weaviate)

#### **7.2.4 Email Sync Scaling**

**Current**: Synchronous batch processing
**Scalable**: Async queue-based processing

```
┌──────────┐      ┌──────────┐      ┌──────────┐
│   API    │───▶  │  Queue   │───▶  │  Worker  │
│  (Sync)  │      │ (Redis)  │      │ (Celery) │
└──────────┘      └──────────┘      └─────┬────┘
                                          │
                                    ┌─────▼─────┐
                                    │  SQLite/  │
                                    │ PostgreSQL│
                                    └───────────┘
```

### 7.3 Performance Targets

| Operation | Current | Target (Scaled) |
|-----------|---------|----------------|
| Email Sync | 10-20/sec | 100+/sec (with workers) |
| Search Query | <500ms | <200ms |
| RAG Chat | 2-5s | <1s (with caching) |
| API Response | <100ms | <50ms |
| Concurrent Users | 1 | 100+ |

### 7.4 Caching Strategy

**Cache Layers**:
1. **API Response Cache**: Redis (query results, search results)
2. **Embedding Cache**: In-memory LRU cache (recent queries)
3. **LLM Response Cache**: Redis (similar queries)
4. **Metadata Cache**: In-memory (email list pagination)

---

## 8. Performance Optimization Strategy

### 8.1 Database Optimization

#### **8.1.1 SQLite Optimization**
```python
# Connection optimization
engine = create_engine(
    "sqlite:///./mailu.db",
    connect_args={
        "check_same_thread": False,
        "timeout": 20
    },
    pool_pre_ping=True
)

# Indexes (already defined in schema)
# - gmail_id (UNIQUE)
# - thread_id
# - from_email
# - date
# - category

# Query optimization
# - Use select_related for joins
# - Paginate large result sets
# - Use batch inserts (bulk_insert_mappings)
```

#### **8.1.2 ChromaDB Optimization**
```python
# Collection configuration
collection = chroma_client.create_collection(
    name="email_vectors",
    metadata={"hnsw:space": "cosine"},
    # HNSW parameters for faster search
    hnsw_config={
        "M": 16,        # Number of connections
        "ef_construction": 200,  # Build time/quality tradeoff
        "ef_search": 100         # Search quality
    }
)

# Batch operations
# - Batch embedding generation (32 at a time)
# - Batch vector insertion
```

### 8.2 Embedding Optimization

#### **8.2.1 Batch Processing**
```python
# Generate embeddings in batches
embeddings = embedding_service.generate_embeddings_batch(
    texts=email_texts,
    batch_size=32  # Optimal batch size for sentence-transformers
)
```

#### **8.2.2 Caching**
```python
# Cache embeddings to avoid regeneration
@lru_cache(maxsize=1000)
def get_cached_embedding(text_hash: str) -> np.ndarray:
    return embedding_service.generate_embedding(text)
```

### 8.3 LLM Optimization

#### **8.3.1 Response Streaming**
```python
# Stream LLM responses for better UX
async def stream_chat_response(query: str):
    async for chunk in ollama_service.stream_chat(query):
        yield chunk
```

#### **8.3.2 Context Window Management**
```python
# Limit context to 4K tokens
def build_rag_context(emails: List[Email], max_tokens: int = 4000):
    context = ""
    for email in emails:
        email_text = truncate_to_tokens(email.body_text, remaining_tokens)
        context += email_text + "\n\n"
        if token_count(context) >= max_tokens:
            break
    return context
```

### 8.4 API Optimization

#### **8.4.1 Async Endpoints**
```python
@app.post("/api/v1/emails/sync")
async def sync_emails(sync_request: SyncRequest):
    # Use async/await for I/O operations
    result = await email_sync_service.sync_emails_async(...)
    return result
```

#### **8.4.2 Pagination**
```python
# Paginate large result sets
def get_emails(page: int = 1, limit: int = 20):
    offset = (page - 1) * limit
    return session.query(Email).offset(offset).limit(limit).all()
```

### 8.5 Monitoring & Profiling

**Key Metrics to Monitor**:
1. **API Response Times**: P50, P95, P99
2. **Database Query Times**: Slow query log
3. **Email Sync Rate**: Emails/second
4. **Vector Search Latency**: Search query time
5. **LLM Inference Time**: Average response time
6. **Memory Usage**: Per-service memory consumption
7. **Error Rates**: By endpoint and error type

**Tools**:
- **Logging**: Python `logging` module with structured logs
- **Metrics**: Prometheus + Grafana (optional)
- **Profiling**: `cProfile` for performance bottlenecks

---

## 9. Deployment Architecture

### 9.1 Deployment Options

#### **Option 1: Single Server (Current)**
```
┌─────────────────────────────────────┐
│        Single Server                │
│  ┌──────────┐  ┌──────────┐        │
│  │ Streamlit│  │  FastAPI │        │
│  └──────────┘  └──────────┘        │
│  ┌──────────┐  ┌──────────┐        │
│  │ SQLite   │  │ ChromaDB │        │
│  └──────────┘  └──────────┘        │
└─────────────────────────────────────┘
```

#### **Option 2: Docker Containers**
```yaml
# docker-compose.yml
services:
  api:
    build: .
    ports:
      - "8000:8000"
  
  streamlit:
    build: .
    command: streamlit run app.py
    ports:
      - "8501:8501"
  
  postgres:
    image: postgres:15
    volumes:
      - postgres_data:/var/lib/postgresql/data
```

#### **Option 3: Cloud Deployment (Future)**
- **API**: AWS ECS / Google Cloud Run
- **Database**: AWS RDS / Google Cloud SQL (PostgreSQL)
- **Vector DB**: Managed ChromaDB or Pinecone
- **Storage**: S3 / Google Cloud Storage

---

## 10. Implementation Checklist

### ✅ Completed Components

- [x] Component architecture design
- [x] Data flow diagrams
- [x] Service interfaces
- [x] Database schema design
- [x] API endpoint design
- [x] Security architecture
- [x] Scalability planning
- [x] Performance optimization strategy

### 📋 Implementation Notes

1. **Current State**: Single-instance deployment with SQLite + ChromaDB
2. **Migration Path**: Clear path to PostgreSQL + ChromaDB Server
3. **Scaling Readiness**: Stateless API design enables horizontal scaling
4. **Performance**: Optimizations can be applied incrementally

---

## 11. References

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy ORM](https://docs.sqlalchemy.org/)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [Gmail API Documentation](https://developers.google.com/gmail/api)
- [Ollama Documentation](https://ollama.ai/)

---

**Document Version**: 1.0.0  
**Last Updated**: 2024  
**Maintained By**: MailU Development Team
