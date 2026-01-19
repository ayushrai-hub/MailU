#!/bin/bash

# MailU Environment Setup Script
# This script automates the initial environment setup for MailU

set -e  # Exit on error

echo "=========================================="
echo "MailU Environment Setup"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check Python version
echo -e "${YELLOW}[1/6] Checking Python version...${NC}"
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

if [ "$PYTHON_MAJOR" -ge 3 ] && [ "$PYTHON_MINOR" -ge 10 ]; then
    echo -e "${GREEN}✓ Python ${PYTHON_VERSION} detected (>= 3.10)${NC}"
else
    echo -e "${RED}✗ Python 3.10+ required. Found: ${PYTHON_VERSION}${NC}"
    exit 1
fi

# Create virtual environment if it doesn't exist
echo -e "${YELLOW}[2/6] Setting up virtual environment...${NC}"
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Verify activation
if [ "$VIRTUAL_ENV" != "" ]; then
    VENV_PYTHON=$(which python)
    echo -e "${GREEN}✓ Virtual environment activated: ${VENV_PYTHON}${NC}"
else
    echo -e "${RED}✗ Failed to activate virtual environment${NC}"
    exit 1
fi

# Check for uv (required for package installation)
echo -e "${YELLOW}[3/6] Checking uv installation...${NC}"
if ! command -v uv &> /dev/null; then
    echo -e "${YELLOW}⚠ uv not found. Installing uv...${NC}"
    
    # Detect OS and install uv accordingly
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS - use Homebrew or direct install
        if command -v brew &> /dev/null; then
            echo "Installing uv via Homebrew..."
            brew install uv
        else
            echo "Installing uv via official installer..."
            curl -LsSf https://astral.sh/uv/install.sh | sh
            export PATH="$HOME/.cargo/bin:$PATH"
        fi
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        curl -LsSf https://astral.sh/uv/install.sh | sh
        export PATH="$HOME/.cargo/bin:$PATH"
    else
        echo -e "${RED}✗ Unsupported OS: $OSTYPE${NC}"
        echo "Please install uv manually: https://github.com/astral-sh/uv"
        exit 1
    fi
fi
echo -e "${GREEN}✓ uv available${NC}"

# Install dependencies
echo -e "${YELLOW}[4/6] Installing dependencies from requirements.txt...${NC}"
if [ ! -f "requirements.txt" ]; then
    echo -e "${RED}✗ requirements.txt not found${NC}"
    exit 1
fi

uv pip install -r requirements.txt
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ All packages installed successfully${NC}"
else
    echo -e "${RED}✗ Failed to install packages${NC}"
    exit 1
fi

# Create .env file from template if it doesn't exist
echo -e "${YELLOW}[5/6] Setting up environment configuration...${NC}"
if [ ! -f ".env" ]; then
    if [ -f "env.example" ]; then
        cp env.example .env
        echo -e "${GREEN}✓ .env file created from env.example${NC}"
        echo -e "${YELLOW}⚠ Please edit .env file with your configuration${NC}"
    else
        echo -e "${YELLOW}⚠ env.example not found. Creating basic .env file...${NC}"
        cat > .env << EOF
# Gmail API Configuration
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
GOOGLE_REDIRECT_URI=http://localhost:8080/callback

# Database Configuration
DATABASE_URL=sqlite:///mailu.db

# LLM Configuration
OLLAMA_BASE_URL=http://localhost:11434
ANTHROPIC_API_KEY=

# Application Configuration
ENVIRONMENT=development
SECRET_KEY=$(openssl rand -hex 32)
LOG_LEVEL=INFO
EOF
        echo -e "${GREEN}✓ Basic .env file created${NC}"
        echo -e "${YELLOW}⚠ Please edit .env file with your Google Cloud credentials${NC}"
    fi
else
    echo -e "${GREEN}✓ .env file already exists${NC}"
fi

# Create necessary directories
echo -e "${YELLOW}[6/6] Creating project directories...${NC}"
mkdir -p src/auth
mkdir -p src/services
mkdir -p src/parsers
mkdir -p src/models
mkdir -p src/db/migrations
mkdir -p src/embeddings
mkdir -p src/vector_db
mkdir -p src/classification
mkdir -p src/rag
mkdir -p src/search
mkdir -p src/analysis
mkdir -p src/summarization
mkdir -p src/reports
mkdir -p tests
mkdir -p config
mkdir -p data/chroma_data
mkdir -p data/attachments
mkdir -p logs
echo -e "${GREEN}✓ Project directories created${NC}"

echo ""
echo "=========================================="
echo -e "${GREEN}Setup Complete!${NC}"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Activate virtual environment: source venv/bin/activate"
echo "2. Set up Google Cloud Project (see Docs/setup_google_cloud.md)"
echo "3. Add your OAuth credentials to .env file"
echo "4. Run verification: python scripts/verify_setup.py"
echo ""
echo "To activate the virtual environment, run:"
echo "  source venv/bin/activate"
echo ""
