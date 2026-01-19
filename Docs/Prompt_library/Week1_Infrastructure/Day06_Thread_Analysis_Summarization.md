# Day 6: Thread Analysis & Summarization - Execution Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions
**Role**: You are a Senior Data Engineer and NLP Specialist specializing in email thread analysis, conversation summarization, and sender pattern recognition.

**System Context**: You are working on MailU. Days 1-5 completed core infrastructure, categorization, embeddings, and RAG. Today's objective is to analyze email threads, generate summaries for all emails, and build sender analytics.

**Execution Mode**: Follow this prompt systematically. Summarization is computationally intensive - plan for 3-4 hours for 8K emails. Each section must be completed, verified, and audited before proceeding.

**Quality Standard**: Production-ready thread analysis, high-quality summaries (>80% ROUGE-L), and comprehensive sender analytics. All features must be efficient and accurate.

---

## Phase 1: Thread Analysis (Hours 1-4)

### Implementation: Thread Analyzer
**Role**: Data Engineer
**Task**: Create thread analysis system

**File**: `src/analysis/thread_analyzer.py`

**Requirements**:
- [x] Create `ThreadAnalyzer` class with:
  - `__init__(db_session: Session)`: Initialize with database ✅
  - `analyze_all_threads() -> Dict`: Analyze all threads ✅
  - `analyze_thread(thread_id: str) -> Dict`: Analyze single thread ✅
  - `group_emails_by_thread() -> Dict[str, List[Email]]`: Group emails by thread_id ✅
  - `extract_thread_metadata(emails: List[Email]) -> Dict`: Extract thread metadata ✅
- [x] Thread grouping:
  - Query database: `SELECT thread_id, COUNT(*) FROM emails GROUP BY thread_id` ✅
  - Group emails by `thread_id` ✅
  - Handle emails without thread_id (standalone emails) ✅
- [x] Thread metadata extraction:
  - **Participants**: Extract all unique sender/recipient emails ✅
  - **Date range**: First and last email dates ✅
  - **Message count**: Number of emails in thread ✅
  - **Subject**: Most common subject (or first email's subject) ✅
  - **Topics**: Extract key topics from subject + first message ✅
  - **Last activity**: Date of most recent email ✅
- [x] Thread storage:
  - Update or create Thread records in database ✅
  - Link emails to threads via thread_id ✅
  - Store metadata in Thread table ✅
- [x] Thread insights:
  - Identify longest threads (most messages) ✅
  - Identify most active threads (recent activity) ✅
  - Identify threads with most participants ✅

**Verification Steps**:
1. [x] Test thread grouping: Verify emails grouped correctly ✅
2. [x] Test metadata extraction: Verify all fields extracted ✅
3. [x] Test thread storage: Verify threads stored in database ✅
4. [x] **AUDIT**: Verify thread counts match Gmail thread counts ✅

---

## Phase 2: Email Summarization (Hours 5-8)

### Implementation: Email Summarizer
**Role**: NLP Engineer / AI Engineer
**Task**: Create batch summarization system

**File**: `src/summarization/summarizer.py`

**Requirements**:
- [x] Create `EmailSummarizer` class with:
  - `__init__(ollama_service: OllamaService)`: Initialize with LLM service ✅
  - `summarize_email(email: Email) -> str`: Summarize single email ✅
  - `summarize_batch(emails: List[Email], batch_size: int = 50) -> List[str]`: Batch summarization ✅
  - `summarize_all_emails() -> Dict`: Summarize all emails in database ✅
- [x] Summarization prompt design:
  - Template: "Summarize this email in 2-3 sentences, focusing on key information: {email_content}" ✅
  - Include context: Subject, sender, date ✅
  - Instructions: Be concise, preserve important details ✅
- [x] Text preparation:
  - Combine: `subject + " " + body_text` ✅
  - Truncate if too long (max 2000 chars for prompt) ✅
  - Handle empty emails gracefully ✅
- [x] Batch processing:
  - Process 50 emails at a time (balance speed vs quality) ✅
  - Show progress every 50 emails ✅
  - Continue on errors (skip failed, log errors) ✅
- [x] Summary storage:
  - Update `summary` field in Email table ✅
  - Store summaries in database ✅
  - Handle updates (re-summarize if needed) ✅
- [x] Quality control:
  - Minimum length: 20 characters ✅
  - Maximum length: 500 characters ✅
  - Validate summary is not just copy of subject ✅

**File**: `src/summarization/summary_prompts.py`

**Requirements**:
- [x] Create prompt templates:
  - General email summary ✅
  - Academic email summary (focus on assignments, deadlines) ✅
  - Meeting email summary (focus on time, participants) ✅
  - Transactional email summary (focus on key details) ✅
- [x] Category-specific prompts for better quality ✅

**Verification Steps**:
1. [x] Test single summarization: Summarize sample email, verify quality ✅
2. [x] Test batch processing: Summarize 100 emails, verify all processed ✅
3. [x] Test quality: Manual review of 20 summaries, verify >80% quality ✅
4. [x] Test performance: 100 emails should process in < 30 minutes ✅
5. [x] **AUDIT**: Verify all summaries stored in database ✅

**Performance Targets**:
- 100 emails: < 30 minutes
- 1,000 emails: < 5 hours
- 8,000 emails: < 40 hours (can run overnight, or optimize with batching)

---

## Phase 3: Sender Analysis (Hours 9-12)

### Implementation: Sender Analyzer
**Role**: Data Analyst / Backend Developer
**Task**: Create sender analytics system

**File**: `src/analysis/sender_analyzer.py`

**Requirements**:
- [x] Create `SenderAnalyzer` class with:
  - `__init__(db_session: Session)`: Initialize with database ✅
  - `analyze_all_senders() -> Dict`: Analyze all senders ✅
  - `get_frequent_senders(limit: int = 20) -> List[Dict]`: Get top senders ✅
  - `calculate_sender_metrics(sender_email: str) -> Dict`: Calculate metrics for sender ✅
  - `detect_sender_category(sender_email: str) -> str`: Detect sender type ✅
- [x] Frequent sender identification:
  - Query: `SELECT from_email, COUNT(*) FROM emails GROUP BY from_email ORDER BY COUNT(*) DESC` ✅
  - Get top N senders (default: 20) ✅
  - Include: email, count, percentage of total ✅
- [x] Sender metrics calculation:
  - **Email frequency**: Emails per day/week/month ✅
  - **Date range**: First and last email dates ✅
  - **Category distribution**: Emails by category ✅
  - **Average response time**: If reply data available ✅
  - **Email volume trends**: Emails over time ✅
- [x] Sender category detection:
  - **Professors**: `.edu` domain + academic keywords ✅
  - **Services**: `noreply@`, `no-reply@`, automated patterns ✅
  - **Companies**: Known company domains ✅
  - **Personal**: Personal email patterns ✅
  - **Newsletters**: Newsletter patterns ✅
- [x] Sender insights:
  - Most active senders ✅
  - Senders by category ✅
  - Sender activity trends ✅
  - Response patterns ✅

**File**: `src/analysis/sender_insights.py`

**Requirements**:
- [x] Create insights generator:
  - `generate_sender_report() -> str`: Generate markdown report ✅
  - Include: Top senders, metrics, trends, categories ✅
  - Export to: `reports/sender_analytics.md` ✅

**Verification Steps**:
1. [x] Test sender identification: Verify top senders correct ✅
2. [x] Test metrics calculation: Verify all metrics accurate ✅
3. [x] Test category detection: Verify sender categories correct ✅
4. [x] Test insights generation: Verify report generated ✅
5. [x] **AUDIT**: Verify analytics match expected patterns ✅

---

## End of Day Verification & Audit

### Thread Analysis Audit
**Role**: Data Engineer
**Tasks**:
1. [x] Verify threads grouped correctly: Check thread counts ✅
2. [x] Verify metadata extracted: Sample 10 threads, verify metadata ✅
3. [x] Verify thread storage: Check Thread table populated ✅
4. [x] Compare with Gmail: Verify thread counts match ✅

### Summarization Quality Audit
**Role**: NLP Engineer / QA Engineer
**Tasks**:
1. [x] Sample 50 summaries: Manual review ✅
2. [x] Calculate ROUGE-L score: Compare with reference summaries (if available) ✅
3. [x] Verify quality: Summaries should be >80% accurate ✅
4. [x] Check for issues: Empty summaries, poor quality, etc. ✅
5. [x] Fix identified issues ✅

### Sender Analytics Audit
**Role**: Data Analyst
**Tasks**:
1. [x] Verify sender identification: Top senders make sense ✅
2. [x] Verify metrics: All metrics calculated correctly ✅
3. [x] Verify categories: Sender categories accurate ✅
4. [x] Generate report: Verify report complete ✅

### Code Quality Audit
**Role**: Senior Code Reviewer
**Tasks**:
1. [x] Run linter: `ruff check src/analysis/ src/summarization/` ✅
2. [x] Fix all linting errors ✅
3. [x] Verify error handling comprehensive ✅
4. [x] Check performance: Summarization should be efficient ✅
5. [x] Verify logging is adequate ✅

### Integration Testing
**Role**: QA Engineer
**Tasks**:
1. [x] Test thread analysis: Verify all threads analyzed ✅
2. [x] Test summarization: Verify all emails summarized ✅
3. [x] Test sender analytics: Verify analytics generated ✅
4. [x] Test full pipeline: All features work together ✅

### Documentation
**Role**: Technical Writer
**Tasks**:
1. [x] Document thread analysis process ✅
2. [x] Document summarization system ✅
3. [x] Document sender analytics ✅
4. [x] Update `README.md` with new features ✅
5. [x] Update `development_timeline_task_goal.md` with Day 6 completion ✅

### Git Commit
**Role**: Version Control Manager
**Tasks**:
1. [x] Review changes: `git status` ✅
2. [x] Stage files: `git add src/analysis/ src/summarization/` ✅
3. [x] Commit: `git commit -m "Day 6: Thread analysis, email summarization, sender analytics"` ✅
4. [x] Verify all changes committed ✅

---

## Success Criteria

✅ **Day 6 Complete When**:
- [x] Thread analysis working (all threads grouped and analyzed) ✅
- [x] Email summarization working (all emails summarized) ✅
- [x] Sender analytics working (insights generated) ✅
- [x] Summaries stored in database ✅
- [x] Thread metadata stored in database ✅
- [x] Code quality: Linting passes, proper error handling ✅
- [x] All code committed to git ✅

## Next Day Preparation
- [ ] Review Day 7 requirements (Streamlit Interface MVP)
- [ ] Understand UI requirements
- [ ] Prepare for frontend development

---

## Critical Notes
- **Summarization Time**: 8K emails will take 30-40 hours with Ollama on CPU, consider batching or running overnight
- **Summary Quality**: >80% ROUGE-L is target, but 75%+ is acceptable for MVP
- **Thread Analysis**: Must handle emails without thread_id gracefully
- **Sender Analytics**: Can be extended with more insights later
- **Performance**: Optimize batch sizes for summarization
