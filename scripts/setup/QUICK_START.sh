#!/bin/bash

# MailU Quick Start Script
# Starts both backend and frontend services

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}MailU Quick Start${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Check virtual environment
if [ ! -d "venv" ]; then
    echo -e "${RED}Error: Virtual environment not found${NC}"
    echo "Run: ./setup.sh first"
    exit 1
fi

# Activate virtual environment
echo -e "${YELLOW}[1/4] Activating virtual environment...${NC}"
source venv/bin/activate

# Check .env file
if [ ! -f ".env" ]; then
    echo -e "${RED}Error: .env file not found${NC}"
    echo "Create .env file with your Google Cloud credentials"
    exit 1
fi

# Check token
echo -e "${YELLOW}[2/4] Checking OAuth token...${NC}"
if [ ! -f "token.json" ]; then
    echo -e "${YELLOW}⚠ token.json not found${NC}"
    echo -e "${YELLOW}You need to authenticate first:${NC}"
    echo "  1. Run: ./scripts/auth/start_oauth_server.sh"
    echo "  2. Visit: http://localhost:8080"
    echo "  3. Complete Google consent screen"
    exit 1
fi

# Verify token
echo -e "${YELLOW}[3/4] Verifying token...${NC}"
python scripts/auth/verify_token.py > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo -e "${YELLOW}⚠ Token is expired or invalid${NC}"
    echo -e "${YELLOW}You need to re-authenticate:${NC}"
    echo "  1. Run: ./scripts/auth/start_oauth_server.sh"
    echo "  2. Visit: http://localhost:8080"
    echo "  3. Complete Google consent screen"
    exit 1
fi

echo -e "${GREEN}✓ Token verified${NC}"

# Check database
echo -e "${YELLOW}[4/4] Checking database...${NC}"
if [ ! -f "data/mailu.db" ] && [ ! -f "mailu.db" ]; then
    echo -e "${YELLOW}⚠ Database not found, initializing...${NC}"
    python src/db/migrations/create_tables.py
fi

echo -e "${GREEN}✓ Database ready${NC}"

echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${GREEN}Setup verified!${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Ask which service to start
echo "Which service do you want to start?"
echo "  1) Backend (FastAPI OAuth Server) - Port 8080"
echo "  2) Frontend (Streamlit UI) - Port 8501"
echo "  3) Both (opens in new terminals)"
echo "  4) Exit"
echo ""
read -p "Enter choice [1-4]: " choice

case $choice in
    1)
        echo ""
        echo -e "${GREEN}Starting Backend...${NC}"
        echo "Server will run on: http://localhost:8080"
        echo "Press Ctrl+C to stop"
        echo ""
        export OAUTHLIB_INSECURE_TRANSPORT=1
        cd backend
        uvicorn main:app --host 0.0.0.0 --port 8080 --reload
        ;;
    2)
        echo ""
        echo -e "${GREEN}Starting Frontend...${NC}"
        echo "UI will open in your browser"
        echo "Press Ctrl+C to stop"
        echo ""
        streamlit run app.py
        ;;
    3)
        echo ""
        echo -e "${GREEN}Starting both services...${NC}"
        echo ""
        
        # Start backend in background
        export OAUTHLIB_INSECURE_TRANSPORT=1
        cd backend
        uvicorn main:app --host 0.0.0.0 --port 8080 --reload > ../logs/backend.log 2>&1 &
        BACKEND_PID=$!
        echo -e "${GREEN}Backend started (PID: $BACKEND_PID)${NC}"
        echo "Backend logs: logs/backend.log"
        
        # Wait a moment for backend to start
        sleep 2
        
        # Start frontend
        cd ..
        echo -e "${GREEN}Starting Frontend...${NC}"
        streamlit run app.py
        
        # Cleanup on exit
        trap "kill $BACKEND_PID 2>/dev/null" EXIT
        ;;
    4)
        echo "Exiting..."
        exit 0
        ;;
    *)
        echo -e "${RED}Invalid choice${NC}"
        exit 1
        ;;
esac
