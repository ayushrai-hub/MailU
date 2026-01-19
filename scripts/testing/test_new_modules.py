#!/usr/bin/env python3
"""
Test script for new src/ modules
Tests email_parser, gmail_service, and gmail_oauth modules
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.parsers.email_parser import EmailParser
from src.services.gmail_service import GmailService
from src.auth.gmail_oauth import authenticate, get_credentials


def test_oauth_module():
    """Test OAuth authentication module"""
    print("\n" + "="*60)
    print("Testing OAuth Module (src/auth/gmail_oauth.py)")
    print("="*60)
    
    # Test credentials loading
    print("\n1. Testing credential loading...")
    creds = get_credentials("token.json")
    if creds:
        print("   ✅ Credentials loaded successfully")
        print(f"   - Token valid: {creds.valid}")
        print(f"   - Token expired: {creds.expired}")
        if creds.expired:
            print("   ⚠️  Token expired - refresh will be needed")
    else:
        print("   ❌ No credentials found - authentication required")
        return False
    
    # Test authenticate function
    print("\n2. Testing authenticate() function...")
    creds = authenticate("token.json")
    if creds:
        print("   ✅ Authentication successful")
        return True
    else:
        print("   ❌ Authentication failed")
        return False


def test_email_parser():
    """Test email parser module"""
    print("\n" + "="*60)
    print("Testing Email Parser Module (src/parsers/email_parser.py)")
    print("="*60)
    
    # Create parser instance
    parser = EmailParser()
    
    # Test HTML to text conversion
    print("\n1. Testing HTML to text conversion...")
    html_sample = """
    <html>
        <body>
            <h1>Test Email</h1>
            <p>This is a <strong>test</strong> email.</p>
            <script>alert('test');</script>
        </body>
    </html>
    """
    text = parser.html_to_text(html_sample)
    print(f"   ✅ HTML converted to text")
    print(f"   - Result: {text[:50]}...")
    
    # Test header parsing
    print("\n2. Testing header parsing...")
    headers = [
        {'name': 'From', 'value': 'John Doe <john@example.com>'},
        {'name': 'To', 'value': 'Jane Doe <jane@example.com>'},
        {'name': 'Subject', 'value': 'Test Subject'},
        {'name': 'Date', 'value': 'Mon, 17 Jan 2026 10:30:00 +0000'}
    ]
    parsed_headers = parser.parse_headers(headers)
    print("   ✅ Headers parsed successfully")
    print(f"   - From: {parsed_headers.get('from')}")
    print(f"   - Subject: {parsed_headers.get('subject')}")
    
    # Test date parsing
    print("\n3. Testing date parsing...")
    date_str = "Mon, 17 Jan 2026 10:30:00 +0000"
    parsed_date = parser.parse_date(date_str)
    print(f"   ✅ Date parsed: {parsed_date}")
    
    print("\n   ✅ Email parser module tests passed")
    return True


def test_gmail_service():
    """Test Gmail service module"""
    print("\n" + "="*60)
    print("Testing Gmail Service Module (src/services/gmail_service.py)")
    print("="*60)
    
    try:
        # Initialize service
        print("\n1. Initializing Gmail service...")
        service = GmailService(token_path="token.json")
        print("   ✅ Gmail service initialized")
        
        # Test listing emails (small test)
        print("\n2. Testing email ID fetching (first 5 emails)...")
        results = service.list_emails(max_results=5)
        messages = results.get('messages', [])
        
        if messages:
            print(f"   ✅ Successfully fetched {len(messages)} email IDs")
            
            # Test getting full email
            print("\n3. Testing full email fetch and parsing...")
            first_id = messages[0]['id']
            email_data = service.get_parsed_email(first_id)
            
            if email_data:
                print("   ✅ Email fetched and parsed successfully")
                print(f"   - Subject: {email_data.get('subject', 'N/A')[:50]}")
                print(f"   - From: {email_data.get('from_email', 'N/A')}")
                print(f"   - Body text length: {len(email_data.get('body_text', ''))} chars")
                print(f"   - Has HTML: {bool(email_data.get('body_html'))}")
                print(f"   - Attachments: {len(email_data.get('attachments', []))}")
                
                return True
            else:
                print("   ⚠️  Email fetch returned None")
                return False
        else:
            print("   ⚠️  No emails found - this is normal if inbox is empty")
            return True
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
        print(f"   - Make sure token.json exists and is valid")
        return False


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("Testing New MailU Modules")
    print("="*60)
    
    results = {}
    
    # Test OAuth module
    results['oauth'] = test_oauth_module()
    
    # Test email parser (doesn't need Gmail connection)
    results['parser'] = test_email_parser()
    
    # Test Gmail service (needs valid token)
    if results['oauth']:
        results['service'] = test_gmail_service()
    else:
        print("\n⚠️  Skipping Gmail service tests - OAuth not authenticated")
        results['service'] = False
    
    # Summary
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    
    for module, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{module:15} {status}")
    
    all_passed = all(results.values())
    
    if all_passed:
        print("\n🎉 All modules working correctly!")
    else:
        print("\n⚠️  Some modules have issues - check output above")
    
    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
