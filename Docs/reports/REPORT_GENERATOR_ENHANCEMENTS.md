# Report Generator Enhancements

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

This document describes the new features added to the `ReportGenerator` class and `ExportService`.

## Overview

The report generation system has been enhanced with:
1. **Convenience methods** for common report types (weekly, monthly)
2. **AI-powered summaries** using Ollama
3. **Flexible markdown-based reports** (alternative to templates)
4. **HTML export functionality** for web viewing
5. **Enhanced action item detection** with keyword-based fallback

---

## New Methods

### 1. `generate_weekly_digest()`

Generate a weekly email digest for the last 7 days.

**Usage:**
```python
from src.reports.report_generator import ReportGenerator
from src.db.database import get_engine, get_session_local

engine = get_engine()
SessionLocal = get_session_local(engine)
session = SessionLocal()

generator = ReportGenerator(session)
weekly_report = generator.generate_weekly_digest()

session.close()
```

**Returns:** Markdown string with weekly digest including:
- Executive summary (AI-generated if Ollama available)
- Key statistics
- Category breakdown
- Top senders
- Key emails
- Action items

**Example:**
```python
report = generator.generate_weekly_digest()
print(report[:500])  # Preview first 500 characters
```

---

### 2. `generate_monthly_report()`

Generate a monthly email report for the last 30 days.

**Usage:**
```python
generator = ReportGenerator(session)
monthly_report = generator.generate_monthly_report()
```

**Returns:** Markdown string with comprehensive monthly report.

**Features:**
- Same structure as weekly digest but covers 30 days
- Includes AI summary (if available)
- More comprehensive statistics and trends

---

### 3. `generate_summary_report()`

Generate a flexible summary report for a custom date range.

**Usage:**
```python
from datetime import datetime, timedelta, timezone

end_date = datetime.now(timezone.utc)
start_date = end_date - timedelta(days=14)  # Last 2 weeks

# Optional: Filter by categories
categories = ["academic", "meeting"]

report = generator.generate_summary_report(
    start_date=start_date,
    end_date=end_date,
    categories=categories,  # Optional
    include_ai_summary=True  # Default: True
)
```

**Parameters:**
- `start_date` (datetime): Report start date (timezone-aware)
- `end_date` (datetime): Report end date (timezone-aware)
- `categories` (List[str], optional): Filter by specific categories
- `include_ai_summary` (bool, default: True): Include AI-generated summary

**Returns:** Markdown string with summary report.

**Differences from template-based reports:**
- Direct markdown generation (no templates required)
- More flexible for programmatic use
- Simpler structure, faster generation

---

### 4. `generate_category_deep_dive_report()`

Generate a detailed report focused on a specific category.

**Usage:**
```python
report = generator.generate_category_deep_dive_report("academic")
```

**Parameters:**
- `category` (str): Category name to analyze

**Returns:** Markdown string with:
- Category overview
- Top senders in this category
- Recent emails list
- Statistics

**Example:**
```python
# Generate deep dive for academic emails
academic_report = generator.generate_category_deep_dive_report("academic")

# Generate for meeting emails
meeting_report = generator.generate_category_deep_dive_report("meeting")
```

---

### 5. AI Summary Generation

The report generator can now include AI-powered executive summaries using Ollama.

**How it works:**
1. Analyzes top 10 most recent emails
2. Generates 3-4 sentence summary highlighting:
   - Main themes or topics
   - Important communications
   - Urgent items or deadlines

**Setup:**
```python
# Initialize with OllamaService (optional)
from src.llm.ollama_service import OllamaService

ollama_service = OllamaService()
generator = ReportGenerator(
    db_session=session,
    ollama_service=ollama_service  # Optional
)
```

**Fallback behavior:**
- If Ollama is not available, reports are generated without AI summary
- No errors thrown, graceful degradation

**Note:** Requires Ollama to be running and model downloaded (`ollama pull llama3.1:8b`)

---

## HTML Export

### `export_html()` in ExportService

Convert markdown reports to styled HTML for web viewing.

**Usage:**
```python
from src.reports.export_service import ExportService

export_service = ExportService()

# Export markdown to HTML
html_content = export_service.export_html(
    markdown_content=report_markdown,
    output_path="reports/weekly_digest.html"  # Optional
)
```

**Features:**
- Clean, responsive HTML styling
- Preserves markdown structure (tables, lists, headings)
- Includes inline CSS for standalone viewing
- Works without markdown package (basic fallback)

**Example:**
```python
# Generate weekly digest
report = generator.generate_weekly_digest()

# Export to HTML
html = export_service.export_html(
    markdown_content=report,
    output_path="reports/weekly_digest.html"
)

# HTML file saved and returned as string
print(f"HTML length: {len(html)} characters")
```

**HTML Styling:**
- Professional typography (system fonts)
- Responsive layout (max-width: 900px)
- Tables with alternating row colors
- Code blocks with syntax highlighting support
- Links styled in blue
- Clean spacing and margins

---

## Enhanced Action Item Detection

The report generator now includes keyword-based action item detection as a fallback.

**Keywords detected:**
- `deadline`, `due`, `submit`, `complete`, `respond`
- `rsvp`, `confirm`, `review`, `approve`, `action required`

**How it works:**
1. Scans email subject and body text
2. Flags emails containing action keywords
3. Includes in "Potential Action Items" section
4. Limited to top 10 most relevant

**Example output:**
```markdown
## 🎯 Potential Action Items

_Emails that may require your attention:_

- **Assignment Due Tomorrow** from professor@university.edu (Jan 15) - [Open](https://mail.google.com/...)
- **Please Confirm Your Attendance** from events@company.com (Jan 14) - [Open](https://mail.google.com/...)
```

**Note:** For more sophisticated extraction, use `ActionItemExtractor` with LLM.

---

## Integration Examples

### Complete Workflow: Generate and Export

```python
from src.reports.report_generator import ReportGenerator
from src.reports.export_service import ExportService
from src.db.database import get_db_session

# Use context manager for database session
with get_db_session() as session:
    # Initialize services
    generator = ReportGenerator(session)
    export_service = ExportService()
    
    # Generate weekly digest
    weekly_markdown = generator.generate_weekly_digest()
    
    # Export to multiple formats
    export_service.export_markdown(
        weekly_markdown,
        output_path="reports/weekly_digest.md"
    )
    
    export_service.export_html(
        weekly_markdown,
        output_path="reports/weekly_digest.html"
    )
    
    print("✅ Weekly digest generated and exported!")
```

### Batch Report Generation

```python
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Create reports directory
reports_dir = Path("reports")
reports_dir.mkdir(exist_ok=True)

with get_db_session() as session:
    generator = ReportGenerator(session)
    export_service = ExportService()
    
    # Generate multiple reports
    reports = {
        "weekly": generator.generate_weekly_digest(),
        "monthly": generator.generate_monthly_report(),
    }
    
    # Export all reports
    for name, markdown in reports.items():
        # Markdown
        export_service.export_markdown(
            markdown,
            output_path=str(reports_dir / f"{name}_digest.md")
        )
        
        # HTML
        export_service.export_html(
            markdown,
            output_path=str(reports_dir / f"{name}_digest.html")
        )
    
    print(f"✅ Generated {len(reports)} reports!")
```

### Custom Date Range Report

```python
from datetime import datetime, timedelta, timezone

with get_db_session() as session:
    generator = ReportGenerator(session)
    
    # Custom date range: last 14 days
    end_date = datetime.now(timezone.utc)
    start_date = end_date - timedelta(days=14)
    
    # Generate with specific categories
    report = generator.generate_summary_report(
        start_date=start_date,
        end_date=end_date,
        categories=["academic", "meeting"],  # Optional filter
        include_ai_summary=True
    )
    
    print(report)
```

---

## Testing

Run the test script to verify all features:

```bash
# Activate virtual environment
source venv/bin/activate

# Run test script
python scripts/test_report_generator.py
```

**What it tests:**
- ✅ Weekly digest generation
- ✅ Monthly report generation
- ✅ Category deep dive reports
- ✅ Summary report generation
- ✅ HTML export functionality
- ✅ AI summary generation (if Ollama available)

**Output:**
All reports saved to `reports/` directory:
- `weekly_digest.md` / `weekly_digest.html`
- `monthly_report.md`
- `category_{category}_deep_dive.md`
- `summary_report.md`

---

## Backward Compatibility

All new features are **backward compatible**:
- Existing template-based reports continue to work
- New methods are additions, not replacements
- No breaking changes to existing APIs
- Graceful fallbacks for optional dependencies

**Existing code continues to work:**
```python
# This still works (template-based)
report = generator.generate_report(
    report_type="weekly_summary",
    start_date=start_date,
    end_date=end_date
)

# New convenience method (markdown-based)
report = generator.generate_weekly_digest()
```

---

## Requirements

### Optional Dependencies

**For AI Summaries:**
- Ollama installed and running
- Model downloaded: `ollama pull llama3.1:8b`
- `OllamaService` available in `src.llm.ollama_service`

**For HTML Export:**
- `markdown` package (optional, has fallback)
  ```bash
  pip install markdown
  ```

**Core Requirements:**
- All features work without optional dependencies
- Graceful degradation if dependencies missing

---

## Performance Notes

**Markdown-based reports:**
- Faster generation (no template rendering)
- Suitable for programmatic use
- Good for batch processing

**Template-based reports:**
- More customizable via Jinja2 templates
- Better for complex formatting
- Recommended for UI integration

**AI Summaries:**
- Adds ~2-5 seconds per report (depends on Ollama)
- Can be disabled with `include_ai_summary=False`
- Useful for executive summaries

---

## Troubleshooting

### AI Summary Not Appearing

**Problem:** Reports show "_AI summary unavailable_"

**Solutions:**
1. Check if Ollama is running: `ollama list`
2. Verify model is downloaded: `ollama pull llama3.1:8b`
3. Check `OllamaService` initialization in logs
4. Try with `include_ai_summary=False` to disable

### HTML Export Issues

**Problem:** HTML export fails or produces basic HTML

**Solutions:**
1. Install markdown package: `pip install markdown`
2. Check that markdown content is valid
3. Verify output path is writable

### Database Connection Errors

**Problem:** `db_session cannot be None`

**Solutions:**
1. Always provide database session to `ReportGenerator`
2. Use context manager: `with get_db_session() as session:`
3. Ensure database file exists and is accessible

---

## Future Enhancements

Potential improvements:
- [ ] PDF export using reportlab/weasyprint
- [ ] Email-based report delivery
- [ ] Scheduled report generation
- [ ] Custom report templates
- [ ] Report caching for performance
- [ ] Multi-language support

---

## Related Documentation

- [Report Generator (Core)](../reports/REPORT_GENERATOR.md) - Template-based reports
- [Export Service](../reports/EXPORT_SERVICE.md) - Export functionality
- [Action Item Extraction](../reports/ACTION_ITEMS.md) - LLM-based extraction
- [UI Integration Guide](../ui/REPORTS_UI.md) - Streamlit integration

---

## Support

For issues or questions:
1. Check this documentation
2. Run test script: `python scripts/test_report_generator.py`
3. Check logs for error messages
4. Review existing code examples in `app.py`

---

**Last Updated:** 2026-01-17
**Version:** 2.0 (with enhancements)