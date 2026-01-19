# MailU - Complete Startup & Usage Guide

## 🚀 Quick Start Guide

This guide will help you run MailU with your real Gmail account, covering both frontend and backend setup.

---

## 📋 Prerequisites Checklist

Before starting, ensure you have:

- ✅ **Python 3.10+** (You have Python 3.14.2 ✓)
- ✅ **Virtual environment** activated
- ✅ **Database initialized** (✓ Already done)
- ✅ **OAuth token** (✓ token.json exists)
- ⚠️ **Ollama** (Optional, for chat/RAG features - currently not running)
- ✅ **Google Cloud credentials** in `.env` file

---

## 🔧 Step 1: Verify Setup

### 1.1 Activate Virtual Environment

```bash
cd /Users/ayushrai/MailU
source venv/bin/activate
```

### 1.2 Verify OAuth Token

```bash
python scripts/auth/verify_token.py
```

This will:
- Check if `token.json` exists (✓)
- Verify token is valid
- Test Gmail API connection
- Show your Gmail account info

**Expected output:**
- ✓ Token exists and is valid
- ✓ Gmail API connected
- Your email address and message counts

**⚠️ If token is expired/invalid:**
If you see "Token is invalid or expired", you need to re-authenticate:
1. Start backend server: `./scripts/auth/start_oauth_server.sh` (Terminal 1)
2. Open browser: `http://localhost:8080`
3. Complete Google consent screen
4. Token will be saved automatically
5. Stop backend (Ctrl+C) and verify again

---

## 🗄️ Step 2: Database Status

Database is already initialized with these tables:
- ✅ `emails` - Email data
- ✅ `attachments` - Attachment metadata
- ✅ `threads` - Email threads
- ✅ `categories` - Email categories
- ✅ `saved_searches` - Saved search queries
- ✅ `search_history` - Search history

If you need to reinitialize:
```bash
python src/db/migrations/create_tables.py
```

---

## 📧 Step 3: Extract Emails (If Needed)

**Important:** Before using the app, you need to fetch your emails from Gmail.

### Extract a Small Test Batch (Recommended First)

```bash
# Test with 10 emails first
python scripts/email_operations/fetch_full_emails.py --max 10
```

### Extract All Emails

Once verified, extract all emails:
```bash
# Replace 21403 with your actual message count
python scripts/email_operations/fetch_full_emails.py --max 21403

# Or extract all (may take time for large inboxes)
python scripts/email_operations/fetch_full_emails.py --max 999999
```

**What this does:**
- Connects to Gmail API
- Fetches emails with full content
- Parses and stores in SQLite database
- Generates embeddings for semantic search
- Categorizes emails automatically

**Progress:** The script shows progress with a progress bar.

---

## 🖥️ Step 4: Start Backend (FastAPI OAuth Server)

The backend runs the OAuth server for authentication. It also serves as a health check endpoint.

### Option A: Using the Script (Recommended)

```bash
./scripts/auth/start_oauth_server.sh
```

### Option B: Manual Start

```bash
# Activate virtual environment first
source venv/bin/activate

# Set environment variable for localhost OAuth
export OAUTHLIB_INSECURE_TRANSPORT=1

# Start server
cd backend
uvicorn main:app --host 0.0.0.0 --port 8080 --reload
```

**Server will start on:** `http://localhost:8080`

**Test health endpoint:**
```bash
curl http://localhost:8080/health
```

**Expected response:**
```json
{
  "status": "ok",
  "message": "OAuth server is running",
  "checks": {
    "oauth_server": "ok",
    "database": "ok",
    "ollama": "unknown",
    "chromadb": "unknown"
  }
}
```

**Note:** Keep this terminal window open while using the app.

---

## 🎨 Step 5: Start Frontend (Streamlit UI)

**Open a NEW terminal window** (keep backend running in the first one).

```bash
cd /Users/ayushrai/MailU
source venv/bin/activate
streamlit run app.py
```

**Streamlit will:**
- Start on `http://localhost:8501` (or next available port)
- Automatically open in your browser
- Show the MailU dashboard

**First Launch:**
- Click "🔄 Refresh Services" in the sidebar
- Wait for services to initialize
- Check status indicator (should show "✅ Services Ready")

---

## 🎯 Step 6: Using the Application

### Dashboard Tab 🏠

**View:**
- Total emails count
- Unread emails
- Category distribution charts
- Email volume over time
- Top senders

**Features:**
- Date range filtering
- Time unit selection (day/week/month)
- Interactive charts (hover for details)

### Browse Emails Tab 📧

**Search Options:**
- **Keyword Search:** Traditional text search
- **Semantic Search:** AI-powered meaning-based search (if embeddings available)

**Filters:**
- Categories (academic, promotional, etc.)
- Date range
- Sender email
- Read/Unread status
- Starred emails
- Emails with attachments

**Features:**
- Pagination (25/50/100 per page)
- Enhanced email cards with previews
- Related emails suggestions
- Saved searches

### Chat Tab 💬

**Note:** Requires Ollama to be running.

**To enable chat:**
1. Install Ollama: https://ollama.ai
2. Start Ollama: `ollama serve`
3. Pull Llama model: `ollama pull llama3.1`
4. Restart Streamlit app

**Features:**
- Ask questions about your emails
- Natural language queries
- RAG-powered responses
- Source citations

**Example questions:**
- "What emails did I receive from my university last week?"
- "Summarize all academic emails from this month"
- "Show me emails about payments"

### Reports Tab 📊

**Quick Actions:**
- Generate Weekly Digest
- Generate Monthly Report
- Generate Summary Report

**Custom Reports:**
- Daily Summary
- Weekly Summary
- Category Deep Dive
- Action Items
- Meeting Summary

**Export Options:**
- Markdown (.md)
- CSV (.csv)
- HTML (.html)
- PDF (.pdf)

---

## ⚠️ Troubleshooting

### Issue: ChromaDB Import Error

**Error:** `pydantic.v1.errors.ConfigError` with ChromaDB

**Cause:** Python 3.14 compatibility issue with ChromaDB's pydantic v1

**Impact:** Semantic search may not work, but the app still runs

**Workaround:** 
- Use keyword search instead
- Or downgrade to Python 3.11/3.12
- Wait for ChromaDB to release Python 3.14 compatible version

### Issue: Ollama Not Available

**Symptoms:**
- Chat tab shows error
- RAG features unavailable

**Solution:**
1. Install Ollama: `curl -fsSL https://ollama.ai/install.sh | sh`
2. Start service: `ollama serve`
3. Pull model: `ollama pull llama3.1`
4. Restart Streamlit app

**Note:** The app works without Ollama for browsing and reports.

### Issue: Database Connection Error

**Symptoms:**
- "Database not connected" error
- Services not ready

**Solution:**
```bash
# Verify database file exists
ls -lh data/mailu.db

# Reinitialize if needed
python src/db/migrations/create_tables.py
```

### Issue: OAuth Token Expired

**Symptoms:**
- Gmail API errors
- "Invalid credentials" errors

**Solution:**
1. Stop backend server
2. Run OAuth flow again:
   ```bash
   ./scripts/auth/start_oauth_server.sh
   # Visit http://localhost:8080 in browser
   ```
3. Complete Google consent screen
4. Token will be saved automatically

### Issue: Port Already in Use

**Symptoms:**
- "Address already in use" error

**Solution:**
```bash
# Find process using port 8080
lsof -i :8080

# Kill process (replace PID)
kill -9 <PID>

# Or use different port
uvicorn main:app --host 0.0.0.0 --port 8081
```

---

## 📱 Complete Usage Workflow

### First Time Setup:

1. ✅ Verify setup: `python scripts/auth/verify_token.py`
2. ✅ Extract emails: `python scripts/email_operations/fetch_full_emails.py --max 10` (test first)
3. ✅ Start backend: `./scripts/auth/start_oauth_server.sh` (Terminal 1)
4. ✅ Start frontend: `streamlit run app.py` (Terminal 2)
5. ✅ Browse dashboard and verify emails loaded
6. ✅ Extract all emails if test successful

### Daily Usage:

1. Start backend: `./scripts/auth/start_oauth_server.sh`
2. Start frontend: `streamlit run app.py`
3. Use the UI to browse, search, and generate reports

### Sync New Emails:

```bash
# Sync new emails since last fetch
python scripts/email_operations/sync_emails.py

# Or fetch specific date range
python scripts/email_operations/fetch_full_emails.py --after 2024-01-01
```

---

## 🔐 Security Notes

- **token.json** contains encrypted OAuth credentials
- Never commit `.env` or `token.json` to git
- Database files contain your email data - keep secure
- ChromaDB vectors stored in `data/chroma_data/`

---

## 📊 Application Status Indicators

### Backend Health Check:
```bash
curl http://localhost:8080/health
```

**Status meanings:**
- `ok` - Service working
- `degraded` - Some services unavailable (app still functional)
- `error` - Critical service failed

### Frontend Status:
- **✅ Services Ready** - All critical services initialized
- **⚠️ Services Not Ready** - Some services unavailable (check logs)

---

## 🎓 Next Steps

1. **Extract your emails** (see Step 3)
2. **Explore the dashboard** to see your email analytics
3. **Try semantic search** (if embeddings are generated)
4. **Generate reports** for insights
5. **Set up Ollama** for chat features (optional)

---

## 📝 Environment Variables Reference

Your `.env` file should contain:

```bash
# Gmail API (Required)
GOOGLE_CLIENT_ID=your_client_id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your_client_secret
GOOGLE_REDIRECT_URI=http://localhost:8080/callback

# Database (Optional - defaults shown)
DATABASE_URL=sqlite:///mailu.db

# LLM (Optional - for chat features)
OLLAMA_BASE_URL=http://localhost:11434
ANTHROPIC_API_KEY=

# Application (Optional)
ENVIRONMENT=development
SECRET_KEY=your_secret_key
LOG_LEVEL=INFO
```

---

## 🆘 Getting Help

If you encounter issues:

1. Check logs in `logs/app.log`
2. Verify OAuth token: `python scripts/auth/verify_token.py`
3. Check database: `python scripts/database/explore_database.py`
4. Review health endpoint: `curl http://localhost:8080/health`

---

**You're all set! Start exploring your emails with MailU! 🎉**
