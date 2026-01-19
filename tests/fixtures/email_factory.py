"""
Email Factory for Test Data Generation

Provides factory functions to generate test email data with various configurations.
Implements the Factory pattern for DRY test data creation.
"""

import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from src.models.email_models import Email


class EmailFactory:
    """Factory for generating Email test instances"""
    
    @staticmethod
    def build(**kwargs) -> Email:
        """
        Build Email instance with default values and optional overrides.
        
        Args:
            **kwargs: Fields to override defaults
            
        Returns:
            Email instance (not saved to database)
        """
        defaults = {
            "gmail_id": f"test_{uuid.uuid4().hex[:12]}",
            "thread_id": f"thread_{uuid.uuid4().hex[:8]}",
            "subject": "Test Email Subject",
            "from_name": "Test Sender",
            "from_email": "sender@gmail.com",
            "to_emails": [{"name": "Test Recipient", "email": "recipient@gmail.com"}],
            "cc_emails": [],
            "bcc_emails": [],
            "body_text": "This is a test email body with sample content for testing purposes.",
            "body_html": "<html><body><p>This is a test email body.</p></body></html>",
            "date": datetime.now(),
            "labels": ["INBOX", "UNREAD"],
            "has_attachments": False,
            "read": False,
            "starred": False,
            "gmail_link": f"https://mail.google.com/mail/u/0/#inbox/{uuid.uuid4().hex[:12]}"
        }
        defaults.update(kwargs)
        return Email(**defaults)
    
    @staticmethod
    def create(session, **kwargs) -> Email:
        """
        Create and save Email instance to database.
        
        Args:
            session: SQLAlchemy session
            **kwargs: Fields to override defaults
            
        Returns:
            Email instance (saved to database)
        """
        email = EmailFactory.build(**kwargs)
        session.add(email)
        session.commit()
        session.refresh(email)
        return email
    
    @staticmethod
    def create_batch(session, count: int, **kwargs) -> List[Email]:
        """
        Create multiple Email instances.
        
        Args:
            session: SQLAlchemy session
            count: Number of emails to create
            **kwargs: Fields to override defaults (applied to all)
            
        Returns:
            List of Email instances
        """
        emails = []
        for i in range(count):
            # Ensure unique gmail_id for each email
            unique_kwargs = kwargs.copy()
            if "gmail_id" not in unique_kwargs:
                unique_kwargs["gmail_id"] = f"test_{uuid.uuid4().hex[:12]}"
            email = EmailFactory.create(session, **unique_kwargs)
            emails.append(email)
        return emails


def create_test_email(
    gmail_id: Optional[str] = None,
    subject: Optional[str] = None,
    from_email: str = "test@example.com",
    category: Optional[str] = None,
    date: Optional[datetime] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Create test email dictionary (not ORM instance).
    
    Args:
        gmail_id: Gmail message ID
        subject: Email subject
        from_email: Sender email
        category: Email category
        date: Email date
        **kwargs: Additional fields
        
    Returns:
        Dictionary with email data
    """
    email_id = gmail_id or f"test_{uuid.uuid4().hex[:12]}"
    email_date = date or datetime.now()
    
    base_data = {
        "gmail_id": email_id,
        "thread_id": f"thread_{uuid.uuid4().hex[:8]}",
        "subject": subject or "Test Email",
        "from_name": "Test User",
        "from_email": from_email,
        "to_emails": ["recipient@example.com"],
        "cc_emails": [],
        "bcc_emails": [],
        "body_text": "This is a test email body.",
        "body_html": "<html><body>This is a test email body.</body></html>",
        "date": email_date,
        "labels": ["INBOX"],
        "has_attachments": False,
        "read": False,
        "starred": False,
        "category": category,
        "gmail_link": f"https://mail.google.com/mail/u/0/#inbox/{email_id}"
    }
    base_data.update(kwargs)
    return base_data


def create_test_emails_batch(
    count: int,
    start_date: Optional[datetime] = None,
    categories: Optional[List[str]] = None,
    from_domain: str = "example.com"
) -> List[Dict[str, Any]]:
    """
    Create batch of test email dictionaries with variations.
    
    Args:
        count: Number of emails to create
        start_date: Starting date (emails spread over time)
        categories: List of categories to distribute across emails
        from_domain: Domain for sender emails
        
    Returns:
        List of email data dictionaries
    """
    base_date = start_date or datetime.now() - timedelta(days=30)
    emails = []
    
    for i in range(count):
        # Distribute across categories
        category = None
        if categories:
            category = categories[i % len(categories)]
        
        # Spread emails over time
        email_date = base_date + timedelta(days=i, hours=i % 24)
        
        email = create_test_email(
            gmail_id=f"batch_{i}_{uuid.uuid4().hex[:8]}",
            subject=f"Test Email {i+1}",
            from_email=f"user{i}@{from_domain}",
            category=category,
            date=email_date,
            read=(i % 3 == 0),  # Every 3rd email is read
            starred=(i % 5 == 0)  # Every 5th email is starred
        )
        emails.append(email)
    
    return emails


def create_academic_email(**kwargs) -> Dict[str, Any]:
    """Create test email with academic content"""
    defaults = {
        "subject": "CS101 Assignment Due Date Extended",
        "from_email": "professor@university.edu",
        "body_text": "Your assignment deadline has been extended to next week. Please submit your work on time.",
        "category": "academic",
        "labels": ["INBOX", "IMPORTANT"]
    }
    defaults.update(kwargs)
    return create_test_email(**defaults)


def create_promotional_email(**kwargs) -> Dict[str, Any]:
    """Create test email with promotional content"""
    defaults = {
        "subject": "50% OFF - Limited Time Offer!",
        "from_email": "deals@shopping.com",
        "body_text": "Get 50% off all items this weekend only! Shop now for amazing deals.",
        "category": "promotional",
        "labels": ["INBOX", "CATEGORY_PROMOTIONS"]
    }
    defaults.update(kwargs)
    return create_test_email(**defaults)


def create_newsletter_email(**kwargs) -> Dict[str, Any]:
    """Create test email with newsletter content"""
    defaults = {
        "subject": "Weekly Tech Newsletter - January 2026",
        "from_email": "newsletter@techblog.com",
        "body_text": "Here are this week's top tech stories and trends.",
        "category": "newsletter",
        "labels": ["INBOX"]
    }
    defaults.update(kwargs)
    return create_test_email(**defaults)


def create_email_with_attachments(attachment_count: int = 3, **kwargs) -> Dict[str, Any]:
    """Create test email with attachments"""
    defaults = {
        "subject": "Documents for Review",
        "has_attachments": True,
        "body_text": f"Please find {attachment_count} attached documents for your review."
    }
    defaults.update(kwargs)
    return create_test_email(**defaults)


def create_long_email(**kwargs) -> Dict[str, Any]:
    """Create test email with very long content"""
    long_body = " ".join(["This is sentence number {}.".format(i) for i in range(1000)])
    defaults = {
        "subject": "Detailed Project Report - Q1 2026",
        "body_text": long_body,
        "from_email": "manager@company.com"
    }
    defaults.update(kwargs)
    return create_test_email(**defaults)


def create_thread_emails(count: int, thread_id: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Create emails that belong to the same thread.
    
    Args:
        count: Number of emails in thread
        thread_id: Thread ID (generated if not provided)
        
    Returns:
        List of email dictionaries in the same thread
    """
    thread = thread_id or f"thread_{uuid.uuid4().hex[:12]}"
    base_date = datetime.now() - timedelta(hours=count)
    
    emails = []
    for i in range(count):
        email_date = base_date + timedelta(hours=i)
        email = create_test_email(
            thread_id=thread,
            subject=f"Re: Discussion Topic" if i > 0 else "Discussion Topic",
            from_email=f"user{i % 2}@example.com",  # Alternate between 2 users
            date=email_date,
            body_text=f"Message {i+1} in the conversation thread."
        )
        emails.append(email)
    
    return emails
