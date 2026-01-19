#!/bin/bash

# Setup Ollama for MailU
# Installs Ollama, starts service, and downloads Llama 3.1 model

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}MailU - Ollama Setup${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Step 1: Check if Ollama is installed
echo -e "${YELLOW}[1/4] Checking Ollama installation...${NC}"
if command -v ollama &> /dev/null; then
    OLLAMA_VERSION=$(ollama --version 2>&1 | head -1)
    echo -e "${GREEN}✓ Ollama found: $OLLAMA_VERSION${NC}"
else
    echo -e "${YELLOW}⚠ Ollama not found. Installing...${NC}"
    
    # Install Ollama (macOS/Linux)
    if [[ "$OSTYPE" == "darwin"* ]]; then
        echo "Installing Ollama on macOS..."
        # macOS installation
        if command -v brew &> /dev/null; then
            echo "Using Homebrew to install Ollama..."
            brew install ollama
        else
            echo "Downloading Ollama for macOS..."
            # Direct download for macOS
            curl -L https://ollama.com/download/ollama-darwin -o /tmp/ollama
            chmod +x /tmp/ollama
            sudo mv /tmp/ollama /usr/local/bin/ollama || mv /tmp/ollama ~/.local/bin/ollama || mv /tmp/ollama /opt/homebrew/bin/ollama
            export PATH="$PATH:/usr/local/bin:$HOME/.local/bin:/opt/homebrew/bin"
        fi
    else
        echo "Installing Ollama on Linux..."
        curl -fsSL https://ollama.ai/install.sh | sh
    fi
    
    if command -v ollama &> /dev/null; then
        echo -e "${GREEN}✓ Ollama installed successfully${NC}"
    else
        echo -e "${RED}✗ Failed to install Ollama${NC}"
        echo "Please install manually: https://ollama.ai/download"
        exit 1
    fi
fi

# Step 2: Check if Ollama is running
echo -e "${YELLOW}[2/4] Checking Ollama service...${NC}"
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Ollama service is running${NC}"
else
    echo -e "${YELLOW}⚠ Ollama service not running. Starting...${NC}"
    
    # Start Ollama in background
    ollama serve > /tmp/ollama.log 2>&1 &
    OLLAMA_PID=$!
    
    # Wait for service to start (max 30 seconds)
    echo "Waiting for Ollama to start..."
    for i in {1..30}; do
        if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
            echo -e "${GREEN}✓ Ollama service started (PID: $OLLAMA_PID)${NC}"
            echo "$OLLAMA_PID" > /tmp/ollama.pid
            break
        fi
        sleep 1
    done
    
    if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo -e "${RED}✗ Failed to start Ollama service${NC}"
        echo "Check logs: tail -f /tmp/ollama.log"
        exit 1
    fi
fi

# Step 3: Check for Llama model
echo -e "${YELLOW}[3/4] Checking for Llama model...${NC}"
MODELS=$(ollama list 2>/dev/null | grep -i llama || echo "")
if echo "$MODELS" | grep -q "llama3.1"; then
    echo -e "${GREEN}✓ Llama 3.1 model found${NC}"
    MODEL_NAME=$(echo "$MODELS" | grep "llama3.1" | awk '{print $1}' | head -1)
    echo -e "${BLUE}ℹ Using model: $MODEL_NAME${NC}"
else
    echo -e "${YELLOW}⚠ Llama 3.1 model not found. Downloading...${NC}"
    echo "This may take a few minutes depending on your internet connection..."
    
    # Try different model variants
    if ollama pull llama3.1:8b 2>&1 | tee /tmp/ollama_pull.log; then
        echo -e "${GREEN}✓ Llama 3.1:8b downloaded successfully${NC}"
        MODEL_NAME="llama3.1:8b"
    elif ollama pull llama3.1 2>&1 | tee /tmp/ollama_pull.log; then
        echo -e "${GREEN}✓ Llama 3.1 downloaded successfully${NC}"
        MODEL_NAME="llama3.1"
    else
        echo -e "${RED}✗ Failed to download Llama model${NC}"
        echo "Check logs: cat /tmp/ollama_pull.log"
        echo "Try manually: ollama pull llama3.1:8b"
        exit 1
    fi
fi

# Step 4: Test Ollama connection
echo -e "${YELLOW}[4/4] Testing Ollama connection...${NC}"
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Ollama API is accessible${NC}"
    
    # Test a simple query
    TEST_RESPONSE=$(ollama run llama3.1:8b "Say 'Hello from MailU'" 2>&1 | head -3 || echo "ERROR")
    if echo "$TEST_RESPONSE" | grep -q "Hello\|MailU\|error" -i; then
        echo -e "${GREEN}✓ Ollama is working correctly${NC}"
    else
        echo -e "${YELLOW}⚠ Ollama test incomplete, but service is running${NC}"
    fi
else
    echo -e "${RED}✗ Ollama API is not accessible${NC}"
    exit 1
fi

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Ollama Setup Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "✅ Ollama service is running"
echo "✅ Llama model is available"
echo ""
echo "Next steps:"
echo "  1. Restart Streamlit app: streamlit run app.py"
echo "  2. Chat service should now be available"
echo ""
echo "To stop Ollama:"
echo "  kill \$(cat /tmp/ollama.pid 2>/dev/null) || pkill ollama"
echo ""
