#!/bin/bash

# MailU Dependency Installation Script
# Handles Python 3.14 compatibility issues

set -e

echo "=========================================="
echo "Installing MailU Dependencies"
echo "=========================================="
echo ""

# Activate virtual environment
source venv/bin/activate

# Install core OAuth and API packages first (required for OAuth test)
echo "Installing Gmail API and OAuth packages..."
uv pip install google-auth-oauthlib==1.2.0 google-auth-httplib2==0.2.0 google-api-python-client==2.108.0

# Install email parsing packages
echo "Installing email parsing packages..."
uv pip install beautifulsoup4==4.12.2 lxml>=6.0.2 email-validator==2.1.0

# Install database packages
echo "Installing database packages..."
uv pip install sqlalchemy==2.0.23 psycopg2-binary>=2.9.11

# Install Streamlit and utilities
echo "Installing Streamlit and utilities..."
uv pip install streamlit python-dotenv

# Install ChromaDB without onnxruntime (optional dependency not available for Python 3.14)
echo "Installing ChromaDB (without onnxruntime - optional)..."
uv pip install --no-deps chromadb==0.4.18 || echo "Note: ChromaDB already installed"

# Install ChromaDB dependencies manually (excluding onnxruntime)
uv pip install pydantic>=1.9 chroma-hnswlib==0.7.3 posthog>=2.4.0 typing-extensions>=4.5.0 pulsar-client>=3.1.0

# Note about optional packages
echo ""
echo "=========================================="
echo "Optional packages (install as needed):"
echo "=========================================="
echo ""
echo "For embeddings (Day 4):"
echo "  uv pip install sentence-transformers==2.2.2 transformers==4.35.0"
echo ""
echo "For LLM (Day 5):"
echo "  uv pip install ollama-python==0.1.2 anthropic==0.7.0"
echo ""
echo "For classification (Day 3):"
echo "  uv pip install scikit-learn>=1.8.0 torch>=2.9.0"
echo ""
echo "Note: onnxruntime is not available for Python 3.14"
echo "      It's optional for ChromaDB and can be skipped"
echo ""
echo "✓ Core packages installed! OAuth test is ready."
echo ""
