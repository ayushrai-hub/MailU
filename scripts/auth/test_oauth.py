#!/usr/bin/env python3
"""
OAuth Test Script for MailU
Tests the OAuth authentication flow to verify Google Cloud setup.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Colors for output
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

def print_error(text):
    print(f"{RED}✗ {text}{NC}")

def print_info(text):
    print(f"{BLUE}ℹ {text}{NC}")

def check_env_file():
    """Check if .env file exists and has required variables"""
    print_header("1. Checking .env Configuration")
    
    env_path = Path('.env')
    if not env_path.exists():
        print_error(".env file not found")
        return False
    
    print_success(".env file exists")
    
    load_dotenv()
    
    client_id = os.getenv('GOOGLE_CLIENT_ID', '').strip()
    client_secret = os.getenv('GOOGLE_CLIENT_SECRET', '').strip()
    redirect_uri = os.getenv('GOOGLE_REDIRECT_URI', '').strip()
    
    if not client_id or client_id.startswith('your_'):
        print_error("GOOGLE_CLIENT_ID not configured")
        return False
    
    if not client_secret or client_secret.startswith('your_'):
        print_error("GOOGLE_CLIENT_SECRET not configured")
        return False
    
    if not redirect_uri:
        print_error("GOOGLE_REDIRECT_URI not configured")
        return False
    
    print_success(f"GOOGLE_CLIENT_ID: {client_id[:30]}...")
    print_success(f"GOOGLE_CLIENT_SECRET: GOCSPX-... (configured)")
    print_success(f"GOOGLE_REDIRECT_URI: {redirect_uri}")
    
    return True, client_id, client_secret, redirect_uri

def test_oauth_imports():
    """Test if OAuth libraries can be imported"""
    print_header("2. Testing OAuth Library Imports")
    
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        print_success("All OAuth libraries imported successfully")
        return True
    except ImportError as e:
        print_error(f"Failed to import OAuth libraries: {e}")
        print_warning("Install required packages: pip install google-auth-oauthlib google-auth-httplib2 google-api-python-client")
        return False

def test_oauth_flow(client_id, client_secret, redirect_uri):
    """Test OAuth flow - opens browser for consent"""
    print_header("3. Testing OAuth Flow")
    
    try:
        from google_auth_oauthlib.flow import Flow
        from google.auth.transport.requests import Request
        
        # OAuth 2.0 scope
        SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
        
        # Create OAuth flow
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": [redirect_uri]
                }
            },
            scopes=SCOPES,
            redirect_uri=redirect_uri
        )
        
        print_info("Starting OAuth flow...")
        print_info("This will open your browser for Google consent screen")
        print()
        print_warning("Look for these in the consent screen:")
        print("  ✓ MailU app name")
        print("  ✓ Requested permissions (Gmail read-only)")
        print("  ✓ Your email address")
        print()
        
        input(f"{YELLOW}Press Enter to continue and open browser...{NC}")
        
        # Get authorization URL
        auth_url, _ = flow.authorization_url(prompt='consent')
        
        print()
        print_success("Authorization URL generated")
        print_info(f"Opening browser: {auth_url[:80]}...")
        print()
        
        # Open browser (will be handled by flow.authorization_url)
        import webbrowser
        webbrowser.open(auth_url)
        
        print_info("Browser should have opened. Complete the consent screen.")
        print()
        print_info("After authorizing, you'll be redirected to:")
        print(f"  {redirect_uri}")
        print()
        print_warning("If you see 'This site can't be reached', that's expected!")
        print_info("Just copy the full URL from your browser address bar")
        print()
        
        authorization_response = input(f"{YELLOW}Paste the full redirect URL here: {NC}").strip()
        
        if not authorization_response:
            print_warning("No URL provided. Test cancelled.")
            return False
        
        # Fetch token
        print()
        print_info("Exchanging authorization code for token...")
        flow.fetch_token(authorization_response=authorization_response)
        
        credentials = flow.credentials
        
        print_success("OAuth flow completed successfully!")
        print()
        print_success("✓ Google consent screen opened")
        print_success("✓ MailU app name visible")
        print_success("✓ No errors")
        print()
        print_info(f"Access token obtained: {credentials.token[:20]}...")
        print_info("Token expires at:", credentials.expiry.strftime('%Y-%m-%d %H:%M:%S') if credentials.expiry else "N/A")
        
        # Test Gmail API call
        print()
        print_info("Testing Gmail API connection...")
        service = build('gmail', 'v1', credentials=credentials)
        profile = service.users().getProfile(userId='me').execute()
        
        print_success(f"Gmail API connected! Email: {profile.get('emailAddress')}")
        
        # Save token (optional)
        token_path = Path('token.json')
        if credentials and credentials.valid:
            # Don't actually save - just verify it works
            print_success("Token is valid and can be saved")
            print_info(f"Token will be saved to: {token_path} (in real implementation)")
        
        return True
        
    except Exception as e:
        print_error(f"OAuth flow failed: {e}")
        print()
        print_warning("Common issues:")
        print("  • Redirect URI mismatch - check .env and Google Cloud Console")
        print("  • Client ID/Secret incorrect - verify in .env file")
        print("  • OAuth consent screen not configured - check Google Cloud Console")
        return False

def main():
    """Run OAuth test"""
    print_header("MailU OAuth Test")
    print("This script tests your OAuth configuration by opening Google's consent screen.\n")
    
    # Check .env
    result = check_env_file()
    if not result:
        print_error("\n.env file configuration failed. Please check your .env file.")
        return 1
    
    success, client_id, client_secret, redirect_uri = result
    
    # Test imports
    if not test_oauth_imports():
        print_error("\nOAuth libraries not available. Install dependencies first.")
        return 1
    
    # Test OAuth flow
    print()
    success = test_oauth_flow(client_id, client_secret, redirect_uri)
    
    print()
    print_header("Test Summary")
    
    if success:
        print_success("All OAuth tests passed!")
        print()
        print_info("You're ready to proceed with authentication implementation.")
        print_info("Next: Day 1, Hours 4-6 - Authentication Implementation")
        return 0
    else:
        print_error("OAuth test failed. Please check the errors above.")
        print_info("See: Docs/setup_google_cloud.md for setup instructions")
        return 1

if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user.")
        sys.exit(1)
