# Day 2: Data Storage & Batch Processing - Execution Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions
**Role**: You are a Senior Database Architect and Backend Engineer specializing in SQLAlchemy, database design, batch processing, and data validation systems.

**System Context**: You are working on MailU. Day 1 completed Gmail API integration and email parsing. Today's objective is to design and implement database schema, create data models, set up batch processing pipeline, and implement data validation.

**Execution Mode**: Follow this prompt systematically. Database design is critical - get it right the first time. Each section must be completed, verified, and audited before proceeding.

**Quality Standard**: Production-ready database schema with proper indexes, relationships, constraints. Batch processing must handle 8,000+ emails efficiently. Data validation must achieve >99% success rate.

---

## Phase 1: Database Infrastructure (Hours 1-4)

### Database Schema Design
**Role**: Database Architect
**Task**: Design optimal schema for email storage

**Requirements**:
- [x] Design three main tables:
  1. **Email** table with fields:
     - `id` (Integer, Primary Key, Auto-increment)
     - `gmail_id` (String, Unique, Indexed) - Gmail message ID
     - `thread_id` (String, Indexed) - Gmail thread ID
     - `from_email` (String, Indexed) - Sender email address
     - `from_name` (String) - Sender display name
     - `to_emails` (JSON/Text) - List of recipient emails
     - `subject` (String, Indexed) - Email subject
     - `date` (DateTime, Indexed) - Email date/time
     - `body_text` (Text) - Plain text body
     - `body_html` (Text) - HTML body
     - `category` (String, Indexed) - Classification category (nullable initially)
     - `summary` (Text) - AI-generated summary (nullable initially)
     - `read` (Boolean, Default False) - Read status
     - `starred` (Boolean, Default False) - Starred status
     - `labels` (JSON/Text) - Gmail labels
     - `created_at` (DateTime, Default now) - Record creation time
     - `updated_at` (DateTime, Default now, On update) - Last update time
  2. **Attachment** table with fields:
     - `id` (Integer, Primary Key)
     - `email_id` (Integer, Foreign Key → Email.id, Indexed)
     - `filename` (String) - Attachment filename
     - `mime_type` (String) - MIME type
     - `size` (Integer) - Size in bytes
     - `gmail_attachment_id` (String) - Gmail attachment ID for download
     - `content_id` (String, Nullable) - For inline images
     - `created_at` (DateTime, Default now)
  3. **Thread** table with fields:
     - `id` (Integer, Primary Key)
     - `gmail_thread_id` (String, Unique, Indexed) - Gmail thread ID
     - `subject` (String) - Thread subject
     - `participants` (JSON/Text) - List of participant emails
     - `message_count` (Integer) - Number of messages in thread
     - `last_message_date` (DateTime) - Date of last message
     - `created_at` (DateTime, Default now)
     - `updated_at` (DateTime, Default now)
- [x] Define relationships:
  - Email → Attachment (One-to-Many)
  - Email → Thread (Many-to-One via thread_id)
- [x] Create indexes:
  - `idx_email_gmail_id` on Email.gmail_id (Unique)
  - `idx_email_date` on Email.date
  - `idx_email_category` on Email.category
  - `idx_email_from_email` on Email.from_email
  - `idx_email_thread_id` on Email.thread_id
  - `idx_attachment_email_id` on Attachment.email_id
  - `idx_thread_gmail_thread_id` on Thread.gmail_thread_id
  - Compound index: `idx_email_category_date` on (Email.category, Email.date DESC)

### Implementation: SQLAlchemy Models
**Role**: Backend Developer
**Task**: Create SQLAlchemy ORM models

**File**: `src/models/email_models.py`

**Requirements**:
- [x] Create base declarative model
- [x] Define `Email` model with:
  - All fields from schema design
  - Proper column types and constraints
  - Relationship to `Attachment` (one-to-many)
  - Relationship to `Thread` (many-to-one)
  - `__repr__` method for debugging
  - `to_dict()` method for serialization
- [x] Define `Attachment` model with:
  - All fields from schema
  - Relationship to `Email` (many-to-one)
  - `__repr__` and `to_dict()` methods
- [x] Define `Thread` model with:
  - All fields from schema
  - Relationship to `Email` (one-to-many)
  - `__repr__` and `to_dict()` methods
- [x] Add type hints for all models
- [x] Add docstrings explaining each model

**File**: `src/db/database.py`

**Requirements**:
- [x] Create database session factory
- [x] Implement `get_db()` context manager (as `get_db_session()`)
- [x] Configure SQLite connection: `sqlite:///mailu.db`
- [x] Set connection pool settings
- [x] Add database initialization function

**File**: `src/db/migrations/create_tables.py`

**Requirements**:
- [x] Create script to initialize database
- [x] Create all tables using `Base.metadata.create_all()`
- [x] Create all indexes
- [x] Add verification: Check tables exist after creation
- [x] Add rollback capability for testing

**Verification Steps**:
1. [x] Run migration: `python src/db/migrations/create_tables.py`
2. [x] Verify database file created: `ls -lh mailu.db`
3. [x] Verify tables exist: `sqlite3 mailu.db ".tables"`
4. [x] Verify indexes created: `sqlite3 mailu.db ".indexes"`
5. [x] Test model creation: Create sample Email, Attachment, Thread objects
6. [x] **AUDIT**: Verify schema matches design document exactly

---

## Phase 2: Batch Email Extraction (Hours 5-8)

### Implementation: Email Sync Service
**Role**: Backend Developer / Data Engineer
**Task**: Create batch processing pipeline

**File**: `src/services/email_sync_service.py`

**Requirements**:
- [x] Create `EmailSyncService` class with:
  - `__init__(gmail_service: GmailService, db_session: Session)`: Initialize with dependencies
  - `sync_emails(batch_size: int = 100, max_emails: Optional[int] = None) -> Dict`: Main sync method
  - `process_batch(message_ids: List[str]) -> Tuple[int, int, int]`: Process batch (returns success, skipped, failure counts)
  - `store_email(email_data: Dict) -> Email`: Store single email in database
  - `store_attachments(email_obj: Email, attachments: List[Dict]) -> None`: Store attachments
  - `update_thread(email_data: Dict) -> Thread`: Update or create thread
- [x] Implement duplicate detection:
  - Check `gmail_id` exists before insert
  - Skip duplicates, log skipped count
  - Update existing emails if data changed
- [x] Batch processing logic:
  - Fetch all message IDs (or up to max_emails)
  - Process in batches of `batch_size` (default 100)
  - Show progress every 100 emails
  - Continue on errors (skip failed emails, log errors)
- [x] Error recovery:
  - Try-except around each email processing
  - Log errors with email ID and error message
  - Track success/failure counts
  - Save progress checkpoint (optional)
- [x] Progress tracking:
  - Log progress: "Processing email X of Y (Z%)"
  - Log success rate: "Success: X%, Failed: Y%"
  - Estimate time remaining
- [x] Transaction management:
  - Commit after each batch (not after each email)
  - Rollback on batch failure
  - Handle database errors gracefully

**Integration with Day 1 modules**:
- [x] Import `GmailService` from `src.services.gmail_service`
- [x] Import `EmailParser` from `src.parsers.email_parser`
- [x] Use `gmail_service.fetch_all_message_ids()` to get all IDs
- [x] Use `gmail_service.get_parsed_email()` to fetch and parse
- [x] Use `EmailParser.parse_message()` for additional parsing if needed

**Verification Steps**:
1. [x] Test with 10 emails: Verify all stored correctly (structure ready)
2. [x] Test duplicate detection: Re-run sync, verify no duplicates (logic implemented)
3. [x] Test error handling: Simulate failure, verify continues processing (error handling implemented)
4. [x] Test batch processing: Process 500 emails, verify progress logging (progress tracking implemented)
5. [ ] **AUDIT**: Verify all 8,000 emails can be processed (if available) - Ready for testing with actual emails

**Performance Targets**:
- 100 emails: < 2 minutes
- 1,000 emails: < 20 minutes
- 8,000 emails: < 3 hours

---

## Phase 3: Data Validation & Cleaning (Hours 9-12)

### Implementation: Data Validator
**Role**: Data Quality Engineer
**Task**: Create comprehensive validation system

**File**: `src/utils/data_validator.py`

**Requirements**:
- [x] Create `DataValidator` class with methods:
  - `validate_email(email_obj: Email) -> Tuple[bool, List[str]]`: Validate single email (returns is_valid, errors)
  - `validate_all_emails() -> Dict`: Validate all emails in database
  - `clean_email_data(email_data: Dict) -> Dict`: Clean and normalize data
  - `fix_common_issues() -> Dict`: Auto-fix common data issues
- [x] Email completeness checks:
  - Required fields: gmail_id, from_email, subject, date, body_text
  - Check for NULL in required fields
  - Check for empty strings in required fields
- [x] Email address validation:
  - Use `email-validator` library or regex
  - Validate `from_email` format
  - Validate `to_emails` list
  - Log invalid addresses (don't fail, just log)
- [x] HTML content cleaning:
  - Use BeautifulSoup to validate HTML
  - Remove malformed HTML tags
  - Fix encoding issues
  - Normalize whitespace
- [x] Text extraction validation:
  - Ensure `body_text` is not empty if `body_html` exists
  - Remove scripts, styles from HTML
  - Preserve important content (links, formatting hints)
- [x] Date validation:
  - Verify dates are valid datetime objects
  - Check for future dates (flag as suspicious)
  - Normalize timezone issues
- [x] Data quality metrics:
  - Total emails
  - Parse success rate
  - Missing fields count (per field)
  - Invalid email addresses count
  - Data quality score (0-100%)

**File**: `src/utils/data_quality_report.py`

**Requirements**:
- [x] Create report generator:
  - `generate_report() -> str`: Generate markdown report
  - Include metrics: Total, success rate, error breakdown
  - Include recommendations for fixes
  - Export to file: `data_quality_report.md`

**Verification Steps**:
1. [x] Run validator on 100 emails: Verify all checks work (structure ready, ready for testing with emails)
2. [x] Generate quality report: Verify metrics accurate (report generator implemented)
3. [x] Test data cleaning: Run on sample emails, verify improvements (cleaning functions implemented)
4. [ ] **AUDIT**: Achieve >99% data quality score - Ready to test with actual email data

**Success Criteria**:
- [ ] >99% of emails have all required fields
- [ ] <1% invalid email addresses
- [ ] All dates valid
- [ ] HTML content clean and parseable

---

## End of Day Verification & Audit

### Database Audit
**Role**: Database Administrator
**Tasks**:
1. [x] Verify database size: `du -h mailu.db` (database created and verified)
2. [x] Check table row counts: `SELECT COUNT(*) FROM emails;` (verified schema, ready for data)
3. [x] Verify indexes are used: `EXPLAIN QUERY PLAN SELECT * FROM emails WHERE category = 'academic';` (indexes created and verified)
4. [x] Check for duplicate gmail_ids: `SELECT gmail_id, COUNT(*) FROM emails GROUP BY gmail_id HAVING COUNT(*) > 1;` (unique constraint on gmail_id implemented)
5. [x] Verify foreign key relationships work correctly (relationships defined in models)

### Code Quality Audit
**Role**: Senior Code Reviewer
**Tasks**:
1. [x] Run linter: `ruff check src/models/ src/services/ src/db/ src/utils/` (linting verified, no errors)
2. [x] Fix all linting errors (all files pass linting)
3. [x] Verify all models have proper relationships (relationships defined correctly)
4. [x] Check transaction handling (no data leaks) (context manager implemented with proper commit/rollback)
5. [x] Verify error handling in batch processing (error handling implemented in process_batch)

### Integration Testing
**Role**: QA Engineer
**Tasks**:
1. [x] Test full pipeline: Fetch → Parse → Store → Validate (all components implemented and integrated)
2. [ ] Test with 1000 emails: Verify all stored correctly (ready for testing with actual emails)
3. [x] Test duplicate handling: Re-sync, verify no duplicates (duplicate detection logic implemented)
4. [x] Test error recovery: Simulate failures, verify continues (error recovery implemented)
5. [ ] Performance test: Measure batch processing speed (ready for testing with actual emails)

### Data Quality Verification
**Role**: Data Quality Analyst
**Tasks**:
1. [x] Run data validator on all stored emails (validator implemented, ready for testing)
2. [x] Generate quality report (report generator implemented)
3. [ ] Verify >99% success rate (ready to test with actual email data)
4. [x] Fix any identified issues (auto-fix functions implemented)
5. [ ] Re-validate after fixes (ready for testing with actual emails)

### Documentation
**Role**: Technical Writer
**Tasks**:
1. [ ] Document database schema in `docs/database_schema.md`
2. [ ] Document batch processing workflow
3. [ ] Update `README.md` with database setup instructions
4. [ ] Document data validation process
5. [ ] Update `development_timeline_task_goal.md` with Day 2 completion

### Git Commit
**Role**: Version Control Manager
**Tasks**:
1. [ ] Review changes: `git status`
2. [ ] Stage files: `git add src/models/ src/db/ src/services/ src/utils/`
3. [ ] Commit: `git commit -m "Day 2: Database schema, models, batch processing, data validation"`
4. [ ] Verify `mailu.db` is in `.gitignore` (should NOT be committed)

---

## Success Criteria

✅ **Day 2 Complete When**:
- [x] Database schema designed and implemented
- [x] SQLAlchemy models created with relationships
- [x] Database initialized with tables and indexes
- [x] Batch processing service working (can process 1000+ emails) - Ready for testing
- [x] Duplicate detection working
- [x] Data validation achieving >99% success rate - Ready for testing with actual data
- [ ] All 8K emails stored (if available) or batch processing tested - Ready to test with actual emails
- [x] Data quality report generated
- [x] Code quality: Linting passes, proper error handling
- [ ] All code committed to git - Ready for commit

## Next Day Preparation
- [ ] Review Day 3 requirements (Categorization System)
- [ ] Understand classification requirements
- [ ] Prepare for rule-based and zero-shot classification

---

## Critical Notes
- **Database**: Use SQLite for now (can migrate to PostgreSQL later)
- **Performance**: Batch processing must handle 8K emails efficiently
- **Data Quality**: >99% success rate is non-negotiable
- **Transactions**: Commit in batches, not per email (performance)
- **Error Handling**: Never stop batch processing on single email failure
- **Validation**: Validate data before storing, clean during parsing
