# Quick Authentication Setup

## ✅ You're Almost Ready!

Your credentials are configured, you just need to authenticate with Google.

---

## Step-by-Step Authentication

### 1. Start OAuth Server

Open a **new terminal** and run:

```bash
cd /Users/ayushrai/MailU
source venv/bin/activate
./scripts/auth/start_oauth_server.sh
```

**Keep this terminal open** - the server needs to keep running.

### 2. Authenticate in Browser

The script will tell you to visit: **http://localhost:8080**

Or manually open: http://localhost:8080

### 3. Complete OAuth Flow

1. Click "Login with Google" or you'll be redirected automatically
2. Select your Google account
3. Grant Gmail read permissions
4. You'll see "✅ OAuth Successful!" message
5. Token will be saved as `token.enc` (encrypted)

### 4. Verify Token

In another terminal:

```bash
cd /Users/ayushrai/MailU
source venv/bin/activate
python scripts/auth/verify_token.py
```

### 5. Fetch Emails

Once authenticated:

```bash
python scripts/email_operations/fetch_full_emails.py --max 10
```

---

## What Happens

1. OAuth server starts on port 8080
2. You authenticate with Google
3. Token is saved encrypted as `token.enc`
4. You can now fetch emails from Gmail

---

## Troubleshooting

**Port 8080 already in use?**
- Stop other services on port 8080
- Or modify the port in `backend/main.py`

**Authentication fails?**
- Check `.env` has correct `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET`
- Verify redirect URI in Google Cloud Console: `http://localhost:8080/callback`

**Token not saving?**
- Check file permissions
- Verify `ENCRYPTION_KEY` is set in `.env`

---

**Ready?** Run: `./scripts/auth/start_oauth_server.sh`
