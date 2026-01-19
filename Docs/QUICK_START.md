# Quick Start Guide - Environment Setup

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

This guide helps you complete **Day 1, Hours 1-3: Environment Setup** from the development timeline.

## Prerequisites

- Python 3.10+ installed
- Access to Google Cloud Console (free account)
- Terminal/Command line access

## Automated Setup (Recommended)

### Option 1: Run Setup Script

```bash
# Make script executable (if needed)
chmod +x setup.sh

# Run setup script
./setup.sh
```

The script will:
- ✓ Check Python version (3.10+)
- ✓ Create/verify virtual environment
- ✓ Install all dependencies from requirements.txt
- ✓ Create .env file from template
- ✓ Create project directory structure

### Option 2: Manual Setup

Follow these steps manually if you prefer:

1. **Check Python version**
   ```bash
   python3 --version  # Should be 3.10 or higher
   ```

2. **Create virtual environment** (if not exists)
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # Linux/Mac
   # or
   venv\Scripts\activate  # Windows
   ```

3. **Install dependencies**
   ```bash
   # Install uv if not already installed
   curl -LsSf https://astral.sh/uv/install.sh | sh
   export PATH="$HOME/.cargo/bin:$PATH"
   
   # Install dependencies using uv
   uv pip install -r requirements.txt
   ```

4. **Create .env file**
   ```bash
   cp env.example .env
   # Then edit .env with your credentials
   ```

## Google Cloud Setup (Manual)

Since Google Cloud setup requires manual steps in the web console, follow the detailed guide:

👉 **See: [Docs/setup_google_cloud.md](setup_google_cloud.md)**

**Quick steps:**
1. Create Google Cloud Project
2. Enable Gmail API
3. Create OAuth 2.0 credentials (Web application)
4. Configure redirect URI: `http://localhost:8080/callback`
5. Add credentials to `.env` file

## Verify Setup

After completing setup, verify everything is configured correctly:

```bash
# Activate virtual environment first
source venv/bin/activate  # Linux/Mac

# Run verification script
python scripts/verify_setup.py
```

The verification script checks:
- ✓ Python version
- ✓ Virtual environment activation
- ✓ Dependencies installed
- ✓ Project structure
- ✓ Environment configuration (.env)
- ✓ Google Cloud setup (manual confirmation)
- ✓ .gitignore configured

## Troubleshooting

### Python version too old
- Install Python 3.10+ from [python.org](https://www.python.org/downloads/)
- Or use `pyenv` to manage multiple Python versions

### Dependencies fail to install
- Ensure uv is installed: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Check internet connection
- Some packages may take time to download (especially PyTorch)

### Virtual environment not activating
- Linux/Mac: `source venv/bin/activate`
- Windows: `venv\Scripts\activate`
- If issues persist, delete `venv/` and recreate: `python3 -m venv venv`

### Google Cloud setup issues
- See detailed troubleshooting in [setup_google_cloud.md](setup_google_cloud.md)
- Common issue: Redirect URI mismatch - ensure exact match

## Next Steps

After verification passes:
- ✅ Proceed to **Day 1, Hours 4-6: Authentication Implementation**
- ✅ See development timeline: `Docs/development_timeline_task_goal.md`

## Checklist

- [ ] Python 3.10+ installed and verified
- [ ] Virtual environment created and activated
- [ ] Dependencies installed from requirements.txt
- [ ] .env file created (from env.example)
- [ ] Google Cloud Project created
- [ ] Gmail API enabled
- [ ] OAuth credentials created
- [ ] Redirect URI configured
- [ ] Credentials added to .env
- [ ] Setup verified with `python scripts/verify_setup.py`

---

**Estimated Time**: 30-60 minutes (depending on internet speed and Google Cloud setup)
