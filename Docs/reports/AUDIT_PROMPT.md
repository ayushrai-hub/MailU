# Comprehensive Codebase Audit & Issue Detection Prompt

Here's a detailed prompt you can use with Claude (or any AI) to audit your entire Email Intelligence System:

---

```markdown
# COMPREHENSIVE CODEBASE AUDIT REQUEST

I need you to perform an exhaustive, production-grade audit of my Email Intelligence System codebase. This is a critical review before launch.

## PROJECT CONTEXT

**Project**: Email Intelligence System
**Purpose**: AI-powered email analysis with Gmail integration, RAG pipeline, semantic search, and analytics
**Tech Stack**: Python, FastAPI, Streamlit, SQLAlchemy, ChromaDB, Ollama, Gmail API
**Development Time**: 12 days
**Target**: Production-ready system for 8,000+ emails

## ORIGINAL REQUIREMENTS (FROM DAY 1-7 PROMPTS)

### Core Features Required:
1. **Gmail Integration**
   - OAuth 2.0 authentication
   - Extract all emails with complete metadata
   - Handle pagination, rate limiting
   - Secure token storage with encryption

2. **Email Processing**
   - Parse emails (headers, body, attachments)
   - Auto-categorization (academic, promotional, authentication, etc.)
   - 85%+ categorization accuracy target
   - Thread grouping
   - Sender pattern analysis

3. **AI/ML Pipeline**
   - Vector embeddings (sentence-transformers)
   - ChromaDB storage
   - Semantic search (not just keyword)
   - RAG with Ollama (Llama 3.1 8B)
   - Context-aware chat interface

4. **User Interface**
   - Streamlit dashboard
   - Chat interface for Q&A
   - Email browser with filters
   - Analytics visualizations
   - Report generation

5. **Data Management**
   - SQLite database for metadata
   - ChromaDB for vectors
   - No data loss tolerance
   - Complete context preservation

6. **Security & Privacy**
   - 100% local option
   - Encrypted credentials
   - No external data leaks
   - GDPR-friendly

## AUDIT SCOPE

Perform a comprehensive analysis across **ALL** categories below. For each issue found, provide:
1. **Severity**: CRITICAL / HIGH / MEDIUM / LOW
2. **Category**: (e.g., Security, Performance, Code Quality)
3. **Issue Description**: What's wrong
4. **Impact**: What breaks or fails
5. **Location**: File path and line numbers
6. **Fix Command/Code**: Exact command or code to fix
7. **Validation**: How to verify the fix

---

## CATEGORY 1: ENVIRONMENT & SETUP VALIDATION

### 1.1 Environment Configuration
Check:
- [ ] `.env.example` exists with ALL required variables
- [ ] `.env` not committed to git (in .gitignore)
- [ ] All environment variables documented
- [ ] Default values provided where sensible
- [ ] Validation for required vs optional variables
- [ ] No hardcoded secrets anywhere in codebase

**Commands to run:**
```bash
# Check for hardcoded secrets
grep -r "sk-" --include="*.py" .
grep -r "client_secret" --include="*.py" .
grep -r "api_key" --include="*.py" .

# Verify .env.example completeness
cat .env.example

# Check .gitignore includes sensitive files
cat .gitignore | grep -E "\.env$|token\.json|credentials\.json"
```

### 1.2 Dependencies & Requirements
Check:
- [ ] `requirements.txt` has pinned versions
- [ ] No conflicting dependencies
- [ ] All imports in code are in requirements.txt
- [ ] No unused dependencies
- [ ] Security vulnerabilities in packages
- [ ] Latest stable versions used

**Commands to run:**
```bash
# Check for security vulnerabilities
pip install safety
safety check -r requirements.txt

# Find unused imports
pip install autoflake
autoflake --remove-all-unused-imports --recursive --check src/

# Check for outdated packages
pip list --outdated
```

### 1.3 Python Version & Compatibility
Check:
- [ ] Python version specified (3.10+)
- [ ] Type hints used consistently
- [ ] No Python 2.x syntax
- [ ] Async/await used properly

---

## CATEGORY 2: OAUTH & AUTHENTICATION SECURITY

### 2.1 Gmail API Authentication
Check:
- [ ] OAuth 2.0 flow implemented correctly
- [ ] Scopes limited to minimum required (readonly)
- [ ] Token refresh logic working
- [ ] Token storage encrypted with Fernet
- [ ] Encryption key not hardcoded
- [ ] Token expiry handled gracefully
- [ ] No credentials in logs

**Test commands:**
```bash
# Test OAuth flow
python src/services/gmail_auth.py

# Verify token encryption
python -c "from src.services.gmail_auth import GmailAuthService; auth = GmailAuthService(); print('Token encrypted:', auth.token_path.exists())"

# Check for credential leaks in logs
grep -i "client_secret\|refresh_token" logs/*.log
```

### 2.2 Security Best Practices
Check:
- [ ] No API keys in code
- [ ] No credentials in error messages
- [ ] Secure file permissions on token.json
- [ ] HTTPS used for API calls
- [ ] CSRF protection (if web endpoints)
- [ ] Input sanitization

**Commands:**
```bash
# Check file permissions
ls -la token.json credentials.json

# Scan for security issues
pip install bandit
bandit -r src/ -f json -o security_report.json
```

---

## CATEGORY 3: DATABASE INTEGRITY & RELATIONSHIPS

### 3.1 SQLite Database Schema
Check:
- [ ] All tables created with proper schema
- [ ] Foreign keys defined and enforced
- [ ] Indexes on frequently queried columns
- [ ] No missing migrations
- [ ] Proper data types used
- [ ] Constraints (NOT NULL, UNIQUE) in place

**Test commands:**
```bash
# Verify database schema
sqlite3 data/emails.db ".schema"

# Check for orphaned records
sqlite3 data/emails.db "SELECT COUNT(*) FROM attachments a LEFT JOIN emails e ON a.email_id = e.id WHERE e.id IS NULL;"

# Verify indexes exist
sqlite3 data/emails.db ".indexes"
```

### 3.2 SQLAlchemy ORM
Check:
- [ ] Models match database schema
- [ ] Relationships defined correctly
- [ ] Cascade deletes configured
- [ ] No N+1 query problems
- [ ] Proper session management
- [ ] Connection pooling configured

**Test:**
```python
# Test database operations
python -c "
from src.models.database import Email, get_engine, get_session_local
engine = get_engine()
session = get_session_local(engine)()
count = session.query(Email).count()
print(f'Emails in DB: {count}')
session.close()
"
```

### 3.3 ChromaDB Vector Store
Check:
- [ ] ChromaDB persistent storage configured
- [ ] Collection created with correct settings
- [ ] Embeddings stored with metadata
- [ ] No duplicate embeddings
- [ ] Proper distance metric (cosine)
- [ ] Embedding dimensions match model (384)

**Test commands:**
```bash
# Verify ChromaDB setup
python -c "
import chromadb
client = chromadb.PersistentClient(path='./data/chroma_data')
collection = client.get_collection('email_embeddings')
print(f'Total embeddings: {collection.count()}')
"
```

---

## CATEGORY 4: CODE QUALITY & DESIGN PRINCIPLES

### 4.1 DRY (Don't Repeat Yourself)
Check:
- [ ] No duplicate code blocks
- [ ] Common logic extracted to utils
- [ ] Shared functions in proper modules
- [ ] No copy-paste code

**Command:**
```bash
# Detect code duplication
pip install pylint
pylint --disable=all --enable=duplicate-code src/
```

### 4.2 SOLID Principles
Check:
- [ ] Single Responsibility: Each class/function has one purpose
- [ ] Open/Closed: Classes open for extension, closed for modification
- [ ] Liskov Substitution: Proper inheritance
- [ ] Interface Segregation: No fat interfaces
- [ ] Dependency Inversion: Depend on abstractions

### 4.3 Design Patterns
Check:
- [ ] Proper use of Factory pattern (if applicable)
- [ ] Singleton for database connections
- [ ] Strategy pattern for categorization
- [ ] Observer pattern for events (if used)

### 4.4 Code Organization
Check:
- [ ] Logical folder structure
- [ ] Related code grouped together
- [ ] No circular imports
- [ ] Proper `__init__.py` files
- [ ] Clear separation of concerns

**Commands:**
```bash
# Check for circular imports
pip install pydeps
pydeps src --show-deps --max-bacon=2

# Verify no unused imports
python -m flake8 --select=F401 src/
```

---

## CATEGORY 5: ERROR HANDLING & LOGGING

### 5.1 Exception Handling
Check:
- [ ] Try-except blocks around all external calls
- [ ] Specific exceptions caught (not bare except:)
- [ ] Proper exception chaining
- [ ] User-friendly error messages
- [ ] No silent failures

**Scan:**
```bash
# Find bare excepts
grep -rn "except:" src/ --include="*.py"

# Find print statements (should use logging)
grep -rn "print(" src/ --include="*.py" | grep -v "__main__"
```

### 5.2 Logging Configuration
Check:
- [ ] Logging configured properly
- [ ] Log levels used correctly (DEBUG, INFO, WARNING, ERROR)
- [ ] Sensitive data not logged
- [ ] Log rotation configured
- [ ] Logs written to files
- [ ] Structured logging format

**Test:**
```bash
# Check logging setup
python -c "
from src.core.config import setup_logging
logger = setup_logging()
logger.info('Test log message')
"

# Verify log files created
ls -lh logs/
```

### 5.3 Input Validation
Check:
- [ ] All user inputs validated
- [ ] Type checking with Pydantic models
- [ ] Email address validation
- [ ] Date range validation
- [ ] SQL injection prevention (using ORM)
- [ ] Path traversal prevention

---

## CATEGORY 6: GMAIL API INTEGRATION

### 6.1 Email Extraction
Check:
- [ ] Pagination implemented correctly
- [ ] Rate limiting respected (100ms delay)
- [ ] Exponential backoff on errors
- [ ] All 8,000+ emails extracted
- [ ] No duplicates in database
- [ ] Metadata completeness

**Test:**
```bash
# Test extraction
python scripts/extract_all_emails.py --max-emails 10

# Verify no duplicates
sqlite3 data/emails.db "SELECT gmail_id, COUNT(*) FROM emails GROUP BY gmail_id HAVING COUNT(*) > 1;"
```

### 6.2 Email Parsing
Check:
- [ ] HTML to text conversion working
- [ ] Multipart emails parsed correctly
- [ ] Attachments metadata extracted
- [ ] Special characters handled
- [ ] Encoding issues resolved
- [ ] Date parsing robust

**Test:**
```python
# Test parsing edge cases
python src/services/email_parser.py
```

### 6.3 Attachment Handling
Check:
- [ ] Attachment metadata stored
- [ ] Download functionality working
- [ ] File size limits enforced
- [ ] MIME type validation
- [ ] Secure file storage

---

## CATEGORY 7: AI/ML PIPELINE

### 7.1 Email Categorization
Check:
- [ ] Rule-based categorization implemented
- [ ] Zero-shot AI categorization working
- [ ] Hybrid approach (rules + AI)
- [ ] Confidence scores calculated
- [ ] 85%+ accuracy achieved
- [ ] All categories defined

**Test:**
```bash
# Test categorization
python src/services/categorizer.py

# Check accuracy
python -c "
from src.models.database import Email, get_session_local, get_engine
session = get_session_local(get_engine())()
total = session.query(Email).count()
categorized = session.query(Email).filter(Email.category.isnot(None)).count()
print(f'Categorization: {categorized}/{total} ({categorized/total*100:.1f}%)')
"
```

### 7.2 Embedding Generation
Check:
- [ ] Sentence-transformers model downloaded
- [ ] Embeddings generated for all emails
- [ ] Proper chunking for long emails
- [ ] Batch processing implemented
- [ ] Progress tracking working
- [ ] Error recovery implemented

**Test:**
```bash
# Test embeddings
python src/services/embedding_service.py

# Verify embedding count matches email count
python -c "
import chromadb
from src.models.database import Email, get_session_local, get_engine
client = chromadb.PersistentClient(path='./data/chroma_data')
collection = client.get_collection('email_embeddings')
session = get_session_local(get_engine())()
print(f'Emails: {session.query(Email).count()}')
print(f'Embeddings: {collection.count()}')
"
```

### 7.3 Ollama Integration
Check:
- [ ] Ollama connection working
- [ ] Llama 3.1 8B model downloaded
- [ ] Chat endpoint functional
- [ ] Temperature setting working
- [ ] Response streaming (if implemented)
- [ ] Graceful fallback if Ollama down

**Test:**
```bash
# Test Ollama
ollama list

# Test chat
python -c "
import ollama
response = ollama.chat(model='llama3.1:8b', messages=[{'role': 'user', 'content': 'Hello'}])
print(response['message']['content'])
"
```

### 7.4 RAG Pipeline
Check:
- [ ] Semantic search working
- [ ] Context retrieval accurate
- [ ] LLM prompting effective
- [ ] Response quality good
- [ ] Source citations included
- [ ] Filters working (category, date)

**Test:**
```bash
# Test RAG
python scripts/test_rag.py

# Test semantic search
python -c "
from src.services.rag_service import RAGService
rag = RAGService()
result = rag.query('What emails about assignments?')
print(result['answer'][:200])
print(f'Sources: {len(result[\"sources\"])}')
"
```

---

## CATEGORY 8: FRONTEND (STREAMLIT)

### 8.1 Dashboard Functionality
Check:
- [ ] Metrics display correctly
- [ ] Charts render properly
- [ ] Data refreshes accurately
- [ ] No runtime errors
- [ ] Responsive design
- [ ] Fast load times (<3s)

**Test:**
```bash
# Run app and check console for errors
streamlit run src/frontend/app.py --server.headless=true
```

### 8.2 Chat Interface
Check:
- [ ] Messages display correctly
- [ ] User input captured
- [ ] RAG responses shown
- [ ] Source emails linked
- [ ] Chat history maintained
- [ ] Error messages user-friendly

### 8.3 Email Browser
Check:
- [ ] Search working
- [ ] Filters functional
- [ ] Email details display
- [ ] Gmail links working
- [ ] Pagination implemented
- [ ] Performance acceptable

### 8.4 Analytics Page
Check:
- [ ] All charts render
- [ ] Data accurate
- [ ] Interactive elements work
- [ ] Export functionality
- [ ] No JavaScript errors

---

## CATEGORY 9: TESTING COVERAGE

### 9.1 Unit Tests
Check:
- [ ] Test files exist in `tests/` directory
- [ ] Core functions tested
- [ ] Edge cases covered
- [ ] Mock external services
- [ ] Test coverage >70%

**Run tests:**
```bash
# Install pytest
pip install pytest pytest-cov

# Run tests with coverage
pytest tests/ -v --cov=src --cov-report=html

# Open coverage report
open htmlcov/index.html
```

### 9.2 Integration Tests
Check:
- [ ] End-to-end flows tested
- [ ] Database operations tested
- [ ] API integrations tested
- [ ] File I/O tested

### 9.3 Manual Testing Checklist
Check:
- [ ] Extract 100 emails successfully
- [ ] Categorize emails accurately
- [ ] Generate embeddings without errors
- [ ] Search returns relevant results
- [ ] Chat provides good answers
- [ ] Reports generate correctly
- [ ] UI responsive and intuitive

---

## CATEGORY 10: PERFORMANCE & OPTIMIZATION

### 10.1 Database Performance
Check:
- [ ] Queries use indexes
- [ ] No slow queries (>1s)
- [ ] Connection pooling
- [ ] Proper transaction management

**Analyze:**
```bash
# Enable query logging
sqlite3 data/emails.db "PRAGMA query_only = ON;"

# Analyze query plan
sqlite3 data/emails.db "EXPLAIN QUERY PLAN SELECT * FROM emails WHERE category = 'academic' ORDER BY date DESC LIMIT 50;"
```

### 10.2 API Performance
Check:
- [ ] Gmail API rate limiting working
- [ ] Batch operations used
- [ ] Caching implemented where appropriate
- [ ] Async operations for I/O

### 10.3 Memory Usage
Check:
- [ ] No memory leaks
- [ ] Large datasets handled efficiently
- [ ] Generators used for large iterations
- [ ] Proper garbage collection

**Test:**
```bash
# Monitor memory during operation
pip install memory_profiler
python -m memory_profiler scripts/extract_all_emails.py --max-emails 100
```

### 10.4 Response Times
Check:
- [ ] Search results <2s
- [ ] Chat responses <5s
- [ ] Page load <3s
- [ ] Report generation <10s

---

## CATEGORY 11: DOCUMENTATION

### 11.1 Code Documentation
Check:
- [ ] All functions have docstrings
- [ ] Docstrings follow Google/NumPy style
- [ ] Complex logic commented
- [ ] Type hints on all functions
- [ ] Class documentation complete

**Scan:**
```bash
# Check for missing docstrings
pip install pydocstyle
pydocstyle src/

# Check for missing type hints
pip install mypy
mypy src/ --ignore-missing-imports
```

### 11.2 User Documentation
Check:
- [ ] README.md comprehensive
- [ ] QUICKSTART.md exists
- [ ] USER_GUIDE.md detailed
- [ ] API documentation (if applicable)
- [ ] Troubleshooting guide
- [ ] Examples provided

### 11.3 Developer Documentation
Check:
- [ ] Architecture diagram
- [ ] Setup instructions
- [ ] Development workflow
- [ ] Testing guide
- [ ] Deployment guide

---

## CATEGORY 12: SECURITY AUDIT

### 12.1 API Security
Check:
- [ ] No API keys in code
- [ ] Rate limiting implemented
- [ ] Authentication required
- [ ] Input sanitization
- [ ] Output encoding

### 12.2 Data Security
Check:
- [ ] Passwords/tokens encrypted
- [ ] Database not publicly accessible
- [ ] No sensitive data in logs
- [ ] Secure file permissions
- [ ] HTTPS enforced

**Scan:**
```bash
# Security audit
bandit -r src/ -ll

# Check for common vulnerabilities
pip install safety
safety check
```

### 12.3 Privacy Compliance
Check:
- [ ] User data stored locally
- [ ] Data deletion capability
- [ ] No unauthorized data sharing
- [ ] Privacy policy (if public)
- [ ] GDPR considerations

---

## CATEGORY 13: DEPLOYMENT READINESS

### 13.1 Docker Configuration
Check:
- [ ] Dockerfile exists and builds
- [ ] docker-compose.yml (if applicable)
- [ ] Environment variables passed correctly
- [ ] Volumes configured
- [ ] Proper base image

**Test:**
```bash
# Build Docker image
docker build -t email-intelligence .

# Run container
docker run -p 8501:8501 email-intelligence
```

### 13.2 Production Configuration
Check:
- [ ] Debug mode off in production
- [ ] Proper logging levels
- [ ] Error reporting configured
- [ ] Monitoring setup
- [ ] Backup strategy

### 13.3 Scalability
Check:
- [ ] Can handle 10K+ emails
- [ ] Multi-user capability (if needed)
- [ ] Horizontal scaling possible
- [ ] Resource limits defined

---

## CATEGORY 14: LINTING & CODE STYLE

### 14.1 PEP 8 Compliance
Check:
- [ ] Proper indentation (4 spaces)
- [ ] Line length <120 characters
- [ ] Naming conventions followed
- [ ] Import order correct

**Run:**
```bash
# Lint code
pip install flake8 black isort

# Check style
flake8 src/ --max-line-length=120

# Auto-format
black src/
isort src/
```

### 14.2 Type Checking
Check:
- [ ] Type hints on all functions
- [ ] No type errors
- [ ] Proper use of Optional, List, Dict

**Run:**
```bash
mypy src/ --ignore-missing-imports --check-untyped-defs
```

---

## CATEGORY 15: FEATURE COMPLETENESS

### 15.1 Core Features Checklist
Verify each feature from original requirements:

**Gmail Integration:**
- [ ] OAuth 2.0 working
- [ ] All emails extracted
- [ ] Metadata complete
- [ ] Attachments handled

**Categorization:**
- [ ] 8+ categories defined
- [ ] Auto-categorization working
- [ ] 85%+ accuracy achieved
- [ ] Confidence scores present

**Embeddings & Search:**
- [ ] All emails embedded
- [ ] Semantic search working
- [ ] Results relevant
- [ ] Fast queries (<2s)

**RAG Pipeline:**
- [ ] Context retrieval accurate
- [ ] LLM responses quality
- [ ] Source citations
- [ ] Filters working

**UI:**
- [ ] Dashboard complete
- [ ] Chat interface functional
- [ ] Email browser working
- [ ] Analytics displaying
- [ ] Reports generating

### 15.2 Missing Features
Identify:
- [ ] What's not implemented
- [ ] What's partially implemented
- [ ] What's mocked/stubbed
- [ ] Priority for completion

---

## CATEGORY 16: BUGS & EDGE CASES

### 16.1 Known Issues
Check:
- [ ] Error handling for empty database
- [ ] Handling of malformed emails
- [ ] Large email handling (>1MB)
- [ ] Special characters in subject/body
- [ ] Timezone handling
- [ ] Concurrent access issues

### 16.2 Edge Cases Testing
Test:
- [ ] Email with no subject
- [ ] Email with no body
- [ ] Email with 100+ recipients
- [ ] Email with 10+ attachments
- [ ] Very old emails (10+ years)
- [ ] Emails in non-English languages

---

## OUTPUT FORMAT REQUIRED

For EACH issue found, provide in this exact format:

```markdown
## ISSUE #001

**Severity**: CRITICAL | HIGH | MEDIUM | LOW

**Category**: [Security | Performance | Code Quality | Feature | Bug]

**Title**: [Brief description]

**Description**:
[Detailed explanation of the issue]

**Impact**:
- What breaks
- User impact
- Data integrity impact

**Location**:
- File: `path/to/file.py`
- Line: 123-145
- Function: `function_name()`

**Current Code**:
```python
# Show problematic code
```

**Fix**:
```bash
# Commands to run (if applicable)
```

```python
# Fixed code
```

**Validation**:
```bash
# How to verify the fix
```

**Priority**: [Immediate | High | Medium | Low]

**Estimated Fix Time**: [X hours]

---
```

## FINAL DELIVERABLES

Create these markdown documents:

1. **`AUDIT_SUMMARY.md`**
   - Executive summary
   - Overall health score (0-100)
   - Critical issues count
   - Quick fixes vs long-term improvements

2. **`ISSUES_FOUND.md`**
   - All issues in format above
   - Grouped by severity
   - Prioritized fix order

3. **`SWOT_ANALYSIS.md`**
   - **Strengths**: What's working well
   - **Weaknesses**: What needs improvement
   - **Opportunities**: What could be added
   - **Threats**: What could break

4. **`FIX_PLAN.md`**
   - Day-by-day fix schedule
   - Commands to run
   - Testing after each fix
   - Deployment checklist

5. **`QUALITY_METRICS.md`**
   - Test coverage percentage
   - Code complexity scores
   - Performance benchmarks
   - Security score

---

## EXECUTION INSTRUCTIONS

1. **Run ALL commands provided** in each category
2. **Examine every file** in the codebase
3. **Test every feature** manually
4. **Be brutally honest** - flag even small issues
5. **Prioritize by impact** - not just severity
6. **Provide working fixes** - not just suggestions
7. **Assume production launch** is tomorrow

## CRITICAL: DO NOT SKIP

- OAuth token security check
- Database integrity verification
- Embedding count validation
- RAG accuracy testing
- Code duplication detection
- Error handling completeness
- Input validation gaps
- Performance bottlenecks
- Missing documentation
- Incomplete features

**START THE COMPREHENSIVE AUDIT NOW.**
```
---

# How to Use This Prompt

## Step 1: Save the Prompt
Copy the entire prompt above and save it as `AUDIT_PROMPT.md`
