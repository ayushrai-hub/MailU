# Day 5: Ollama & RAG Integration - Execution Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions
**Role**: You are a Senior AI Engineer and RAG Specialist specializing in local LLM integration, retrieval-augmented generation, and conversational AI systems.

**System Context**: You are working on MailU. Days 1-4 completed Gmail integration, database storage, categorization, and semantic search. Today's objective is to integrate Ollama (local LLM), build RAG pipeline, and create conversational interface for email queries.

**Execution Mode**: Follow this prompt systematically. RAG quality is critical - test thoroughly with diverse queries. Each section must be completed, verified, and audited before proceeding.

**Quality Standard**: Production-ready RAG system with >90% answer relevance, proper context retrieval, and comprehensive error handling. Responses must be accurate and cite sources.

---

## Phase 1: Ollama Setup (Hours 1-2)

### Setup: Ollama Installation
**Role**: DevOps Engineer / AI Engineer
**Task**: Install and configure Ollama

**Requirements**:
- [ ] Install Ollama:
  - Mac: `curl -fsSL https://ollama.ai/install.sh | sh`
  - Linux: `curl -fsSL https://ollama.ai/install.sh | sh`
  - Windows: Download from ollama.ai
  - Verify: `ollama --version`
- [ ] Download Llama 3.1 8B model:
  - Command: `ollama pull llama3.1:8b`
  - Size: ~4.7GB (download time: 30-60 minutes, can run overnight)
  - Verify: `ollama list` shows model
- [ ] Test basic chat:
  - Command: `ollama run llama3.1:8b "Hello, how are you?"`
  - Verify: Model responds correctly
- [ ] Install Python client:
  - `pip install ollama`
  - Verify: `python -c "import ollama; print(ollama.__version__)"`

### Implementation: Ollama Service
**Role**: AI Engineer
**Task**: Create Ollama integration service

**File**: `src/llm/ollama_service.py`

**Requirements**:
- [ ] Create `OllamaService` class with:
  - `__init__(model_name: str = "llama3.1:8b", base_url: str = "http://localhost:11434")`: Initialize
  - `chat(messages: List[Dict], temperature: float = 0.7, max_tokens: int = 1000) -> str`: Chat completion
  - `generate(prompt: str, temperature: float = 0.7, max_tokens: int = 1000) -> str`: Simple generation
  - `stream_chat(messages: List[Dict], temperature: float = 0.7) -> Generator`: Streaming chat
- [ ] Connection handling:
  - Test Ollama server availability
  - Handle connection errors gracefully
  - Retry logic for transient failures
- [ ] Message format:
  - System message: Define AI role and behavior
  - User message: User query
  - Assistant message: Previous responses (for conversation)
- [ ] Error handling:
  - Ollama server not running
  - Model not found
  - Timeout errors
  - Invalid responses

**Verification Steps**:
1. [ ] Test connection: Verify Ollama server accessible
2. [ ] Test chat: Send test message, verify response
3. [ ] Test streaming: Verify streaming works
4. [ ] Test error handling: Stop Ollama, verify graceful error
5. [ ] **AUDIT**: Verify response quality is reasonable

---

## Phase 2: RAG Pipeline Development (Hours 3-5)

### Implementation: RAG Service
**Role**: AI Engineer / RAG Specialist
**Task**: Build RAG pipeline

**File**: `src/rag/rag_service.py`

**Requirements**:
- [ ] Create `RAGService` class with:
  - `__init__(semantic_search: SemanticSearch, ollama_service: OllamaService)`: Initialize
  - `query(user_query: str, k: int = 5, filters: Optional[Dict] = None) -> Dict`: Main RAG query
  - `query_with_context(user_query: str, context_emails: List[Dict], conversation_history: Optional[List[Dict]] = None) -> str`: Query with provided context
  - `retrieve_context(query: str, k: int = 5, filters: Optional[Dict] = None) -> List[Dict]`: Retrieve relevant emails
- [ ] Context retrieval:
  - Use `SemanticSearch` to find relevant emails
  - Retrieve top-k results (default: 5)
  - Apply filters if provided (category, date, etc.)
  - Format context for LLM prompt
- [ ] Prompt engineering:
  - System prompt: Define AI as email assistant
  - Context format: Include email subject, sender, date, and relevant text chunks
  - User query: Original user question
  - Instructions: Answer based only on provided context, cite sources
- [ ] Prompt template:
  ```
  You are an intelligent email assistant. Answer the user's question based ONLY on the provided email context.
  
  Context emails:
  {formatted_context}
  
  User question: {user_query}
  
  Instructions:
  - Answer based only on the provided emails
  - If information is not in the context, say "I don't have that information in your emails"
  - Cite specific emails by subject and sender
  - Be concise and accurate
  ```
- [ ] Response generation:
  - Call Ollama with formatted prompt
  - Extract answer from response
  - Include source citations (email IDs, subjects)
- [ ] Conversation history:
  - Maintain conversation context
  - Include previous Q&A in prompt
  - Limit history to last 5 exchanges

**File**: `src/rag/prompt_templates.py`

**Requirements**:
- [ ] Create prompt template system
- [ ] Templates for different query types:
  - General questions
  - Date-specific queries
  - Category-specific queries
  - Summary requests
- [ ] Context formatting function:
  - Format email list for prompt
  - Include: subject, sender, date, relevant text
  - Limit context length (max 2000 tokens)

**Verification Steps**:
1. [ ] Test context retrieval: Query "assignments", verify relevant emails retrieved
2. [ ] Test prompt generation: Verify prompt formatted correctly
3. [ ] Test RAG query: Ask question, verify answer references emails
4. [ ] Test conversation: Multi-turn conversation, verify context maintained
5. [ ] **AUDIT**: Manual review of 10 queries, verify >90% relevance

---

## Phase 3: RAG Optimization (Hours 6-8)

### Implementation: Search Optimization
**Role**: AI Engineer / ML Engineer
**Task**: Optimize RAG retrieval and response quality

**File**: `src/rag/rag_optimizer.py`

**Requirements**:
- [ ] Implement hybrid search:
  - Combine semantic search + keyword search
  - Keyword search: Use database full-text search
  - Merge and deduplicate results
  - Re-rank by relevance score
- [ ] Add cross-encoder re-ranking (optional):
  - Use smaller model to re-rank top 20 results
  - Improve precision of top results
  - Only if performance allows
- [ ] Tune retrieval parameters:
  - `top_k`: Number of emails to retrieve (default: 5, test 3-10)
  - `similarity_threshold`: Minimum similarity score (default: 0.5)
  - Test different values, measure relevance
- [ ] Optimize prompt engineering:
  - Test different prompt templates
  - A/B test prompt variations
  - Measure response quality
  - Keep best performing template
- [ ] Context optimization:
  - Limit context to most relevant chunks
  - Remove redundant information
  - Prioritize recent emails for time-sensitive queries

**Verification Steps**:
1. [ ] Test hybrid search: Compare semantic vs hybrid, verify improvement
2. [ ] Test parameter tuning: Try different top_k values, measure relevance
3. [ ] Test prompt variations: Compare response quality
4. [ ] **AUDIT**: Verify optimizations improve relevance

---

## Phase 4: RAG Testing (Hours 9-12)

### Implementation: Comprehensive Testing
**Role**: QA Engineer / AI Engineer
**Task**: Test RAG system thoroughly

**File**: `src/tests/test_rag_quality.py`

**Requirements**:
- [ ] Create test query set:
  - 20+ diverse questions:
    - "What emails mention assignments?"
    - "Summarize my academic emails"
    - "Find verification codes from last week"
    - "What meetings are scheduled?"
    - "Show me emails from professors"
    - "What promotional emails did I receive?"
  - Store in: `test_data/rag_test_queries.json`
- [ ] Create evaluation script:
  - Run each query through RAG system
  - Collect responses
  - Manual evaluation: Rate relevance (1-5 scale)
  - Calculate average relevance score
- [ ] Test edge cases:
  - Empty query
  - Very long query
  - Query with no matching emails
  - Query with ambiguous intent
  - Multi-hop queries (require multiple emails)
- [ ] Test conversation flow:
  - Multi-turn conversations
  - Context maintenance
  - Follow-up questions
- [ ] Generate test report:
  - Average relevance score
  - Per-query scores
  - Edge case handling
  - Recommendations for improvement

**Verification Steps**:
1. [ ] Run test suite: Execute all 20 test queries
2. [ ] Evaluate responses: Manual review, rate relevance
3. [ ] Calculate metrics: Average relevance should be >4.0/5.0
4. [ ] Test edge cases: Verify all handled gracefully
5. [ ] **AUDIT**: If relevance <4.0, identify issues and fix

**Success Criteria**:
- [ ] Average relevance ≥ 4.0/5.0 (80%+)
- [ ] All edge cases handled
- [ ] Conversation flow works
- [ ] Response time < 10 seconds per query

---

## End of Day Verification & Audit

### RAG Quality Audit
**Role**: AI Engineer / QA Engineer
**Tasks**:
1. [ ] Run test query set: 20 queries
2. [ ] Evaluate responses: Manual review, rate relevance
3. [ ] Verify citations: Responses should cite source emails
4. [ ] Test conversation: Multi-turn, verify context maintained
5. [ ] Identify improvements: Document areas for enhancement

### Code Quality Audit
**Role**: Senior Code Reviewer
**Tasks**:
1. [ ] Run linter: `ruff check src/llm/ src/rag/`
2. [ ] Fix all linting errors
3. [ ] Verify error handling comprehensive
4. [ ] Check prompt injection security (sanitize user input)
5. [ ] Verify logging is adequate

### Integration Testing
**Role**: QA Engineer
**Tasks**:
1. [ ] Test full pipeline: Query → Retrieve → Generate → Response
2. [ ] Test with diverse queries: Verify all work
3. [ ] Test performance: Response time < 10 seconds
4. [ ] Test error handling: Ollama down, invalid queries, etc.

### Documentation
**Role**: Technical Writer
**Tasks**:
1. [ ] Document RAG architecture
2. [ ] Document prompt templates
3. [ ] Document API usage
4. [ ] Update `README.md` with RAG info
5. [ ] Update `development_timeline_task_goal.md` with Day 5 completion

### Git Commit
**Role**: Version Control Manager
**Tasks**:
1. [ ] Review changes: `git status`
2. [ ] Stage files: `git add src/llm/ src/rag/ src/tests/test_rag_quality.py`
3. [ ] Commit: `git commit -m "Day 5: Ollama integration, RAG pipeline, conversational AI"`
4. [ ] Verify model files are NOT committed

---

## Success Criteria

✅ **Day 5 Complete When**:
- [ ] Ollama installed and tested
- [ ] RAG service implemented
- [ ] Context retrieval working
- [ ] Response generation working
- [ ] Test suite passing (relevance >80%)
- [ ] Conversation flow working
- [ ] Code quality: Linting passes, proper error handling
- [ ] All code committed to git

## Next Day Preparation
- [ ] Review Day 6 requirements (Thread Analysis & Summarization)
- [ ] Understand thread grouping logic
- [ ] Prepare for batch summarization

---

## Critical Notes
- **Ollama Performance**: Llama 3.1 8B runs on CPU but is slow (10-20 tokens/sec), GPU recommended if available
- **Model Download**: 4.7GB download, plan for 30-60 minutes or overnight
- **RAG Quality**: >90% relevance is target, but 80%+ is acceptable for MVP
- **Context Limits**: Keep context under 2000 tokens for best results
- **Citations**: Always cite source emails for transparency
- **Error Handling**: Ollama may be slow or unavailable, handle gracefully
