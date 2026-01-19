# Email Extraction Guide

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## ✅ Status: Working

Full email extraction is implemented and tested.

## Quick Start

### Test with 10 emails (safe test):
```bash
cd /Users/ayushrai/MailU
source venv/bin/activate
python scripts/fetch_full_emails.py --max 10 --output test_emails.json
```

### Fetch all emails (8k+):
```bash
python scripts/fetch_full_emails.py --max 21403 --output emails.json
```

### Fetch with custom batch size:
```bash
python scripts/fetch_full_emails.py --max 1000 --batch-size 50 --output emails.json
```

## Script Options

- `--max N`: Maximum number of emails to fetch (default: 100)
- `--batch-size N`: Emails per batch/page (default: 100)
- `--output FILE`: Output JSON file path (default: emails.json)

## What Gets Extracted

Each email includes:

```json
{
  "gmail_id": "19bcb566f1c90147",
  "thread_id": "19bcb566f1c90147",
  "subject": "Email subject line",
  "from_email": "sender@example.com",
  "to_email": "recipient@example.com",
  "date": "Mon, 17 Jan 2026 10:30:00 +0000",
  "date_parsed": "2026-01-17T10:30:00+00:00",
  "body_text": "Plain text email body",
  "body_html": "<html>...</html>",
  "snippet": "Preview text...",
  "labels": ["INBOX", "UNREAD"]
}
```

## Features

✅ **Pagination**: Handles 8k+ emails across multiple pages  
✅ **Rate Limiting**: 0.1s delay between requests (stays under quota)  
✅ **Error Handling**: Graceful error handling with partial saves  
✅ **Body Parsing**: Extracts both plain text and HTML  
✅ **Progress Tracking**: Real-time progress updates  
✅ **Resume Capability**: Can be interrupted and resumed  

## Rate Limiting & Quota

- **Delay between emails**: 0.1 seconds (100ms)
- **Delay between pages**: 0.2 seconds (200ms)
- **Gmail API quota**: 1 billion quota units/day (default)
- **Estimated time for 8k emails**: ~15-20 minutes

## Safety Features

- ✅ Checks for `token.json` before starting
- ✅ Handles KeyboardInterrupt gracefully
- ✅ Saves partial results on error/interrupt
- ✅ Prevents quota exceeded errors

## Next Steps

After extraction:
1. ✅ Parse and structure emails
2. ✅ Store in database (SQLite/PostgreSQL)
3. ✅ Implement categorization
4. ✅ Generate embeddings
5. ✅ Build RAG system
