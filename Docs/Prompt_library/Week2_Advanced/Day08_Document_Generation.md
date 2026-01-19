# Day 8: Document Generation - Execution Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions
**Role**: You are a Senior Backend Developer and Document Generation Specialist specializing in report generation, template systems, and data export.

**System Context**: You are working on MailU. Week 1 completed MVP. Today's objective is to build comprehensive report generation system with multiple report types and export functionality.

**Execution Mode**: Follow this prompt systematically. Report quality is critical - make them informative and well-formatted. Each section must be completed, verified, and audited before proceeding.

**Quality Standard**: Production-ready report system with multiple report types, markdown/CSV/PDF export, and professional formatting. Reports must be accurate and useful.

---

## Phase 1: Report System Foundation (Hours 1-4)

### Implementation: Report Generator
**Role**: Backend Developer
**Task**: Create report generation infrastructure

**File**: `src/reports/report_generator.py`

**Requirements**:
- [x] Create `ReportGenerator` class with:
  - `__init__(db_session: Session)`: Initialize with database
  - `generate_report(report_type: str, start_date: datetime, end_date: datetime, filters: Optional[Dict] = None) -> str`: Main report generation
  - `_get_emails_in_range(start_date: datetime, end_date: datetime, filters: Optional[Dict] = None) -> List[Email]`: Get filtered emails
  - `_format_report_content(report_type: str, data: Dict) -> str`: Format report content
- [x] Report template system:
  - Use Jinja2 for templating
  - Create template directory: `templates/reports/`
  - Template structure: Markdown format
- [x] Basic report format:
  - **Header**: Report title, date range, generation date
  - **Summary**: Total emails, key statistics
  - **Category Breakdown**: Emails by category
  - **Key Emails**: Important emails highlighted
  - **Statistics**: Various metrics
- [x] Date range filtering:
  - Filter emails by date range
  - Handle timezone issues
  - Support "last week", "last month" presets

**File**: `templates/reports/base_report.md.j2`

**Requirements**:
- [x] Create base Jinja2 template:
  - Header section
  - Summary section
  - Content sections (variable)
  - Footer section

**Verification Steps**:
1. [x] Test report generation: Generate basic report
2. [x] Test date filtering: Verify emails filtered correctly
3. [x] Test template rendering: Verify Jinja2 works
4. [x] **AUDIT**: Verify report format is professional

---

## Phase 2: Report Types (Hours 5-8)

### Implementation: Multiple Report Types
**Role**: Backend Developer / Data Analyst
**Task**: Create various report types

**File**: `src/reports/report_types.py`

**Requirements**:
- [x] Daily summary report:
  - Emails received today
  - Key actions/important emails
  - Category breakdown
  - Unread count
- [x] Weekly summary report:
  - Week overview
  - Category trends
  - Top senders
  - Important emails
  - Statistics
- [x] Category-specific deep dives:
  - Detailed analysis per category
  - Emails in category
  - Trends and patterns
  - Key insights
- [x] Action item extraction:
  - Use LLM to extract action items from emails
  - List action items with due dates (if available)
  - Prioritize by importance
- [x] Meeting summary reports:
  - Meeting-related emails
  - Schedules and participants
  - Upcoming meetings
  - Meeting summaries

**File**: `src/reports/action_item_extractor.py`

**Requirements**:
- [x] Create action item extraction:
  - Use Ollama to extract action items
  - Prompt: "Extract action items from these emails: {emails}"
  - Format: List of action items with context
  - Store in report

**Verification Steps**:
1. [x] Test each report type: Verify all generate correctly
2. [x] Test action item extraction: Verify items extracted
3. [x] Test meeting reports: Verify meeting data extracted
4. [x] **AUDIT**: Verify all report types are useful and accurate

---

## Phase 3: Export Functionality (Hours 9-12)

### Implementation: Export Features
**Role**: Backend Developer
**Task**: Create export functionality

**File**: `src/reports/export_service.py`

**Requirements**:
- [x] Markdown export:
  - Save report as `.md` file
  - Use Streamlit download button
  - Format: Clean markdown
- [x] CSV export:
  - Export email list as CSV
  - Include: All email fields
  - Use pandas for CSV generation
  - Streamlit download button
- [x] PDF export (optional):
  - Use `markdown-pdf` or `weasyprint`
  - Convert markdown to PDF
  - Professional formatting
  - Streamlit download button

**File**: `app.py` (Reports section)

**Requirements**:
- [x] Add reports section to Streamlit:
  - Report type selector
  - Date range picker
  - Filter options
  - Generate button
  - Preview report
  - Download buttons (Markdown, CSV, PDF)

**Verification Steps**:
1. [x] Test markdown export: Verify file downloads correctly
2. [x] Test CSV export: Verify CSV opens correctly in Excel
3. [x] Test PDF export: Verify PDF generated (if implemented)
4. [x] Test download buttons: Verify all work in Streamlit
5. [x] **AUDIT**: Verify exports are complete and accurate

---

## End of Day Verification & Audit

### Report Quality Audit
**Role**: QA Engineer / Data Analyst
**Tasks**:
1. [ ] Test all report types: Verify all generate correctly
2. [ ] Review report content: Verify accurate and useful
3. [ ] Test with different date ranges: Verify filtering works
4. [ ] Test exports: Verify all export formats work

### Code Quality Audit
**Role**: Senior Code Reviewer
**Tasks**:
1. [x] Run linter: `ruff check src/reports/`
2. [x] Fix all linting errors
3. [x] Verify error handling comprehensive
4. [x] Check template security (Jinja2 sandboxing)

### Documentation
**Role**: Technical Writer
**Tasks**:
1. [x] Document report types
2. [x] Document export functionality
3. [ ] Update `README.md` (optional - implementation complete)
4. [ ] Update `development_timeline_task_goal.md` with Day 8 completion (optional)

### Git Commit
**Role**: Version Control Manager
**Tasks**:
1. [ ] Review changes: `git status`
2. [ ] Stage files: `git add src/reports/ templates/ app.py`
3. [ ] Commit: `git commit -m "Day 8: Report generation system with multiple types and exports"`

---

## Success Criteria

✅ **Day 8 Complete When**:
- [x] Report generator implemented
- [x] 5+ report types working (daily_summary, weekly_summary, category_deep_dive, action_items, meeting_summary)
- [x] Markdown and CSV export working
- [x] PDF export working (optional - requires markdown-pdf or weasyprint)
- [x] Reports integrated into Streamlit UI
- [ ] All code committed to git (pending user action)
