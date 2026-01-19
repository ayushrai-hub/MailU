#!/usr/bin/env python3
"""
FastAPI OAuth Test Script
Verifies OAuth setup and provides instructions
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Colors
GREEN = '\033[0;32m'
YELLOW = '\033[1;33m'
RED = '\033[0;31m'
BLUE = '\033[0;34m'
NC = '\033[0m'

def print_header(text):
    print(f"\n{BLUE}{'='*60}{NC}")
    print(f"{BLUE}{text}{NC}")
    print(f"{BLUE}{'='*60}{NC}\n")

def print_success(text):
    print(f"{GREEN}✓ {text}{NC}")

def print_warning(text):
    print(f"{YELLOW}⚠ {text}{NC}")

def print_info(text):
    print(f"{BLUE}ℹ {text}{NC}")

def check_setup():
    """Verify OAuth setup"""
    print_header("FastAPI OAuth Setup Verification")
    
    # Check .env
    load_dotenv()
    client_id = os.getenv('GOOGLE_CLIENT_ID', '').strip()
    client_secret = os.getenv('GOOGLE_CLIENT_SECRET', '').strip()
    redirect_uri = os.getenv('GOOGLE_REDIRECT_URI', '').strip()
    
    if not client_id or not client_secret:
        print_warning("OAuth credentials not found in .env")
        return False
    
    print_success(".env configuration verified")
    
    # Check FastAPI
    try:
        import fastapi
        import uvicorn
        print_success("FastAPI and uvicorn installed")
    except ImportError:
        print_warning("FastAPI not installed")
        print_info("Run: pip install fastapi uvicorn")
        return False
    
    # Check backend/main.py
    if Path('backend/main.py').exists():
        print_success("backend/main.py exists")
    else:
        print_warning("backend/main.py not found")
        return False
    
    print()
    print_header("Ready to Start OAuth Server")
    print()
    print("Run this command in a separate terminal:")
    print()
    print(f"  {YELLOW}./scripts/start_oauth_server.sh{NC}")
    print()
    print("Or manually:")
    print()
    print(f"  {YELLOW}cd backend{NC}")
    print(f"  {YELLOW}uvicorn main:app --host 0.0.0.0 --port 8080{NC}")
    print()
    print("Then open browser:")
    print()
    print(f"  {BLUE}http://localhost:8080{NC}")
    print()
    
    return True

if __name__ == '__main__':
    if check_setup():
        print_success("Setup verified! Ready for OAuth flow.")
        sys.exit(0)
    else:
        print_warning("Setup incomplete. Please fix the issues above.")
        sys.exit(1)
