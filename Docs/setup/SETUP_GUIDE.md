# Setup Guide

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Prerequisites
- Python 3.10+
- Git
- Gmail account
- 8GB+ RAM
- 10GB free disk space

## Initial Setup

### 1. Clone & Setup
```bash
git clone 
cd email-intelligence
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install uv if not already installed
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.cargo/bin:$PATH"

# Install dependencies using uv
uv pip install -r requirements.txt
```

### 2. Environment Variables
```bash
cp .env.example .env
# Edit .env with your credentials
```

### 3. Gmail API Setup
1. Go to https://console.cloud.google.com
2. Create new project: "Email Intelligence"
3. Enable Gmail API
4. Create OAuth 2.0 credentials
5. Download credentials.json
6. Place in project root

### 4. Download Models
```bash
# Ollama
ollama pull llama3.1:8b

# Sentence Transformers (auto-downloads on first use)
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
```

### 5. Initialize Database
```bash
python scripts/init_db.py
```

### 6. Run Tests
```bash
pytest tests/
```

### 7. Start Development Server
```bash
# Backend
uvicorn src.api.main:app --reload

# Frontend (separate terminal)
streamlit run src/frontend/app.py
```

## Troubleshooting
[Add common issues and solutions as you encounter them]
