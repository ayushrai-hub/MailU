#!/usr/bin/env python3
"""
Full Gmail Email Extraction Script
Fetches complete email content with parsing and pagination support
"""

import os
import sys
import json
import time
from pathlib import Path
from datetime import datetime
from email import message_from_string
from email.utils import parsedate_to_datetime
import base64
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from dotenv import load_dotenv

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# Load environment variables
load_dotenv()

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

def get_gmail_service():
    """Initialize Gmail API service with encrypted token support"""
    try:
        # Use app's credential loading which handles encryption automatically
        from src.auth.gmail_oauth import get_credentials, refresh_token
        
        token_path = "token.json"
        creds = get_credentials(token_path)
        
        if not creds:
            raise FileNotFoundError(
                "Could not load credentials. Make sure token.json or token.enc exists "
                "and ENCRYPTION_KEY is set in .env file."
            )
        
        # Refresh token if expired
        if not creds.valid:
            if creds.expired and creds.refresh_token:
                print("Token expired, refreshing...")
                if refresh_token(creds):
                    print("✓ Token refreshed successfully")
                else:
                    raise Exception("Failed to refresh expired token")
            else:
                raise Exception("Token is invalid or expired. Please re-authenticate.")
        
        service = build("gmail", "v1", credentials=creds)
        return service
    except ImportError as e:
        # Fallback to direct loading if app modules not available
        print(f"Warning: Could not import app modules ({e}). Trying direct token loading...")
        token_path = Path("token.json")
        if not token_path.exists():
            raise FileNotFoundError("token.json not found. Please authenticate first.")
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
        service = build("gmail", "v1", credentials=creds)
        return service


def decode_base64(data):
    """Decode base64 email data"""
    try:
        return base64.urlsafe_b64decode(data.encode('ASCII')).decode('utf-8')
    except:
        return base64.urlsafe_b64decode(data.encode('ASCII') + b'==').decode('utf-8', errors='ignore')


def parse_email_body(message_data):
    """Extract plain text and HTML body from email message"""
    body_text = ""
    body_html = ""
    
    payload = message_data.get('payload', {})
    
    def extract_from_part(part):
        """Recursively extract text from email parts"""
        text = ""
        html = ""
        
        if 'parts' in part:
            for subpart in part['parts']:
                sub_text, sub_html = extract_from_part(subpart)
                text += sub_text
                html += sub_html
        else:
            body_data = part.get('body', {}).get('data')
            if body_data:
                content = decode_base64(body_data)
                mime_type = part.get('mimeType', '')
                
                if 'text/plain' in mime_type:
                    text = content
                elif 'text/html' in mime_type:
                    html = content
        
        return text, html
    
    # Check if simple single-part message
    if 'parts' not in payload:
        body_data = payload.get('body', {}).get('data')
        if body_data:
            content = decode_base64(body_data)
            mime_type = payload.get('mimeType', '')
            if 'text/plain' in mime_type:
                body_text = content
            elif 'text/html' in mime_type:
                body_html = content
    else:
        # Multi-part message
        body_text, body_html = extract_from_part(payload)
    
    return body_text.strip(), body_html.strip()


def fetch_full_email(service, message_id):
    """Fetch full email content by message ID"""
    try:
        message = service.users().messages().get(
            userId='me',
            id=message_id,
            format='full'
        ).execute()
        
        # Extract headers
        headers = {h['name'].lower(): h['value'] for h in message['payload'].get('headers', [])}
        
        # Parse email data
        email_data = {
            'gmail_id': message['id'],
            'thread_id': message.get('threadId', ''),
            'subject': headers.get('subject', '(no subject)'),
            'from_email': headers.get('from', ''),
            'to_email': headers.get('to', ''),
            'date': headers.get('date', ''),
            'date_parsed': None,
            'body_text': '',
            'body_html': '',
            'snippet': message.get('snippet', ''),
            'labels': message.get('labelIds', [])
        }
        
        # Parse date
        try:
            if email_data['date']:
                email_data['date_parsed'] = parsedate_to_datetime(email_data['date']).isoformat()
        except:
            pass
        
        # Extract body content
        body_text, body_html = parse_email_body(message)
        email_data['body_text'] = body_text
        email_data['body_html'] = body_html
        
        return email_data
        
    except Exception as e:
        print(f"Error fetching email {message_id}: {e}")
        return None


def fetch_all_emails(max_emails=None, batch_size=100, output_file='emails.json'):
    """
    Fetch all emails with pagination
    
    Args:
        max_emails: Maximum number of emails to fetch (None = all)
        batch_size: Number of emails to fetch per batch
        output_file: Output JSON file path
    """
    service = get_gmail_service()
    
    print(f"Starting email extraction...")
    print(f"Batch size: {batch_size}")
    if max_emails:
        print(f"Max emails: {max_emails}")
    print()
    
    all_emails = []
    page_token = None
    fetched_count = 0
    
    try:
        while True:
            # Fetch message IDs with pagination
            query_params = {
                'userId': 'me',
                'maxResults': min(batch_size, max_emails - fetched_count) if max_emails else batch_size
            }
            
            if page_token:
                query_params['pageToken'] = page_token
            
            print(f"Fetching batch {len(all_emails) // batch_size + 1}... (message IDs)")
            results = service.users().messages().list(**query_params).execute()
            
            messages = results.get('messages', [])
            if not messages:
                break
            
            # Fetch full content for each message
            print(f"  Fetching full content for {len(messages)} messages...")
            for i, msg in enumerate(messages, 1):
                email_data = fetch_full_email(service, msg['id'])
                if email_data:
                    all_emails.append(email_data)
                    fetched_count += 1
                    if i % 10 == 0:
                        print(f"    Progress: {i}/{len(messages)}")
                
                # Rate limiting (stay under quota)
                time.sleep(0.1)  # 100ms delay between requests
            
            print(f"  ✓ Fetched {len(messages)} emails (Total: {len(all_emails)})")
            
            # Check if we've reached max_emails
            if max_emails and fetched_count >= max_emails:
                break
            
            # Get next page token
            page_token = results.get('nextPageToken')
            if not page_token:
                break
            
            # Progress update
            print(f"\nTotal progress: {len(all_emails)} emails fetched\n")
            time.sleep(0.2)  # Brief pause between pages
        
        # Save to JSON file
        output_path = Path(output_file)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(all_emails, f, indent=2, ensure_ascii=False)
        
        print()
        print("=" * 60)
        print(f"✓ Email extraction complete!")
        print(f"  Total emails fetched: {len(all_emails)}")
        print(f"  Output file: {output_path.absolute()}")
        print(f"  File size: {output_path.stat().st_size / 1024:.2f} KB")
        print("=" * 60)
        
        return all_emails
        
    except KeyboardInterrupt:
        print("\n\n⚠ Extraction interrupted by user")
        if all_emails:
            output_path = Path(output_file)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(all_emails, f, indent=2, ensure_ascii=False)
            print(f"  Saved {len(all_emails)} emails to {output_path}")
        return all_emails
    except Exception as e:
        print(f"\n✗ Error during extraction: {e}")
        if all_emails:
            output_path = Path(output_file)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(all_emails, f, indent=2, ensure_ascii=False)
            print(f"  Saved {len(all_emails)} emails to {output_path}")
        raise


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Fetch Gmail emails')
    parser.add_argument('--max', type=int, default=100, help='Maximum number of emails to fetch (default: 100)')
    parser.add_argument('--batch-size', type=int, default=100, help='Batch size for pagination (default: 100)')
    parser.add_argument('--output', type=str, default='emails.json', help='Output JSON file (default: emails.json)')
    
    args = parser.parse_args()
    
    print(f"""
╔══════════════════════════════════════════════════════════╗
║         Gmail Email Extraction Tool                      ║
╚══════════════════════════════════════════════════════════╝
""")
    
    fetch_all_emails(
        max_emails=args.max,
        batch_size=args.batch_size,
        output_file=args.output
    )
