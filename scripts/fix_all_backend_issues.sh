#!/bin/bash

# Comprehensive Backend Health Check and Fix Script for MailU

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}MailU - Backend Health Check & Fix${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

cd /Users/ayushrai/MailU || exit 1

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo -e "${RED}Error: Virtual environment not found${NC}"
    exit 1
fi

ERRORS_FOUND=0
FIXES_APPLIED=0

# Check 1: Python version
echo -e "${YELLOW}[1/8] Checking Python version...${NC}"
PYTHON_VERSION=$(python --version 2>&1 | awk '{print $2}')
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

if [ "$PYTHON_MAJOR" -ge 3 ] && [ "$PYTHON_MINOR" -ge 12 ]; then
    echo -e "${GREEN}✓ Python $PYTHON_VERSION (OK for ChromaDB)${NC}"
else
    echo -e "${YELLOW}⚠ Python $PYTHON_VERSION may have ChromaDB compatibility issues${NC}"
    echo -e "${BLUE}ℹ Consider using Python 3.12+ for full ChromaDB support${NC}"
fi

# Check 2: Environment variables
echo -e "${YELLOW}[2/8] Checking environment configuration...${NC}"
if [ -f ".env" ]; then
    source .env 2>/dev/null || true
    
    if [ -z "$ENCRYPTION_KEY" ]; then
        echo -e "${YELLOW}⚠ ENCRYPTION_KEY not set${NC}"
        if [ -f ".env" ]; then
            echo "Generating encryption key..."
            python -c "
from cryptography.fernet import Fernet
import base64
key = Fernet.generate_key()
key_str = base64.urlsafe_b64encode(key).decode()
print(f'ENCRYPTION_KEY={key_str}')
" >> .env
            echo -e "${GREEN}✓ Encryption key added to .env${NC}"
            ((FIXES_APPLIED++))
        fi
    else
        echo -e "${GREEN}✓ ENCRYPTION_KEY is set${NC}"
    fi
    
    if [ -z "$GOOGLE_CLIENT_ID" ] || [ -z "$GOOGLE_CLIENT_SECRET" ]; then
        echo -e "${YELLOW}⚠ Google OAuth credentials not set${NC}"
        ((ERRORS_FOUND++))
    else
        echo -e "${GREEN}✓ Google OAuth credentials configured${NC}"
    fi
else
    echo -e "${RED}✗ .env file not found${NC}"
    ((ERRORS_FOUND++))
fi

# Check 3: OAuth Token
echo -e "${YELLOW}[3/8] Checking OAuth token...${NC}"
if [ -f "token.json" ] || [ -f "token.enc" ]; then
    echo -e "${GREEN}✓ Token file exists${NC}"
    
    # Test token
    if python scripts/auth/verify_token.py > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Token is valid${NC}"
    else
        echo -e "${YELLOW}⚠ Token may be expired or invalid${NC}"
        echo -e "${BLUE}ℹ Run: ./scripts/auth/start_oauth_server.sh${NC}"
        ((ERRORS_FOUND++))
    fi
else
    echo -e "${YELLOW}⚠ No token file found${NC}"
    echo -e "${BLUE}ℹ Run OAuth flow to authenticate${NC}"
    ((ERRORS_FOUND++))
fi

# Check 4: Database
echo -e "${YELLOW}[4/8] Checking database...${NC}"
if python -c "from src.db.database import get_engine; from sqlalchemy import inspect; engine = get_engine(); inspector = inspect(engine); tables = inspector.get_table_names(); print('OK' if tables else 'EMPTY')" 2>/dev/null; then
    DB_STATUS=$(python -c "from src.db.database import get_engine; from sqlalchemy import inspect; engine = get_engine(); inspector = inspect(engine); tables = inspector.get_table_names(); print(len(tables))" 2>/dev/null)
    if [ "$DB_STATUS" -gt 0 ]; then
        echo -e "${GREEN}✓ Database initialized with $DB_STATUS tables${NC}"
    else
        echo -e "${YELLOW}⚠ Database empty, initializing...${NC}"
        python src/db/migrations/create_tables.py > /dev/null 2>&1
        echo -e "${GREEN}✓ Database initialized${NC}"
        ((FIXES_APPLIED++))
    fi
else
    echo -e "${RED}✗ Database connection failed${NC}"
    ((ERRORS_FOUND++))
fi

# Check 5: Dependencies
echo -e "${YELLOW}[5/8] Checking critical dependencies...${NC}"
MISSING_DEPS=0

if ! python -c "import fastapi" 2>/dev/null; then
    echo -e "${YELLOW}⚠ fastapi not found${NC}"
    ((MISSING_DEPS++))
fi

if ! python -c "import uvicorn" 2>/dev/null; then
    echo -e "${YELLOW}⚠ uvicorn not found${NC}"
    ((MISSING_DEPS++))
fi

if ! python -c "import streamlit" 2>/dev/null; then
    echo -e "${YELLOW}⚠ streamlit not found${NC}"
    ((MISSING_DEPS++))
fi

if ! python -c "import chromadb" 2>/dev/null; then
    echo -e "${YELLOW}⚠ chromadb not found${NC}"
    ((MISSING_DEPS++))
fi

if ! python -c "import ollama" 2>/dev/null; then
    echo -e "${YELLOW}⚠ ollama-python not found${NC}"
    ((MISSING_DEPS++))
fi

if [ $MISSING_DEPS -gt 0 ]; then
    echo -e "${YELLOW}⚠ Missing $MISSING_DEPS dependency(s)${NC}"
    echo "Installing missing dependencies..."
    uv pip install -r requirements.txt > /dev/null 2>&1 || pip install -r requirements.txt > /dev/null 2>&1
    echo -e "${GREEN}✓ Dependencies installed${NC}"
    ((FIXES_APPLIED++))
else
    echo -e "${GREEN}✓ All critical dependencies installed${NC}"
fi

# Check 6: ChromaDB
echo -e "${YELLOW}[6/8] Checking ChromaDB...${NC}"
if python -c "import chromadb" 2>/dev/null; then
    CHROMA_ERROR=$(python -c "import chromadb; from chromadb.config import Settings" 2>&1 | grep -i "error\|unable\|infer" || echo "")
    if [ -z "$CHROMA_ERROR" ]; then
        echo -e "${GREEN}✓ ChromaDB is available${NC}"
    else
        echo -e "${YELLOW}⚠ ChromaDB has compatibility warnings (Python 3.14)${NC}"
        echo -e "${BLUE}ℹ Semantic search may be limited${NC}"
    fi
else
    echo -e "${RED}✗ ChromaDB not available${NC}"
    ((ERRORS_FOUND++))
fi

# Check 7: Ollama
echo -e "${YELLOW}[7/8] Checking Ollama...${NC}"
if command -v ollama &> /dev/null; then
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Ollama service is running${NC}"
        
        # Check for models
        MODELS=$(ollama list 2>/dev/null | grep -i llama || echo "")
        if echo "$MODELS" | grep -q "llama3.1\|llama"; then
            MODEL_NAME=$(echo "$MODELS" | grep -i "llama" | awk '{print $1}' | head -1)
            echo -e "${GREEN}✓ Llama model available: $MODEL_NAME${NC}"
        else
            echo -e "${YELLOW}⚠ No Llama model found${NC}"
            echo -e "${BLUE}ℹ Run: ollama pull llama3.1:8b${NC}"
            ((ERRORS_FOUND++))
        fi
    else
        echo -e "${YELLOW}⚠ Ollama not running${NC}"
        echo "Starting Ollama..."
        ollama serve > /tmp/ollama.log 2>&1 &
        sleep 5
        if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
            echo -e "${GREEN}✓ Ollama started${NC}"
            echo "$!" > /tmp/ollama.pid
            ((FIXES_APPLIED++))
        else
            echo -e "${RED}✗ Failed to start Ollama${NC}"
            echo -e "${BLUE}ℹ Run: ./scripts/setup/setup_ollama.sh${NC}"
            ((ERRORS_FOUND++))
        fi
    fi
else
    echo -e "${YELLOW}⚠ Ollama not installed${NC}"
    echo -e "${BLUE}ℹ Run: ./setup_ollama.sh${NC}"
    ((ERRORS_FOUND++))
fi

# Check 8: Backend server
echo -e "${YELLOW}[8/8] Checking backend server...${NC}"
if curl -s http://localhost:8080/health > /dev/null 2>&1; then
    HEALTH=$(curl -s http://localhost:8080/health | python -c "import sys, json; d=json.load(sys.stdin); print(d.get('status', 'unknown'))" 2>/dev/null || echo "unknown")
    echo -e "${GREEN}✓ Backend server is running (status: $HEALTH)${NC}"
else
    echo -e "${YELLOW}⚠ Backend server not running${NC}"
    echo -e "${BLUE}ℹ Run: ./scripts/auth/start_oauth_server.sh${NC}"
fi

# Summary
echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Summary${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

if [ $ERRORS_FOUND -eq 0 ] && [ $FIXES_APPLIED -eq 0 ]; then
    echo -e "${GREEN}✅ All checks passed! Backend is healthy.${NC}"
    exit 0
else
    if [ $FIXES_APPLIED -gt 0 ]; then
        echo -e "${GREEN}✓ Applied $FIXES_APPLIED fix(es)${NC}"
    fi
    if [ $ERRORS_FOUND -gt 0 ]; then
        echo -e "${YELLOW}⚠ Found $ERRORS_FOUND issue(s) that need attention${NC}"
        echo ""
        echo "Next steps:"
        if ! command -v ollama &> /dev/null; then
            echo "  1. Install Ollama: ./scripts/setup/setup_ollama.sh"
        elif ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
            echo "  1. Start Ollama: ./scripts/setup/setup_ollama.sh"
        fi
        if [ ! -f "token.json" ] && [ ! -f "token.enc" ]; then
            echo "  2. Authenticate: ./scripts/auth/start_oauth_server.sh"
        fi
        if ! curl -s http://localhost:8080/health > /dev/null 2>&1; then
            echo "  3. Start backend: ./scripts/auth/start_oauth_server.sh"
        fi
    fi
    exit 1
fi
