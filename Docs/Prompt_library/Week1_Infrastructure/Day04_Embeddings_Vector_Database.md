# Day 4: Embeddings & Vector Database - Execution Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions
**Role**: You are a Senior ML Engineer and Vector Database Specialist specializing in semantic embeddings, vector similarity search, and RAG (Retrieval-Augmented Generation) systems.

**System Context**: You are working on MailU. Days 1-3 completed Gmail integration, database storage, and email categorization. Today's objective is to generate embeddings for all emails, set up ChromaDB vector database, and implement semantic search capabilities.

**Execution Mode**: Follow this prompt systematically. Embedding generation is computationally intensive - plan for 2-4 hours for 8K emails. Each section must be completed, verified, and audited before proceeding.

**Quality Standard**: Production-ready embedding pipeline with proper chunking, batch processing, and persistent storage. Semantic search must achieve >90% relevance.

---

## Phase 1: Sentence Transformers Setup (Hours 1-3)

### Setup: Embedding Model
**Role**: ML Engineer
**Task**: Set up sentence-transformers for embedding generation

**Requirements**:
- [ ] Install sentence-transformers:
  - `pip install sentence-transformers`
  - Verify: `python -c "import sentence_transformers; print(sentence_transformers.__version__)"`
- [ ] Download all-MiniLM-L6-v2 model:
  - Model: `sentence-transformers/all-MiniLM-L6-v2`
  - Size: ~80MB
  - Dimensions: 384
  - Verify download: Model files in cache
  - Test model: Generate embedding for sample text

### Implementation: Embedding Service
**Role**: ML Engineer
**Task**: Create embedding generation service

**File**: `src/embeddings/embedding_service.py`

**Requirements**:
- [ ] Create `EmbeddingService` class with:
  - `__init__(model_name: str = "all-MiniLM-L6-v2")`: Initialize model
  - `generate_embedding(text: str) -> np.ndarray`: Generate single embedding
  - `generate_embeddings_batch(texts: List[str], batch_size: int = 32) -> np.ndarray`: Batch generation
  - `get_embedding_dimension() -> int`: Return embedding dimension (384)
- [ ] Model initialization:
  - Load model: `SentenceTransformer(model_name)`
  - Set device (CPU/GPU if available)
  - Handle model loading errors
- [ ] Text preprocessing:
  - Clean text: Remove extra whitespace
  - Truncate if too long (model max: 512 tokens, ~2000 chars)
  - Handle empty text (return zero vector or skip)
- [ ] Batch processing:
  - Process in batches of 32 (optimal for most systems)
  - Show progress for large batches
  - Handle memory limits
- [ ] Error handling:
  - Model loading failures
  - Memory errors (reduce batch size)
  - Invalid input handling

**Verification Steps**:
1. [ ] Test model loading: Verify model loads successfully
2. [ ] Test single embedding: Generate embedding, verify shape (384,)
3. [ ] Test batch embedding: Generate for 10 texts, verify shape (10, 384)
4. [ ] Test performance: 100 texts should process in < 10 seconds
5. [ ] **AUDIT**: Verify embeddings are consistent (same text → same embedding)

---

## Phase 2: ChromaDB Setup (Hours 4-6)

### Setup: ChromaDB Installation
**Role**: Database Engineer
**Task**: Set up ChromaDB vector database

**Requirements**:
- [ ] Install ChromaDB:
  - `pip install chromadb`
  - Verify: `python -c "import chromadb; print(chromadb.__version__)"`
- [ ] Create persistent directory:
  - Path: `data/chroma_data/`
  - Verify directory exists: `mkdir -p data/chroma_data`
  - Verify write permissions

### Implementation: ChromaDB Service
**Role**: Database Engineer
**Task**: Create ChromaDB integration service

**File**: `src/vector_db/chroma_service.py`

**Requirements**:
- [ ] Create `ChromaService` class with:
  - `__init__(persist_directory: str = "data/chroma_data")`: Initialize client
  - `create_collection(name: str, metadata: Optional[Dict] = None) -> Collection`: Create collection
  - `get_collection(name: str) -> Collection`: Get existing collection
  - `add_embeddings(ids: List[str], embeddings: List[List[float]], metadatas: List[Dict], documents: List[str]) -> None`: Add embeddings
  - `query(query_embeddings: List[List[float]], n_results: int = 10, where: Optional[Dict] = None) -> Dict`: Query similar embeddings
  - `delete(ids: List[str]) -> None`: Delete embeddings
  - `get_collection_count(collection_name: str) -> int`: Get number of embeddings
- [ ] Client initialization:
  - Use persistent client: `chromadb.PersistentClient(path=persist_directory)`
  - Handle connection errors
- [ ] Collection setup:
  - Collection name: "emails"
  - Metadata: `{"hnsw:space": "cosine"}` (cosine similarity)
  - Create if not exists, get if exists
- [ ] Metadata schema:
  - `email_id`: Database email ID
  - `gmail_id`: Gmail message ID
  - `chunk_index`: Chunk number (for long emails)
  - `category`: Email category
  - `date`: Email date (ISO format)
  - `from_email`: Sender email
  - `subject`: Email subject (truncated)
- [ ] Document storage:
  - Store email text chunk in `documents` field
  - Useful for retrieval and display

**Verification Steps**:
1. [ ] Test client initialization: Verify client connects
2. [ ] Test collection creation: Create "emails" collection
3. [ ] Test add embeddings: Add 10 sample embeddings
4. [ ] Test query: Query for similar embeddings, verify results
5. [ ] Test persistence: Restart, verify data persists
6. [ ] **AUDIT**: Verify collection structure and metadata schema

---

## Phase 3: Batch Embedding Generation (Hours 7-11)

### Implementation: Email Chunking Strategy
**Role**: ML Engineer / Data Engineer
**Task**: Create email chunking for long emails

**File**: `src/embeddings/email_chunker.py`

**Requirements**:
- [ ] Create `EmailChunker` class with:
  - `chunk_email(email_text: str, max_tokens: int = 512, overlap: int = 50) -> List[Dict]`: Chunk email
  - `chunk_by_sentences(text: str, max_chunk_size: int = 500) -> List[str]`: Chunk by sentences
- [ ] Chunking strategy:
  - For emails < 2000 chars: Single chunk
  - For longer emails: Split into chunks of ~500 tokens
  - Overlap: 50 tokens between chunks (preserve context)
  - Preserve sentence boundaries (don't split mid-sentence)
- [ ] Chunk metadata:
  - `chunk_index`: Sequential chunk number
  - `chunk_text`: The actual text chunk
  - `total_chunks`: Total number of chunks for this email

### Implementation: Batch Embedding Pipeline
**Role**: ML Engineer / Data Engineer
**Task**: Generate embeddings for all emails

**File**: `src/services/embedding_pipeline.py`

**Requirements**:
- [ ] Create `EmbeddingPipeline` class with:
  - `__init__(embedding_service: EmbeddingService, chroma_service: ChromaService, db_session: Session)`: Initialize
  - `generate_all_embeddings(batch_size: int = 100, chunk_size: int = 512) -> Dict`: Main pipeline
  - `process_email_batch(emails: List[Email]) -> Tuple[int, int]`: Process batch (returns success, failure)
  - `store_embeddings(email: Email, chunks: List[Dict], embeddings: np.ndarray) -> None`: Store in ChromaDB
- [ ] Pipeline workflow:
  1. Fetch all emails from database (or uncategorized ones)
  2. For each email:
     - Extract text: `subject + " " + body_text`
     - Chunk if necessary (using EmailChunker)
     - Generate embeddings for all chunks
     - Store in ChromaDB with metadata
  3. Process in batches (100 emails at a time)
  4. Show progress and statistics
- [ ] Progress tracking:
  - Log: "Processing email X of Y (Z%)"
  - Log: "Generated N chunks, M embeddings"
  - Estimate time remaining
- [ ] Error handling:
  - Skip emails with empty text
  - Handle embedding generation errors
  - Continue on failures (log and skip)
  - Track success/failure counts
- [ ] Performance optimization:
  - Batch embedding generation (32 at a time)
  - Batch ChromaDB inserts (100 at a time)
  - Use multiprocessing if available (optional)

**Verification Steps**:
1. [ ] Test with 10 emails: Verify embeddings generated and stored
2. [ ] Test chunking: Verify long emails are chunked correctly
3. [ ] Test batch processing: Process 100 emails, verify progress
4. [ ] Test error handling: Simulate failures, verify continues
5. [ ] **AUDIT**: Verify all 8K emails processed (if available)
   - Expected: ~16K chunks (2 chunks per email average)
   - Verify ChromaDB count matches

**Performance Targets**:
- 100 emails: < 5 minutes
- 1,000 emails: < 50 minutes
- 8,000 emails: < 4 hours (one-time operation)

---

## Phase 4: Semantic Search (Hour 12)

### Implementation: Semantic Search Service
**Role**: ML Engineer / Backend Developer
**Task**: Create semantic search functionality

**File**: `src/search/semantic_search.py`

**Requirements**:
- [ ] Create `SemanticSearch` class with:
  - `__init__(embedding_service: EmbeddingService, chroma_service: ChromaService, db_session: Session)`: Initialize
  - `search(query: str, k: int = 10, filters: Optional[Dict] = None) -> List[Dict]`: Main search method
  - `search_by_category(query: str, category: str, k: int = 10) -> List[Dict]`: Search within category
  - `search_by_date_range(query: str, start_date: datetime, end_date: datetime, k: int = 10) -> List[Dict]`: Search in date range
- [ ] Search workflow:
  1. Generate embedding for query text
  2. Query ChromaDB with embedding
  3. Apply filters (category, date, etc.) if provided
  4. Retrieve top-k results
  5. Fetch full email data from database using email_id
  6. Return list of email dictionaries with similarity scores
- [ ] Result format:
  ```python
  {
    "email": Email object or dict,
    "similarity_score": float,
    "chunk_text": str,  # The chunk that matched
    "chunk_index": int
  }
  ```
- [ ] Filtering:
  - Category filter: `where={"category": "academic"}`
  - Date range: Use metadata filtering
  - Sender filter: `where={"from_email": "..."}`
- [ ] Ranking:
  - Sort by similarity score (descending)
  - Remove duplicates (same email_id)
  - Return top-k unique emails

**Verification Steps**:
1. [ ] Test basic search: Search "assignment due date", verify relevant results
2. [ ] Test with filters: Search with category filter, verify filtered
3. [ ] Test relevance: Manual review of 10 queries, verify >80% relevant
4. [ ] Test performance: Search should complete in < 1 second
5. [ ] **AUDIT**: Verify search results are semantically relevant

---

## End of Day Verification & Audit

### Embedding Quality Audit
**Role**: ML Engineer
**Tasks**:
1. [ ] Verify embedding dimensions: All embeddings should be 384-dimensional
2. [ ] Test embedding consistency: Same text → same embedding
3. [ ] Test similarity: Similar texts should have high cosine similarity
4. [ ] Sample check: Generate embeddings for 10 random emails, verify quality

### ChromaDB Audit
**Role**: Database Administrator
**Tasks**:
1. [ ] Verify collection count: `collection.count()` should match expected chunks
2. [ ] Verify metadata: Sample 10 embeddings, verify metadata correct
3. [ ] Test persistence: Restart, verify data still accessible
4. [ ] Check storage size: `du -sh data/chroma_data/` (should be reasonable)

### Search Quality Audit
**Role**: QA Engineer / ML Engineer
**Tasks**:
1. [ ] Test 20 diverse queries:
   - "emails about assignments"
   - "verification codes"
   - "meeting requests"
   - "academic emails from professors"
   - "promotional emails"
2. [ ] Manual relevance check: Review top 5 results for each query
3. [ ] Calculate relevance: Should be >90% relevant results
4. [ ] Test edge cases: Empty query, very long query, special characters

### Code Quality Audit
**Role**: Senior Code Reviewer
**Tasks**:
1. [ ] Run linter: `ruff check src/embeddings/ src/vector_db/ src/search/`
2. [ ] Fix all linting errors
3. [ ] Verify error handling comprehensive
4. [ ] Check memory usage (embedding generation can be memory-intensive)
5. [ ] Verify logging is adequate

### Integration Testing
**Role**: QA Engineer
**Tasks**:
1. [ ] Test full pipeline: Email → Chunk → Embed → Store → Search
2. [ ] Test with 1000 emails: Verify all processed
3. [ ] Test search performance: < 1 second per query
4. [ ] Test batch operations: Verify batch processing works

### Documentation
**Role**: Technical Writer
**Tasks**:
1. [ ] Document embedding generation process
2. [ ] Document ChromaDB setup and schema
3. [ ] Document semantic search API
4. [ ] Update `README.md` with embedding info
5. [ ] Update `development_timeline_task_goal.md` with Day 4 completion

### Git Commit
**Role**: Version Control Manager
**Tasks**:
1. [ ] Review changes: `git status`
2. [ ] Stage files: `git add src/embeddings/ src/vector_db/ src/search/`
3. [ ] Commit: `git commit -m "Day 4: Embedding generation, ChromaDB setup, semantic search"`
4. [ ] Verify `data/chroma_data/` is in `.gitignore` (should NOT be committed)

---

## Success Criteria

✅ **Day 4 Complete When**:
- [ ] Embedding service implemented and tested
- [ ] ChromaDB initialized and configured
- [ ] All 8K emails embedded and stored (if available)
- [ ] Semantic search working with >90% relevance
- [ ] Search performance < 1 second per query
- [ ] Code quality: Linting passes, proper error handling
- [ ] All code committed to git

## Next Day Preparation
- [ ] Review Day 5 requirements (Ollama & RAG Integration)
- [ ] Understand RAG pipeline architecture
- [ ] Prepare for LLM integration

---

## Critical Notes
- **Embedding Generation**: This is a one-time operation, plan for 2-4 hours for 8K emails
- **Chunking**: Long emails must be chunked (model limit: 512 tokens)
- **Storage**: ChromaDB data can be large (~2GB for 8K emails), ensure disk space
- **Performance**: Batch processing is critical for performance
- **Memory**: Embedding generation uses significant RAM, monitor usage
- **Search Quality**: >90% relevance is target, but 85%+ is acceptable for MVP
