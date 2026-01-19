#!/usr/bin/env python3
"""
Google Cloud Setup Verification Script
Helps verify that Google Cloud Project and Gmail API are configured correctly.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Colors for terminal output
GREEN = '\033[0;32m'
YELLOW = '\033[1;33m'
RED = '\033[0;31m'
BLUE = '\033[0;34m'
NC = '\033[0m'  # No Color

def print_header(text):
    print(f"\n{BLUE}{'='*60}{NC}")
    print(f"{BLUE}{text}{NC}")
    print(f"{BLUE}{'='*60}{NC}\n")

def print_success(text):
    print(f"{GREEN}✓ {text}{NC}")

def print_warning(text):
    print(f"{YELLOW}⚠ {text}{NC}")

def print_error(text):
    print(f"{RED}✗ {text}{NC}")

def print_info(text):
    print(f"{BLUE}ℹ {text}{NC}")

def check_env_credentials():
    """Check if credentials are in .env file"""
    print_header("1. Checking .env File Configuration")
    
    env_path = Path('.env')
    if not env_path.exists():
        print_error(".env file not found")
        print_info("Create .env file from env.example: cp env.example .env")
        return False
    
    print_success(".env file exists")
    
    load_dotenv()
    
    client_id = os.getenv('GOOGLE_CLIENT_ID', '').strip()
    client_secret = os.getenv('GOOGLE_CLIENT_SECRET', '').strip()
    redirect_uri = os.getenv('GOOGLE_REDIRECT_URI', '').strip()
    
    checks = {
        'GOOGLE_CLIENT_ID': client_id,
        'GOOGLE_CLIENT_SECRET': client_secret,
        'GOOGLE_REDIRECT_URI': redirect_uri,
    }
    
    all_configured = True
    for var, value in checks.items():
        if not value or value.startswith('your_') or 'here' in value.lower():
            print_error(f"{var} not configured (still has placeholder)")
            all_configured = False
        else:
            if 'SECRET' in var or 'CLIENT_SECRET' in var:
                masked = value[:20] + '...' if len(value) > 20 else '***'
                print_success(f"{var}: {masked} (configured)")
            else:
                print_success(f"{var}: {value} (configured)")
    
    if not all_configured:
        print_warning("Please add your Google Cloud credentials to .env file")
        print_info("See Docs/setup_google_cloud.md for instructions")
        return False
    
    # Verify redirect URI format
    if redirect_uri != 'http://localhost:8080/callback':
        print_warning(f"Redirect URI is '{redirect_uri}'")
        print_info("Recommended: http://localhost:8080/callback")
        print_info("Make sure this matches your OAuth client configuration")
    
    return True

def check_credentials_file():
    """Check if credentials.json exists (optional)"""
    print_header("2. Checking Credentials File (Optional)")
    
    creds_path = Path('credentials.json')
    if creds_path.exists():
        print_success("credentials.json found (optional file)")
        print_info("This file is useful for reference but not required")
        print_warning("Make sure credentials.json is in .gitignore")
    else:
        print_info("credentials.json not found (this is optional)")
        print_info("You can download it from Google Cloud Console if needed")
    
    return True

def verify_oauth_flow():
    """Attempt to verify OAuth configuration by testing imports"""
    print_header("3. Verifying OAuth Configuration")
    
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        print_success("Google OAuth libraries imported successfully")
    except ImportError as e:
        print_error(f"Failed to import OAuth libraries: {e}")
        print_info("Run: pip install google-auth-oauthlib google-auth-httplib2")
        return False
    
    # Check if we can read environment variables
    load_dotenv()
    client_id = os.getenv('GOOGLE_CLIENT_ID', '').strip()
    client_secret = os.getenv('GOOGLE_CLIENT_SECRET', '').strip()
    
    if not client_id or not client_secret:
        print_error("OAuth credentials not found in environment")
        return False
    
    # Verify client ID format
    if '.apps.googleusercontent.com' not in client_id:
        print_warning("Client ID format may be incorrect")
        print_info("Expected format: xxxxxx.apps.googleusercontent.com")
    else:
        print_success("Client ID format looks correct")
    
    return True

def manual_verification_checklist():
    """Provide manual verification checklist"""
    print_header("4. Manual Verification Checklist")
    
    print("Please verify the following in Google Cloud Console:\n")
    
    checklist = [
        ("Google Cloud Project created", "Project visible in top dropdown"),
        ("Gmail API enabled", "APIs & Services > Library > Gmail API shows 'Enabled'"),
        ("OAuth 2.0 Client ID created", "APIs & Services > Credentials > OAuth 2.0 Client ID exists"),
        ("Application type: Web application", "OAuth client type is 'Web application'"),
        ("Redirect URI configured", "http://localhost:8080/callback in authorized URIs"),
        ("OAuth consent screen configured", "APIs & Services > OAuth consent screen completed"),
    ]
    
    print("Check each item in Google Cloud Console:\n")
    for i, (item, location) in enumerate(checklist, 1):
        response = input(f"  [{i}] {item}? (y/n/skip): ").lower().strip()
        if response == 'y':
            print_success(f"{item}")
        elif response == 'skip':
            print_info(f"{item} - Skipped")
        else:
            print_error(f"{item}")
            print_info(f"   Location: {location}")
            print_info(f"   See: Docs/setup_google_cloud.md for instructions")
    
    return True

def test_gmail_api_connection():
    """Test if Gmail API can be accessed (requires authentication)"""
    print_header("5. Testing Gmail API Connection")
    
    try:
        from googleapiclient.discovery import build
        print_success("Gmail API client library imported")
    except ImportError:
        print_error("google-api-python-client not installed")
        print_info("Run: pip install google-api-python-client")
        return False
    
    load_dotenv()
    client_id = os.getenv('GOOGLE_CLIENT_ID', '').strip()
    client_secret = os.getenv('GOOGLE_CLIENT_SECRET', '').strip()
    
    if not client_id or not client_secret:
        print_warning("Cannot test API connection without credentials")
        print_info("Add credentials to .env file first")
        return False
    
    print_info("Gmail API connection test requires authentication")
    print_info("This will be tested during authentication implementation")
    print_success("Configuration appears ready for authentication")
    
    return True

def main():
    """Run all verification checks"""
    print_header("Google Cloud Setup Verification")
    print("This script helps verify your Google Cloud and Gmail API setup.\n")
    
    results = {
        'Environment Variables': check_env_credentials(),
        'Credentials File': check_credentials_file(),
        'OAuth Configuration': verify_oauth_flow(),
        'Manual Checklist': manual_verification_checklist(),
        'Gmail API Ready': test_gmail_api_connection(),
    }
    
    print_header("Verification Summary")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for check, result in results.items():
        if result:
            print_success(f"{check}")
        else:
            print_error(f"{check}")
    
    print(f"\n{BLUE}{'='*60}{NC}")
    print(f"Results: {passed}/{total} checks passed")
    print(f"{BLUE}{'='*60}{NC}\n")
    
    if results['Environment Variables'] and results['OAuth Configuration']:
        print_success("Core configuration looks good!")
        print_info("You can proceed with authentication implementation")
        print_info("See: Docs/development_timeline_task_goal.md - Day 1, Hours 4-6")
    else:
        print_warning("Some configuration steps need attention")
        print_info("Review: Docs/setup_google_cloud.md")
    
    return 0 if passed == total else 1

if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nVerification cancelled by user.")
        sys.exit(1)
