# Gmail Authentication Setup Guide

## Current Status

✅ **Google Client Credentials**: Configured in `.env`  
✅ **Encryption Key**: Set in `.env`  
❌ **OAuth Token**: Missing (needs authentication)

---

## Quick Setup: Get Gmail Access Token

### Option 1: Use OAuth Server (Recommended)

1. **Start the OAuth server**:
   ```bash
   cd /Users/ayushrai/MailU
   source venv/bin/activate
   ./scripts/auth/start_oauth_server.sh
   ```

2. **Open browser**:
   - The script will open http://localhost:8080 automatically
   - Or manually visit: http://localhost:8080

3. **Authenticate**:
   - Click "Login with Google"
   - Select your Google account
   - Grant Gmail read permissions
   - Token will be saved automatically

4. **Verify token**:
   ```bash
   python scripts/auth/verify_token.py
   ```

### Option 2: Manual OAuth Flow

If the script doesn't work, use the FastAPI backend:

```bash
# Start FastAPI server
cd /Users/ayushrai/MailU
source venv/bin/activate
python backend/main.py
```

Then visit: http://localhost:8080

---

## After Authentication

Once you have `token.json` or `token.enc`:

1. **Test email fetching**:
   ```bash
   python scripts/email_operations/fetch_full_emails.py --max 10
   ```

2. **Verify in application**:
   - Open http://localhost:8501
   - Check Dashboard for email count
   - Browse emails in the Browse page

---

## Troubleshooting

### "token.json not found"
- Run OAuth flow (see above)
- Check that authentication completed successfully

### "ENCRYPTION_KEY not set"
- Already set in `.env` ✅
- If still issues, check `.env` file format

### "Token expired"
- Run: `python scripts/auth/verify_token.py`
- It will attempt to refresh automatically
- If refresh fails, re-authenticate

---

## Security Notes

- ✅ Token is encrypted automatically (saved as `token.enc`)
- ✅ Encryption key is in `.env` (not committed to git)
- ✅ Token file is in `.gitignore`

---

**Next Step**: Run the OAuth server to authenticate!
