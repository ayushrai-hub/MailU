# 🚀 How to Run MailU - Complete Instructions

## 📋 Current Status

✅ **Environment Setup:**
- Python 3.14.2 installed
- Virtual environment ready
- Dependencies installed (with minor ChromaDB compatibility warning)
- Database initialized with all tables
- `.env` file configured
- `token.json` exists

⚠️ **Action Required:**
- OAuth token is expired/invalid - needs re-authentication
- Ollama not running (optional, for chat features)

---

## 🎯 Quick Start (3 Steps)

### Step 1: Re-authenticate Gmail (Required First Time)

Your OAuth token is expired. You need to authenticate again:

```bash
# Terminal 1 - Start backend server
cd /Users/ayushrai/MailU
source venv/bin/activate
./scripts/auth/start_oauth_server.sh
```

**In your browser:**
1. Open: `http://localhost:8080`
2. Complete Google consent screen
3. Allow MailU to access your Gmail
4. You'll see "✅ OAuth Successful!" message
5. **Stop the backend server** (Ctrl+C in Terminal 1)

**Verify authentication:**
```bash
python scripts/auth/verify_token.py
```

You should see:
- ✓ Token exists and is valid
- ✓ Gmail API connected
- Your email address

---

### Step 2: Start Backend Server (Terminal 1)

```bash
cd /Users/ayushrai/MailU
source venv/bin/activate
./scripts/auth/start_oauth_server.sh
```

**Keep this terminal open!**

Server runs on: `http://localhost:8080`

**Test it works:**
```bash
curl http://localhost:8080/health
```

You should see a JSON response with service status.

---

### Step 3: Start Frontend UI (Terminal 2)

**Open a NEW terminal window:**

```bash
cd /Users/ayushrai/MailU
source venv/bin/activate
streamlit run app.py
```

**Streamlit will:**
- Start on `http://localhost:8501`
- Automatically open in your browser
- Show the MailU dashboard

**First time setup in UI:**
1. Click "🔄 Refresh Services" in sidebar
2. Wait for services to initialize
3. Status should show "✅ Services Ready"

---

## 📧 Step 4: Extract Your Emails (First Time Only)

Before using the app, you need to fetch your emails from Gmail:

### Test with Small Batch (Recommended First)

```bash
# Terminal 3 - Extract 10 emails to test
cd /Users/ayushrai/MailU
source venv/bin/activate
python scripts/email_operations/fetch_full_emails.py --max 10
```

**What happens:**
- Connects to Gmail API
- Fetches 10 emails with full content
- Parses and stores in database
- Generates embeddings for search
- Categorizes emails automatically

**Check results:**
- Open Streamlit UI (should be running in Terminal 2)
- Go to Dashboard tab
- You should see 10 emails

### Extract All Emails (After Testing)

Once verified, extract all emails:

```bash
# Get your total email count first (optional)
python scripts/auth/verify_token.py

# Then extract all (replace 21403 with your actual count, or use a large number)
python scripts/email_operations/fetch_full_emails.py --max 21403
```

**Or extract unlimited:**
```bash
python scripts/email_operations/fetch_full_emails.py --max 999999
```

**Time:** May take several minutes for large inboxes. Progress bar shows status.

---

## 🎨 Using the Application

### Dashboard Tab 🏠

**View analytics:**
- Total emails count
- Unread emails
- Category distribution
- Email volume over time
- Top senders

**Features:**
- Date range filtering
- Interactive charts (hover for details)
- Time unit selection (day/week/month)

### Browse Emails Tab 📧

**Search options:**
- **Keyword Search:** Traditional text matching
- **Semantic Search:** AI-powered meaning-based search

**Filters:**
- Categories (academic, promotional, etc.)
- Date range
- Sender email
- Read/Unread status
- Starred emails
- With attachments

**Features:**
- Pagination (25/50/100 per page)
- Enhanced email cards with previews
- Related emails suggestions
- Saved searches

### Chat Tab 💬 (Optional)

**Requires Ollama to be running.**

**To enable chat:**
1. Install Ollama: https://ollama.ai
2. Start: `ollama serve`
3. Pull model: `ollama pull llama3.1`
4. Restart Streamlit app

**Example questions:**
- "What emails did I receive from my university last week?"
- "Summarize all academic emails from this month"
- "Show me emails about payments"

### Reports Tab 📊

**Quick actions:**
- Generate Weekly Digest
- Generate Monthly Report
- Generate Summary Report

**Export formats:**
- Markdown (.md)
- CSV (.csv)
- HTML (.html)
- PDF (.pdf)

---

## 🔄 Daily Usage Workflow

### Starting the Application

**Terminal 1 - Backend:**
```bash
cd /Users/ayushrai/MailU
source venv/bin/activate
./scripts/auth/start_oauth_server.sh
```

**Terminal 2 - Frontend:**
```bash
cd /Users/ayushrai/MailU
source venv/bin/activate
streamlit run app.py
```

### Syncing New Emails

**Terminal 3 - Sync:**
```bash
cd /Users/ayushrai/MailU
source venv/bin/activate
python scripts/email_operations/sync_emails.py
```

This fetches new emails since last sync.

---

## ⚠️ Troubleshooting

### Issue: Token Expired

**Symptoms:**
- "Token is invalid or expired" error
- Gmail API errors

**Solution:**
1. Stop backend server
2. Run: `./scripts/auth/start_oauth_server.sh`
3. Visit: `http://localhost:8080`
4. Complete Google consent screen
5. Token saved automatically

### Issue: ChromaDB Import Error

**Symptoms:**
- Python 3.14 compatibility warning with ChromaDB

**Impact:**
- Semantic search may not work
- App still runs for browsing and reports

**Workaround:**
- Use keyword search instead
- Or downgrade to Python 3.11/3.12

### Issue: Ollama Not Available

**Symptoms:**
- Chat tab shows error
- RAG features unavailable

**Solution:**
```bash
# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Start service
ollama serve

# Pull model (in another terminal)
ollama pull llama3.1
```

**Note:** Chat is optional. App works fine without it.

### Issue: Port Already in Use

**Symptoms:**
- "Address already in use" error
- `ERROR: [Errno 48] Address already in use`

**Solution:**
```bash
# Find process using port 8080
lsof -ti :8080

# Kill the process (replace PID with the number from above)
kill -9 <PID>

# Or one-liner to kill process on port 8080
kill -9 $(lsof -ti :8080) 2>/dev/null || echo "Port already free"

# For frontend (port 8501)
kill -9 $(lsof -ti :8501) 2>/dev/null || echo "Port already free"

# Verify port is free
lsof -ti :8080 || echo "Port 8080 is free"
```

### Issue: Services Not Ready

**Symptoms:**
- "⚠️ Services Not Ready" in Streamlit sidebar

**Solution:**
1. Check database file exists: `ls -lh data/mailu.db`
2. Click "🔄 Refresh Services" button
3. Check logs: `tail -f logs/app.log`

---

## 📊 Status Checks

### Check Backend Health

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

### Check Database

```bash
python scripts/database/explore_database.py
```

### Check OAuth Token

```bash
python scripts/auth/verify_token.py
```

---

## 🔐 Security Notes

- **token.json** - Contains OAuth credentials (encrypted if using encryption)
- **Never commit** `.env` or `token.json` to git
- **Database files** contain your email data - keep secure
- **ChromaDB vectors** stored in `data/chroma_data/`

---

## 📝 Environment Variables

Your `.env` file should have:

```bash
# Gmail API (Required)
GOOGLE_CLIENT_ID=your_client_id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your_client_secret
GOOGLE_REDIRECT_URI=http://localhost:8080/callback

# Database (Optional - defaults shown)
DATABASE_URL=sqlite:///mailu.db

# LLM (Optional - for chat)
OLLAMA_BASE_URL=http://localhost:11434

# Application (Optional)
ENVIRONMENT=development
LOG_LEVEL=INFO
```

---

## 🆘 Getting Help

If you encounter issues:

1. **Check logs:** `tail -f logs/app.log`
2. **Verify setup:** `python scripts/auth/verify_token.py`
3. **Check health:** `curl http://localhost:8080/health`
4. **Review database:** `python scripts/database/explore_database.py`

---

## ✅ Summary Checklist

**Before First Use:**
- [x] Environment setup complete
- [x] Database initialized
- [ ] OAuth token valid (need to re-authenticate)
- [ ] Emails extracted (run fetch script)
- [ ] Backend server running
- [ ] Frontend UI running

**Daily Use:**
- [ ] Backend server running
- [ ] Frontend UI running
- [ ] Optional: Sync new emails

---

## 🎉 You're Ready!

1. **Re-authenticate** (Step 1 above)
2. **Start backend** (Step 2)
3. **Start frontend** (Step 3)
4. **Extract emails** (Step 4)
5. **Enjoy using MailU!**

For detailed documentation, see `STARTUP_GUIDE.md` in this directory.
