"""
Email Parser Module
Extracts and parses email content from Gmail API messages
"""

import base64
import binascii
import logging
from datetime import datetime
from email.utils import parsedate_to_datetime
from typing import Dict, List, Optional, Tuple
from bs4 import BeautifulSoup

# Setup logging
logger = logging.getLogger(__name__)


class EmailParser:
    """Parser for Gmail API email messages"""
    
    @staticmethod
    def decode_base64(data: str) -> str:
        """
        Decode base64 email data
        
        Args:
            data: Base64 encoded string
            
        Returns:
            Decoded string
        """
        try:
            return base64.urlsafe_b64decode(data.encode("ASCII")).decode('utf-8')
        except (ValueError, UnicodeDecodeError, binascii.Error) as e:
            # Try with padding if it fails
            logger.debug(f"Base64 decode failed, trying with padding: {e}")
            try:
                return base64.urlsafe_b64decode(
                    data.encode('ASCII') + b'=='
                ).decode('utf-8', errors='ignore')
            except (ValueError, UnicodeDecodeError, binascii.Error) as e2:
                logger.warning(f"Base64 decode failed even with padding: {e2}")
                return ""  # Return empty string as fallback
    
    @staticmethod
    def parse_email_body(message_data: Dict) -> Tuple[str, str]:
        """
        Extract plain text and HTML body from email message
        
        Args:
            message_data: Gmail API message dict with 'payload' key
            
        Returns:
            Tuple of (body_text, body_html)
        """
        body_text = ""
        body_html = ""
        
        payload = message_data.get('payload', {})
        
        def extract_from_part(part: Dict) -> Tuple[str, str]:
            """Recursively extract text from email parts"""
            text = ""
            html = ""
            
            if 'parts' in part:
                # Multi-part message
                for subpart in part['parts']:
                    sub_text, sub_html = extract_from_part(subpart)
                    text += sub_text
                    html += sub_html
            else:
                # Single part
                body_data = part.get('body', {}).get('data')
                if body_data:
                    content = EmailParser.decode_base64(body_data)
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
                content = EmailParser.decode_base64(body_data)
                mime_type = payload.get('mimeType', '')
                if 'text/plain' in mime_type:
                    body_text = content
                elif 'text/html' in mime_type:
                    body_html = content
        else:
            # Multi-part message
            body_text, body_html = extract_from_part(payload)
        
        return body_text.strip(), body_html.strip()
    
    @staticmethod
    def html_to_text(html: str) -> str:
        """
        Convert HTML to plain text using BeautifulSoup
        
        Args:
            html: HTML string
            
        Returns:
            Plain text string
        """
        if not html:
            return ""
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Get text and clean up whitespace
            text = soup.get_text()
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = '\n'.join(chunk for chunk in chunks if chunk)
            
            return text
        except Exception as e:
            # If parsing fails, return original HTML or empty
            return html
    
    @staticmethod
    def parse_headers(headers: list) -> Dict[str, str]:
        """
        Parse email headers into a dictionary
        
        Args:
            headers: List of header dicts with 'name' and 'value' keys
            
        Returns:
            Dictionary of header names (lowercase) to values
        """
        return {h['name'].lower(): h['value'] for h in headers}
    
    @staticmethod
    def parse_date(date_str: Optional[str]) -> Optional[str]:
        """
        Parse date string to ISO format
        
        Args:
            date_str: Date string from email header
            
        Returns:
            ISO format date string or None
        """
        if not date_str:
            return None
        
        try:
            dt = parsedate_to_datetime(date_str)
            return dt.isoformat()
        except (ValueError, TypeError, AttributeError) as e:
            logger.debug(f"Failed to parse date string \'{date_str}\': {e}")
            return None
    
    @staticmethod
    def parse_attachments(message_data: Dict) -> list:
        """
        Extract attachment metadata from email message
        
        Args:
            message_data: Gmail API message dict with 'payload' key
            
        Returns:
            List of attachment dicts with filename, mime_type, size, gmail_id
        """
        attachments = []
        payload = message_data.get('payload', {})
        
        def extract_from_part(part: Dict):
            """Recursively extract attachments from email parts"""
            if 'parts' in part:
                for subpart in part['parts']:
                    extract_from_part(subpart)
            else:
                filename = part.get('filename', '')
                if filename:
                    body = part.get('body', {})
                    attachments.append({
                        'filename': filename,
                        'mime_type': part.get('mimeType', ''),
                        'size': body.get('size', 0),
                        'gmail_attachment_id': body.get('attachmentId', '')
                    })
        
        extract_from_part(payload)
        return attachments
    
    @staticmethod
    def extract_thread_info(message: Dict) -> Dict:
        """
        Extract thread information from email message
        
        Args:
            message: Gmail API message dict
            
        Returns:
            Dictionary with thread information:
            - thread_id: Thread ID
            - message_id: Message ID
            - in_reply_to: In-Reply-To header
            - references: References header
        """
        payload = message.get('payload', {})
        headers = {h['name'].lower(): h['value'] for h in payload.get('headers', [])}
        
        thread_info = {
            'thread_id': message.get('threadId', ''),
            'message_id': message.get('id', ''),
            'in_reply_to': headers.get('in-reply-to', ''),
            'references': headers.get('references', '')
        }
        
        logger.debug(f"Extracted thread info for message {thread_info['message_id']}")
        return thread_info
    
    @classmethod
    def parse_message(cls, message: Dict) -> Dict:
        """
        Parse a complete Gmail API message into structured email data
        
        Args:
            message: Gmail API message dict (from messages().get())
            
        Returns:
            Dictionary with parsed email fields:
            - gmail_id, thread_id
            - subject, from_email, to_email, date, date_parsed
            - body_text, body_html
            - snippet, labels
            - attachments
            
        Raises:
            ValueError: If message is invalid or missing required fields
        """
        # Input validation
        if not message:
            raise ValueError("Message cannot be None or empty")
        
        if not isinstance(message, dict):
            raise ValueError(f"Message must be a dict, got {type(message)}")
        
        if 'id' not in message:
            raise ValueError("Message must contain 'id' field")
        
        payload = message.get('payload', {})
        headers = cls.parse_headers(payload.get('headers', []))
        
        # Extract body content
        body_text, body_html = cls.parse_email_body(message)
        
        # If no plain text but we have HTML, convert HTML to text
        if not body_text and body_html:
            body_text = cls.html_to_text(body_html)
        
        # Parse date
        date_str = headers.get('date', '')
        date_parsed = cls.parse_date(date_str)
        
        # Extract attachments
        attachments = cls.parse_attachments(message)
        
        # Extract thread information
        thread_info = cls.extract_thread_info(message)
        
        # Extract email relationships (forwarded, reply detection)
        relationship_info = cls.extract_relationships(headers, body_text, body_html, thread_info)
        
        # Extract links from email content
        links = cls.extract_links(body_text, body_html)
        
        email_data = {
            'gmail_id': message['id'],
            'thread_id': message.get('threadId', ''),
            'subject': headers.get('subject', '(no subject)'),
            'from_email': headers.get('from', ''),
            'from_name': cls._extract_name_from_email(headers.get('from', '')),
            'to_emails': cls._parse_email_list(headers.get('to', '')),
            'cc_emails': cls._parse_email_list(headers.get('cc', '')),
            'bcc_emails': cls._parse_email_list(headers.get('bcc', '')),
            'reply_to': headers.get('reply-to', ''),
            'to_email': headers.get('to', ''),  # Keep for backward compatibility
            'date': date_str,
            'date_parsed': date_parsed,
            'body_text': body_text,
            'body_html': body_html,
            'snippet': message.get('snippet', ''),
            'labels': message.get('labelIds', []),
            'attachments': attachments,
            'headers': headers,
            'thread_info': thread_info,
            'relationship_info': relationship_info,
            'extracted_links': links
        }
        
        logger.debug(f"Parsed email: {email_data['gmail_id']} - {email_data['subject'][:50]}")
        return email_data
    
    @staticmethod
    def _parse_email_list(email_string: str) -> List[str]:
        """
        Parse comma-separated email list
        
        Args:
            email_string: Comma-separated email addresses
            
        Returns:
            List of email addresses
        """
        if not email_string:
            return []
        
        import re
        # Extract email addresses using regex
        email_pattern = r'[\w\.-]+@[\w\.-]+\.\w+'
        emails = re.findall(email_pattern, email_string)
        return emails
    
    @staticmethod
    def _extract_name_from_email(email_header: str) -> str:
        """
        Extract display name from email header
        e.g., "John Doe <john@example.com>" -> "John Doe"
        
        Args:
            email_header: Email header string
            
        Returns:
            Display name or empty string
        """
        if not email_header:
            return ""
        
        # Try to extract name from "Name <email>" format
        if '<' in email_header and '>' in email_header:
            name = email_header.split('<')[0].strip().strip('"').strip("'")
            return name
        
        return ""
    
    @staticmethod
    def extract_relationships(headers: Dict, body_text: str, body_html: str, thread_info: Dict) -> Dict:
        """
        Extract email relationships (forwarded, reply).
        
        Args:
            headers: Email headers dictionary
            body_text: Plain text body
            body_html: HTML body
            thread_info: Thread information dictionary
            
        Returns:
            Dictionary with relationship information
        """
        subject = headers.get('subject', '')
        
        # Detect forwarded email
        is_forwarded = False
        forwarded_metadata = {}
        if subject and any(indicator in subject.lower() for indicator in ['fwd:', 'forwarded']):
            is_forwarded = True
        elif body_text:
            forwarded_indicators = ['begin forwarded message', 'forwarded message', 'original message']
            if any(indicator in body_text.lower() for indicator in forwarded_indicators):
                is_forwarded = True
        
        # Detect reply
        is_reply = False
        reply_depth = 0
        original_subject = subject
        if subject:
            reply_matches = __import__('re').findall(r'\bre:\s*', subject, __import__('re').IGNORECASE)
            reply_depth = len(reply_matches)
            is_reply = reply_depth > 0 or bool(thread_info.get('in_reply_to'))
            if is_reply and reply_depth > 0:
                original_subject = __import__('re').sub(r'^re:\s*', '', subject, flags=__import__('re').IGNORECASE).strip()
        
        return {
            'is_forwarded': is_forwarded,
            'is_reply': is_reply,
            'reply_depth': reply_depth,
            'original_subject': original_subject if is_reply else None,
            'in_reply_to': thread_info.get('in_reply_to'),
            'references': thread_info.get('references'),
            'forwarded_metadata': forwarded_metadata
        }
    
    @staticmethod
    def extract_links(body_text: str, body_html: str) -> List[Dict[str, str]]:
        """
        Extract links from email body.
        
        Args:
            body_text: Plain text body
            body_html: HTML body
            
        Returns:
            List of link dictionaries
        """
        import re
        links = []
        
        # Extract from HTML
        if body_html:
            html_link_pattern = r'<a[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>'
            for match in re.finditer(html_link_pattern, body_html, re.IGNORECASE | re.DOTALL):
                url = match.group(1)
                link_text = re.sub(r'<[^>]+>', '', match.group(2)).strip()
                links.append({'url': url, 'text': link_text or url, 'type': 'general'})
        
        # Extract URLs from plain text
        if body_text:
            url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
            for url in re.findall(url_pattern, body_text):
                if not any(link['url'] == url for link in links):
                    links.append({'url': url, 'text': url, 'type': 'general'})
        
        return links