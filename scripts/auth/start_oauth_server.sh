#!/bin/bash

# Start FastAPI OAuth Server for MailU

cd "$(dirname "$0")/../.." || exit 1

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "Error: Virtual environment not found. Run setup.sh first."
    exit 1
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "Error: .env file not found. Please create it with your Google Cloud credentials."
    exit 1
fi

# Check if required packages are installed
python -c "import fastapi, uvicorn" 2>/dev/null || {
    echo "Installing FastAPI and uvicorn..."
    uv pip install fastapi uvicorn
}

# Set environment variable to allow insecure transport for localhost
# This is required for OAuth to work on http://localhost
export OAUTHLIB_INSECURE_TRANSPORT=1

# Load encryption key from .env file
if [ -f ".env" ]; then
    export $(grep "^ENCRYPTION_KEY=" .env | xargs)
    echo "✓ Encryption key loaded from .env"
fi

echo "=========================================="
echo "Starting MailU OAuth Server"
echo "=========================================="
echo ""
echo "Server will run on: http://localhost:8080"
echo "OAuth callback URL: http://localhost:8080/callback"
echo ""
echo "To start OAuth flow:"
echo "  1. Keep this server running"
echo "  2. Open browser: http://localhost:8080"
echo "  3. Complete Google consent screen"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""
echo "=========================================="
echo ""

# Start FastAPI server
cd backend || exit 1
uvicorn main:app --host 0.0.0.0 --port 8080 --reload
