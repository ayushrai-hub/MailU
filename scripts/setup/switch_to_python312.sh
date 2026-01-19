#!/bin/bash

# Switch MailU to Python 3.12 for ChromaDB compatibility

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Switching MailU to Python 3.12${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Check if Python 3.12 is available
if ! command -v python3.12 &> /dev/null; then
    echo -e "${RED}Error: Python 3.12 not found${NC}"
    echo "Please install Python 3.12 first:"
    echo "  brew install python@3.12"
    exit 1
fi

PYTHON_VERSION=$(python3.12 --version)
echo -e "${GREEN}Found: $PYTHON_VERSION${NC}"
echo ""

# Backup old venv
if [ -d "venv" ]; then
    echo -e "${YELLOW}Backing up old virtual environment...${NC}"
    mv venv venv.backup.$(date +%Y%m%d_%H%M%S)
    echo -e "${GREEN}✓ Backup created${NC}"
fi

# Create new venv with Python 3.12
echo -e "${YELLOW}Creating new virtual environment with Python 3.12...${NC}"
python3.12 -m venv venv
echo -e "${GREEN}✓ Virtual environment created${NC}"

# Activate venv
source venv/bin/activate

# Upgrade pip
echo -e "${YELLOW}Upgrading pip...${NC}"
pip install --upgrade pip setuptools wheel

# Install uv if not available
if ! command -v uv &> /dev/null; then
    echo -e "${YELLOW}Installing uv...${NC}"
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.cargo/bin:$PATH"
fi

# Install dependencies
echo -e "${YELLOW}Installing dependencies...${NC}"
uv pip install -r requirements.txt

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Setup Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Virtual environment created with Python 3.12"
echo "ChromaDB should now work correctly"
echo ""
echo "Next steps:"
echo "  1. Activate venv: source venv/bin/activate"
echo "  2. Restart Streamlit: streamlit run app.py"
