# Day 9: Advanced Search & Filtering - Execution Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions
**Role**: You are a Senior Backend Developer and Search Specialist specializing in advanced search systems, filtering, and data retrieval optimization.

**System Context**: You are working on MailU. Day 8 completed report generation. Today's objective is to build advanced search and filtering system with multi-filter support, boolean operators, and smart search features.

**Execution Mode**: Follow this prompt systematically. Search quality is critical - make it fast and accurate. Each section must be completed, verified, and audited before proceeding.

**Quality Standard**: Production-ready search system with <1 second query time, multi-filter support, boolean operators, and smart features. Must be intuitive and powerful.

---

## Phase 1: Multi-Filter System (Hours 1-4)

### Implementation: Advanced Filtering
**Role**: Backend Developer
**Task**: Create multi-filter system

**File**: `src/search/advanced_filter.py`

**Requirements**:
- [ ] Create `AdvancedFilter` class with:
  - `__init__(db_session: Session)`: Initialize
  - `apply_filters(filters: Dict) -> Query`: Apply multiple filters
  - `combine_filters(filter_list: List[Dict], operator: str = "AND") -> Query`: Combine filters
- [ ] Filter types:
  - Category filter: Multiple categories (OR within, AND with others)
  - Date range: Start and end dates
  - Sender filter: Single or multiple senders
  - Keyword filter: Text search in subject/body
  - Read/unread filter: Boolean
  - Starred filter: Boolean
  - Label filter: Gmail labels
- [ ] Boolean operators:
  - AND: All filters must match
  - OR: Any filter matches
  - NOT: Exclude matching
  - Complex: (A AND B) OR (C AND D)
- [ ] Saved searches:
  - Store search queries in database
  - Table: `SavedSearch` (id, name, query_params, user_id)
  - Save/load functionality
- [ ] Filter presets:
  - "Unread": Unread emails only
  - "This week": Last 7 days
  - "Academic only": Category = academic
  - "Starred": Starred emails
  - Custom presets

**Verification Steps**:
1. [ ] Test single filters: Verify each filter works
2. [ ] Test filter combination: Verify AND/OR logic works
3. [ ] Test saved searches: Verify save/load works
4. [ ] Test presets: Verify all presets work
5. [ ] **AUDIT**: Verify filter logic is correct

---

## Phase 2: Smart Search Features (Hours 5-8)

### Implementation: Enhanced Search
**Role**: Backend Developer / ML Engineer
**Task**: Create smart search features

**File**: `src/search/smart_search.py`

**Requirements**:
- [ ] Autocomplete for senders:
  - Suggest senders as user types
  - Query database for matching senders
  - Use `st.selectbox()` with search
  - Show top 20 matches
- [ ] Category suggestions:
  - Suggest categories based on query
  - Use semantic similarity or keyword matching
  - Show relevant categories
- [ ] Related emails feature:
  - Show emails similar to selected email
  - Use semantic search with selected email as query
  - Display top 5 related emails
- [ ] Search history:
  - Track recent searches
  - Store in session state or database
  - Show recent searches dropdown
  - Allow quick re-search

**Verification Steps**:
1. [ ] Test autocomplete: Verify suggestions work
2. [ ] Test category suggestions: Verify relevant
3. [ ] Test related emails: Verify similar emails shown
4. [ ] Test search history: Verify history tracked
5. [ ] **AUDIT**: Verify smart features improve UX

---

## Phase 3: Attachment Handling (Hours 9-12)

### Implementation: Attachment Support
**Role**: Backend Developer
**Task**: Create attachment handling system

**File**: `src/services/attachment_service.py`

**Requirements**:
- [ ] Download attachments from Gmail:
  - Use Gmail API to download attachments
  - Method: `gmail_service.download_attachment(message_id, attachment_id)`
  - Handle different MIME types
- [ ] Store attachments locally:
  - Directory: `attachments/`
  - Organize by email_id or date
  - Store metadata in database
- [ ] Attachment viewer:
  - Preview images: Display in Streamlit
  - Preview PDFs: Use iframe or PDF viewer
  - Preview text files: Display content
  - Download button for all types
- [ ] Attachment search:
  - Search emails by attachment filename
  - Search by attachment type (MIME type)
  - Filter emails with attachments
  - Show attachment count per email

**File**: `app.py` (Attachment section)

**Requirements**:
- [ ] Add attachment viewer to email preview
- [ ] Show attachment list with preview/download
- [ ] Add attachment search filters

**Verification Steps**:
1. [ ] Test attachment download: Verify downloads work
2. [ ] Test attachment storage: Verify files stored correctly
3. [ ] Test attachment viewer: Verify previews work
4. [ ] Test attachment search: Verify search works
5. [ ] **AUDIT**: Verify attachment handling is complete

---

## End of Day Verification & Audit

### Search Quality Audit
**Role**: QA Engineer
**Tasks**:
1. [ ] Test all filters: Verify all work correctly
2. [ ] Test boolean operators: Verify logic correct
3. [ ] Test search performance: < 1 second per query
4. [ ] Test smart features: Verify all work

### Code Quality Audit
**Role**: Senior Code Reviewer
**Tasks**:
1. [ ] Run linter: `ruff check src/search/ src/services/attachment_service.py`
2. [ ] Fix all linting errors
3. [ ] Verify error handling comprehensive

### Documentation
**Role**: Technical Writer
**Tasks**:
1. [ ] Document search features
2. [ ] Document filter system
3. [ ] Update `README.md`
4. [ ] Update `development_timeline_task_goal.md` with Day 9 completion

### Git Commit
**Role**: Version Control Manager
**Tasks**:
1. [ ] Review changes: `git status`
2. [ ] Stage files: `git add src/search/ src/services/attachment_service.py app.py`
3. [ ] Commit: `git commit -m "Day 9: Advanced search, filtering, attachment handling"`

---

## Success Criteria

✅ **Day 9 Complete When**:
- [ ] Multi-filter system working
- [ ] Boolean operators working
- [ ] Smart search features working
- [ ] Attachment handling complete
- [ ] All code committed to git
