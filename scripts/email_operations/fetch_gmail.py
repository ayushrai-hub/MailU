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
        
        service = build("gmail", "v1", credentials=creds)
        return service
    except ImportError:
        # Fallback to direct loading if app modules not available
        token_path = Path("token.json")
        if not token_path.exists():
            raise FileNotFoundError("token.json not found. Please authenticate first.")
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
        service = build("gmail", "v1", credentials=creds)
        return service

def fetch_messages(max_results=100):
    service = get_gmail_service()

    results = service.users().messages().list(
        userId="me",
        maxResults=max_results,
    ).execute()

    messages = results.get("messages", [])
    print(f"Fetched {len(messages)} message IDs")

    return messages

if __name__ == "__main__":
    fetch_messages(50)
