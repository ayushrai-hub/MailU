"""
Gmail Message Factory for Test Data Generation

Provides factory functions to generate Gmail API message structures for testing.
"""

import uuid
import base64
from typing import Dict, Any, List, Optional


class GmailMessageFactory:
    """Factory for generating Gmail API message structures"""
    
    @staticmethod
    def build(
        gmail_id: Optional[str] = None,
        thread_id: Optional[str] = None,
        subject: str = "Test Subject",
        from_email: str = "sender@example.com",
        to_email: str = "recipient@example.com",
        body_text: str = "Test email body",
        body_html: Optional[str] = None,
        labels: Optional[List[str]] = None,
        has_attachments: bool = False
    ) -> Dict[str, Any]:
        """
        Build Gmail API message structure.
        
        Args:
            gmail_id: Gmail message ID
            thread_id: Gmail thread ID
            subject: Email subject
            from_email: Sender email
            to_email: Recipient email
            body_text: Plain text body
            body_html: HTML body
            labels: Gmail labels
            has_attachments: Whether email has attachments
            
        Returns:
            Dictionary mimicking Gmail API message structure
        """
        msg_id = gmail_id or f"msg_{uuid.uuid4().hex[:12]}"
        thr_id = thread_id or f"thread_{uuid.uuid4().hex[:8]}"
        
        # Encode body text to base64 (Gmail API format)
        text_encoded = base64.urlsafe_b64encode(body_text.encode()).decode()
        
        parts = [{
            "mimeType": "text/plain",
            "body": {
                "data": text_encoded
            }
        }]
        
        # Add HTML part if provided
        if body_html:
            html_encoded = base64.urlsafe_b64encode(body_html.encode()).decode()
            parts.append({
                "mimeType": "text/html",
                "body": {
                    "data": html_encoded
                }
            })
        
        # Add attachment if requested
        if has_attachments:
            parts.append({
                "filename": "test_attachment.pdf",
                "mimeType": "application/pdf",
                "body": {
                    "size": 1024,
                    "attachmentId": f"att_{uuid.uuid4().hex[:8]}"
                }
            })
        
        return {
            "id": msg_id,
            "threadId": thr_id,
            "labelIds": labels or ["INBOX", "UNREAD"],
            "snippet": body_text[:100],
            "payload": {
                "mimeType": "multipart/alternative",
                "headers": [
                    {"name": "From", "value": f"Test Sender <{from_email}>"},
                    {"name": "To", "value": to_email},
                    {"name": "Subject", "value": subject},
                    {"name": "Date", "value": "Mon, 17 Jan 2026 10:30:00 +0000"}
                ],
                "parts": parts
            }
        }


def create_gmail_message(**kwargs) -> Dict[str, Any]:
    """
    Convenience function to create Gmail message structure.
    
    Args:
        **kwargs: Arguments passed to GmailMessageFactory.build()
        
    Returns:
        Gmail API message structure dictionary
    """
    return GmailMessageFactory.build(**kwargs)


def create_multipart_gmail_message(
    parts_count: int = 3,
    **kwargs
) -> Dict[str, Any]:
    """
    Create Gmail message with multiple parts.
    
    Args:
        parts_count: Number of message parts
        **kwargs: Additional arguments
        
    Returns:
        Gmail API message structure
    """
    message = GmailMessageFactory.build(**kwargs)
    
    # Add multiple text parts
    for i in range(parts_count - len(message["payload"]["parts"])):
        text = f"Additional part {i+1} content"
        encoded = base64.urlsafe_b64encode(text.encode()).decode()
        message["payload"]["parts"].append({
            "mimeType": "text/plain",
            "body": {"data": encoded}
        })
    
    return message


def create_nested_multipart_gmail_message(**kwargs) -> Dict[str, Any]:
    """
    Create Gmail message with nested multipart structure.
    
    Args:
        **kwargs: Additional arguments
        
    Returns:
        Gmail API message structure with nested parts
    """
    message = GmailMessageFactory.build(**kwargs)
    
    # Create nested structure
    message["payload"]["parts"] = [{
        "mimeType": "multipart/alternative",
        "parts": [
            {
                "mimeType": "text/plain",
                "body": {
                    "data": base64.urlsafe_b64encode(b"Plain text").decode()
                }
            },
            {
                "mimeType": "text/html",
                "body": {
                    "data": base64.urlsafe_b64encode(b"<html><body>HTML</body></html>").decode()
                }
            }
        ]
    }]
    
    return message
