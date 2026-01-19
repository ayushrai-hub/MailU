#!/usr/bin/env python3
"""
Verify OAuth Token and Test Gmail API Connection
"""

import os
import sys
import json
from pathlib import Path
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from dotenv import load_dotenv

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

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

def print_error(text):
    print(f"{RED}✗ {text}{NC}")

def print_info(text):
    print(f"{BLUE}ℹ {text}{NC}")

def verify_token():
    """Verify token.json or token.enc exists and is valid"""
    print_header("Token Verification")
    
    # Try to use the app's token loading which handles encryption
    try:
        from src.auth.gmail_oauth import get_credentials
        from src.auth.token_encryption import token_file_exists
        
        token_path = "token.json"
        
        # Check if token exists (encrypted or plain)
        if not token_file_exists(token_path):
            print_error("token.json or token.enc not found")
            print_info("Run OAuth flow: ./scripts/start_oauth_server.sh")
            return False
        
        # Check file sizes
        encrypted_path = Path("token.enc")
        plain_path = Path("token.json")
        
        if encrypted_path.exists():
            print_success(f"token.enc exists ({encrypted_path.stat().st_size} bytes)")
        if plain_path.exists():
            print_success(f"token.json exists ({plain_path.stat().st_size} bytes)")
        
        # Try to load credentials (this handles decryption)
        creds = get_credentials(token_path)
        if creds:
            print_success("Token file is valid and can be decrypted")
            print_info(f"Token valid: {creds.valid}")
            print_info(f"Token expired: {creds.expired}")
            if hasattr(creds, 'token_type'):
                print_info(f"Token type: {creds.token_type}")
            return True
        else:
            print_error("Could not load credentials from token file")
            return False
            
    except Exception as e:
        print_error(f"Error verifying token: {e}")
        # Fallback to simple file check
        token_path = Path("token.json")
        encrypted_path = Path("token.enc")
        
        if not token_path.exists() and not encrypted_path.exists():
            print_error("token.json or token.enc not found")
            print_info("Run OAuth flow: ./scripts/start_oauth_server.sh")
            return False
        
        print_success("Token file exists (but could not verify contents)")
        return False

def test_gmail_api():
    """Test Gmail API connection"""
    print_header("Gmail API Connection Test")
    
    try:
        # Use the app's credential loading which handles encryption
        from src.auth.gmail_oauth import get_credentials, refresh_token
        from src.auth.token_encryption import token_file_exists
        
        token_path = "token.json"
        
        if not token_file_exists(token_path):
            print_error("token.json or token.enc not found")
            return False
        
        # Load credentials (handles decryption automatically)
        credentials = get_credentials(token_path)
        
        if not credentials:
            print_error("Could not load credentials")
            print_info("Check that ENCRYPTION_KEY is set in .env file")
            return False
        
        # Try to refresh if expired
        if not credentials.valid:
            if credentials.expired and credentials.refresh_token:
                print_info("Token expired, attempting to refresh...")
                if refresh_token(credentials):
                    print_success("Token refreshed successfully!")
                else:
                    print_error("Token is invalid or expired")
                    print_info("You may need to run OAuth flow again")
                    return False
            else:
                print_error("Token is invalid or expired")
                print_info("You may need to run OAuth flow again")
                return False
        
        print_success("Credentials loaded and valid")
        
        # Build Gmail service
        service = build('gmail', 'v1', credentials=credentials)
        
        # Get user profile
        profile = service.users().getProfile(userId='me').execute()
        email_address = profile.get('emailAddress')
        messages_total = profile.get('messagesTotal', 0)
        threads_total = profile.get('threadsTotal', 0)
        
        print_success(f"Gmail API connected!")
        print_info(f"Email: {email_address}")
        print_info(f"Total messages: {messages_total:,}")
        print_info(f"Total threads: {threads_total:,}")
        
        # Test listing messages (first 5)
        print()
        print_info("Testing message retrieval (first 5 messages)...")
        results = service.users().messages().list(userId='me', maxResults=5).execute()
        messages = results.get('messages', [])
        
        if messages:
            print_success(f"Retrieved {len(messages)} message(s)")
            print_info("Sample message IDs:")
            for msg in messages[:3]:
                print(f"  • {msg['id']}")
        else:
            print_info("No messages found (inbox may be empty)")
        
        return True
        
    except Exception as e:
        print_error(f"Gmail API test failed: {e}")
        import traceback
        traceback.print_exc()
        print_info("Check that:")
        print("  • token.json or token.enc is valid")
        print("  • ENCRYPTION_KEY is set in .env file")
        print("  • Internet connection is active")
        print("  • Gmail API is enabled in Google Cloud Console")
        return False

def main():
    """Run verification"""
    print_header("MailU OAuth Token Verification")
    
    # Verify token file
    token_valid = verify_token()
    
    if not token_valid:
        return 1
    
    # Test Gmail API
    api_working = test_gmail_api()
    
    print()
    print_header("Verification Summary")
    
    if api_working:
        print_success("All checks passed! OAuth setup is complete.")
        print()
        print_info("Next steps:")
        print("  1. Proceed with email extraction (Day 1, Hours 7-10)")
        print("  2. Implement email fetching pipeline")
        print("  3. Start building Gmail service")
        return 0
    else:
        print_error("Gmail API test failed. Please check the errors above.")
        return 1

if __name__ == '__main__':
    import sys
    sys.exit(main())
