# Switching to Python 3.12 for ChromaDB Compatibility

## Why Switch?

ChromaDB has compatibility issues with Python 3.14. Using Python 3.12 will enable:
- ✅ Full ChromaDB functionality
- ✅ Semantic search capabilities
- ✅ RAG-powered chat features
- ✅ All AI features working

## Quick Setup

### Option 1: Automated Script (Recommended)

```bash
./switch_to_python312.sh
```

This script will:
- Check if Python 3.12 is available
- Backup your current virtual environment
- Create a new venv with Python 3.12
- Install all dependencies

### Option 2: Manual Setup

1. **Check Python 3.12 is installed:**
   ```bash
   python3.12 --version
   ```

2. **Backup current venv:**
   ```bash
   mv venv venv.backup.$(date +%Y%m%d_%H%M%S)
   ```

3. **Create new venv with Python 3.12:**
   ```bash
   python3.12 -m venv venv
   source venv/bin/activate
   ```

4. **Install dependencies:**
   ```bash
   pip install --upgrade pip setuptools wheel
   uv pip install -r requirements.txt
   ```

5. **Verify ChromaDB works:**
   ```bash
   python -c "import chromadb; print('✅ ChromaDB works!')"
   ```

## After Setup

1. **Reactivate virtual environment:**
   ```bash
   source venv/bin/activate
   ```

2. **Restart services:**
   - Backend: `./scripts/auth/start_oauth_server.sh`
   - Frontend: `streamlit run app.py`

3. **All features should now work:**
   - ✅ Semantic search
   - ✅ AI chat
   - ✅ ChromaDB vector storage

## Troubleshooting

### Python 3.12 Not Found

**macOS:**
```bash
brew install python@3.12
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install python3.12 python3.12-venv
```

### Import Errors After Switch

If you see import errors:
1. Make sure venv is activated: `source venv/bin/activate`
2. Reinstall dependencies: `uv pip install -r requirements.txt`

### Old Environment Backup

Your old environment is backed up as `venv.backup.*`. You can delete it once you confirm everything works:

```bash
# List backups
ls -d venv.backup.*

# Delete old backup (replace timestamp)
rm -rf venv.backup.YYYYMMDD_HHMMSS
```

## What Changed?

- **Before:** Python 3.14 (ChromaDB incompatible, no semantic search)
- **After:** Python 3.12 (ChromaDB compatible, full features)

The frontend styling has also been enhanced with:
- Modern gradient sidebar background
- Better contrast and readability
- Enhanced navigation styling
- Professional appearance
