# Google Cloud Project Setup Guide

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

This guide walks you through setting up Google Cloud Project and OAuth credentials for Gmail API access.

## Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click on the project dropdown at the top
3. Click **"New Project"**
4. Enter project name: `MailU` (or your preferred name)
5. Click **"Create"**
6. Wait for the project to be created
7. Select the newly created project from the dropdown

**Verification**: Project ID should be visible in the top bar

---

## Step 2: Enable Gmail API

1. In the Google Cloud Console, go to **"APIs & Services" > "Library"**
2. Search for **"Gmail API"**
3. Click on **"Gmail API"**
4. Click **"Enable"**
5. Wait for the API to be enabled (may take a minute)

**Verification**: 
- You should see "Gmail API" in the enabled APIs list
- Status should show "Enabled" with a green checkmark

---

## Step 3: Create OAuth 2.0 Credentials

1. Go to **"APIs & Services" > "Credentials"**
2. Click **"Create Credentials"** at the top
3. Select **"OAuth client ID"**

### First-time setup:
   - You may see a consent screen configuration prompt
   - Select **"External"** (unless you have a Google Workspace)
   - Click **"Create"**
   - Fill in the consent screen:
     - App name: `MailU`
     - User support email: Your email
     - Developer contact: Your email
     - Click **"Save and Continue"**
     - Add scopes: `https://www.googleapis.com/auth/gmail.readonly`
     - Click **"Save and Continue"**
     - Add test users (your email) if in testing mode
     - Click **"Save and Continue"**
     - Click **"Back to Dashboard"**

4. Now create OAuth client ID:
   - Application type: **"Web application"** ✅
   - **Important**: Choose "Web application" (NOT Desktop app) because:
     - Streamlit runs as a local web server
     - We use `http://localhost:8080/callback` as redirect URI
     - Web application type works better for local development servers
   - Name: `MailU Web Client`
   - Click **"Create"**

5. **Important**: Copy the credentials:
   - **Client ID**: Copy this value
   - **Client Secret**: Copy this value (click "Show" if needed)
   - Click **"OK"**

**Verification**: 
- You should see your OAuth 2.0 Client ID in the credentials list
- Type should be "Web application" ✅

---

## Step 4: Configure Redirect URI

1. In the credentials list, click on your OAuth 2.0 Client ID
2. Under **"Authorized redirect URIs"**, click **"Add URI"**
3. Add: `http://localhost:8080/callback`
4. Click **"Save"**

**Verification**: 
- `http://localhost:8080/callback` appears in the authorized redirect URIs list

---

## Step 5: Download Credentials (Optional)

1. Click on your OAuth 2.0 Client ID in the credentials list
2. Click **"Download JSON"**
3. Save as `credentials.json` in the project root
4. **IMPORTANT**: Add `credentials.json` to `.gitignore` to avoid committing secrets

**Note**: We'll use environment variables instead, but this file can be useful for reference.

---

## Step 6: Add Credentials to .env File

1. Open `.env` file in the project root
2. Add your credentials:
   ```
   GOOGLE_CLIENT_ID=your_client_id_here.apps.googleusercontent.com
   GOOGLE_CLIENT_SECRET=your_client_secret_here
   GOOGLE_REDIRECT_URI=http://localhost:8080/callback
   ```
3. Replace the placeholder values with your actual credentials

**Verification**: 
- `.env` file contains your actual Client ID and Client Secret
- Values are not empty or placeholder text

---

## Step 7: Verify API Quota

1. Go to **"APIs & Services" > "Dashboard"**
2. Click on **"Gmail API"**
3. Check the **"Quotas"** tab
4. Verify your quota: Default is **1 billion quota units per day**
5. For 8K emails, you'll need approximately **80K quota units** (one-time)

**Verification**: 
- Quota limits are visible
- You have sufficient quota for initial email extraction

---

## Troubleshooting

### Issue: "Redirect URI mismatch"
- **Solution**: Ensure `http://localhost:8080/callback` is exactly added in authorized redirect URIs
- Case-sensitive and must match exactly

### Issue: "Access blocked: This app's request is invalid"
- **Solution**: Make sure you're using the OAuth client ID from the correct project
- Check that Gmail API is enabled in the same project

### Issue: "OAuth consent screen" warnings
- **Solution**: Add your email as a test user in the OAuth consent screen configuration

### Issue: Credentials not found
- **Solution**: 
  - Verify `.env` file exists
  - Check that variable names match exactly (case-sensitive)
  - Ensure no extra spaces around `=` sign

---

## Security Notes

⚠️ **Never commit credentials to git:**
- `.env` should be in `.gitignore`
- `credentials.json` should be in `.gitignore`
- `token.json` (generated after auth) should be in `.gitignore`

---

## Step 8: Verify Setup

After completing all steps, verify your configuration:

```bash
# Activate virtual environment
source venv/bin/activate

# Run Google Cloud verification script
python scripts/verify_google_cloud.py
```

This script will:
- ✓ Check if credentials are in .env file
- ✓ Verify OAuth configuration
- ✓ Guide you through manual verification checklist
- ✓ Test Gmail API library imports

---

## Next Steps

After completing this setup:
1. Run `python scripts/verify_google_cloud.py` to verify Google Cloud configuration
2. Run `python scripts/verify_setup.py` to verify overall setup
3. Proceed to Day 1, Hours 4-6: Authentication Implementation

---

## Quick Checklist

### Automated Checks (via verify_google_cloud.py)
- [x] `.env` file exists with credentials ✅
- [x] `GOOGLE_CLIENT_ID` configured (not placeholder) ✅
- [x] `GOOGLE_CLIENT_SECRET` configured (not placeholder) ✅
- [x] `GOOGLE_REDIRECT_URI` configured ✅

### Manual Checks (in Google Cloud Console)
- [x] Google Cloud Project created ✓ (Project: mailu-484609)
- [x] Gmail API enabled (APIs & Services > Library)
- [x] OAuth 2.0 Client ID created (Web application) ✅
- [x] Redirect URI configured: `http://localhost:8080/callback`
- [x] OAuth consent screen configured (Tested successfully)
- [x] API quota verified (1B units/day default - Working)

### Security Checks
- [x] `.env` file added to `.gitignore` ✅
- [x] `credentials.json` added to `.gitignore` ✅
- [x] `client_secret_*.json` added to `.gitignore` ✅
- [x] `token.json` added to `.gitignore` ✅
- [x] No credentials committed to git ✅

### Verification Status
✅ **All setup steps completed and verified!**

**Verification Results:**
- OAuth flow tested successfully
- Token obtained and saved to `token.json`
- Gmail API connection working (21,403 messages accessible)
- Email extraction tested (10 emails fetched successfully)
- All security measures in place

**Next Steps:**
- Ready for full email extraction (21k+ emails)
- Proceed with database setup and storage
