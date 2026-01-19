"""
Test helper utilities for MailU tests.
"""
from datetime import datetime
from typing import Dict, Any


def create_sample_email_data(gmail_id: str = "test123", **overrides) -> Dict[str, Any]:
    """Create sample email data with optional overrides"""
    base_data = {
        "gmail_id": gmail_id,
        "thread_id": "thread123",
        "subject": "Test Email",
        "from_name": "Test User",
        "from_email": "test@gmail.com",
        "to_emails": ["recipient@gmail.com"],
        "cc_emails": [],
        "bcc_emails": [],
        "body_text": "This is a test email body",
        "body_html": "<html><body>This is a test email body</body></html>",
        "date": datetime.now(),
        "labels": ["INBOX", "UNREAD"],
        "has_attachments": False,
        "read": False,
        "starred": False,
        "gmail_link": f"https://mail.google.com/mail/u/0/#inbox/{gmail_id}"
    }
    base_data.update(overrides)
    return base_data


def create_sample_parsed_email(**overrides) -> Dict[str, Any]:
    """Create sample parsed email dict"""
    base_data = {
        "gmail_id": "test_email_123",
        "thread_id": "thread_123",
        "subject": "Test Email Subject",
        "from_email": "sender@example.com",
        "from_name": "Test Sender",
        "to_emails": ["recipient@example.com"],
        "to_email": "recipient@example.com",
        "cc_emails": [],
        "bcc_emails": [],
        "date": "Mon, 17 Jan 2026 10:30:00 +0000",
        "date_parsed": "2026-01-17T10:30:00+00:00",
        "body_text": "Plain text email body",
        "body_html": "<html><body>HTML email body</body></html>",
        "snippet": "Email preview text...",
        "labels": ["INBOX", "UNREAD"],
        "attachments": [],
        "headers": {},
        "thread_info": {}
    }
    base_data.update(overrides)
    return base_data


def assert_email_matches_data(email_obj, email_data: Dict[str, Any]):
    """Assert that an Email object matches the provided data"""
    assert email_obj.gmail_id == email_data.get("gmail_id")
    assert email_obj.subject == email_data.get("subject")
    assert email_obj.from_email == email_data.get("from_email")
    assert email_obj.body_text == email_data.get("body_text")
    assert email_obj.read == email_data.get("read", False)
    assert email_obj.starred == email_data.get("starred", False)
