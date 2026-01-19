"""
Data Validator Module
Validates and cleans email data for quality assurance
"""

import logging
import re
from datetime import datetime
from typing import List, Tuple, Dict, Optional
from bs4 import BeautifulSoup
from email_validator import validate_email, EmailNotValidError

from src.models.email_models import Email, Attachment
from src.db.database import get_engine, get_session_local

logger = logging.getLogger(__name__)


class DataValidator:
    """Validator for email data quality"""
    
    # Required fields for email completeness
    REQUIRED_FIELDS = ['gmail_id', 'from_email', 'subject', 'date', 'body_text']
    
    def __init__(self, database_url: str = "sqlite:///./mailu.db"):
        """
        Initialize data validator.
        
        Args:
            database_url: Database connection URL
        """
        self.engine = get_engine(database_url)
        self.SessionLocal = get_session_local(self.engine)
    
    def validate_email(self, email_obj: Email) -> Tuple[bool, List[str]]:
        """
        Validate a single email object.
        
        Args:
            email_obj: Email model instance
            
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        # Check required fields
        if not email_obj.gmail_id:
            errors.append("Missing gmail_id")
        if not email_obj.from_email:
            errors.append("Missing from_email")
        if not email_obj.subject:
            errors.append("Missing subject")
        if not email_obj.date:
            errors.append("Missing date")
        if not email_obj.body_text and not email_obj.body_html:
            errors.append("Missing body_text and body_html")
        
        # Validate email address format
        if email_obj.from_email:
            if not self._is_valid_email_address(email_obj.from_email):
                errors.append(f"Invalid from_email format: {email_obj.from_email}")
        
        # Validate date
        if email_obj.date:
            if email_obj.date > datetime.now():
                errors.append(f"Future date detected: {email_obj.date}")
        
        # Validate HTML content
        if email_obj.body_html:
            html_errors = self._validate_html(email_obj.body_html)
            errors.extend(html_errors)
        
        # Check body_text extraction
        if email_obj.body_html and not email_obj.body_text:
            errors.append("body_html exists but body_text is empty")
        
        is_valid = len(errors) == 0
        return is_valid, errors
    
    def validate_all_emails(self) -> Dict:
        """
        Validate all emails in database.
        
        Returns:
            Dictionary with validation statistics:
            - total_emails: Total number of emails
            - valid_count: Number of valid emails
            - invalid_count: Number of invalid emails
            - error_breakdown: Dict of error types and counts
            - missing_fields: Dict of missing field counts
            - invalid_emails: Dict of email_id to errors
        """
        session = self.SessionLocal()
        stats = {
            'total_emails': 0,
            'valid_count': 0,
            'invalid_count': 0,
            'error_breakdown': {},
            'missing_fields': {},
            'invalid_emails': {}
        }
        
        try:
            emails = session.query(Email).all()
            stats['total_emails'] = len(emails)
            
            for email in emails:
                is_valid, errors = self.validate_email(email)
                
                if is_valid:
                    stats['valid_count'] += 1
                else:
                    stats['invalid_count'] += 1
                    stats['invalid_emails'][email.gmail_id] = errors
                    
                    # Track error types
                    for error in errors:
                        error_type = error.split(':')[0] if ':' in error else error
                        stats['error_breakdown'][error_type] = stats['error_breakdown'].get(error_type, 0) + 1
                    
                    # Track missing fields
                    if not email.gmail_id:
                        stats['missing_fields']['gmail_id'] = stats['missing_fields'].get('gmail_id', 0) + 1
                    if not email.from_email:
                        stats['missing_fields']['from_email'] = stats['missing_fields'].get('from_email', 0) + 1
                    if not email.subject:
                        stats['missing_fields']['subject'] = stats['missing_fields'].get('subject', 0) + 1
                    if not email.date:
                        stats['missing_fields']['date'] = stats['missing_fields'].get('date', 0) + 1
                    if not email.body_text and not email.body_html:
                        stats['missing_fields']['body'] = stats['missing_fields'].get('body', 0) + 1
        
        finally:
            session.close()
        
        # Calculate success rate
        if stats['total_emails'] > 0:
            stats['success_rate'] = (stats['valid_count'] / stats['total_emails']) * 100
        else:
            stats['success_rate'] = 0.0
        
        return stats
    
    def clean_email_data(self, email_data: Dict) -> Dict:
        """
        Clean and normalize email data.
        
        Args:
            email_data: Dictionary with email data
            
        Returns:
            Cleaned email data dictionary
        """
        cleaned = email_data.copy()
        
        # Clean HTML content
        if 'body_html' in cleaned and cleaned['body_html']:
            cleaned['body_html'] = self._clean_html(cleaned['body_html'])
        
        # Ensure body_text exists if body_html exists
        if cleaned.get('body_html') and not cleaned.get('body_text'):
            cleaned['body_text'] = self._html_to_text(cleaned['body_html'])
        
        # Normalize whitespace in body_text
        if 'body_text' in cleaned and cleaned['body_text']:
            cleaned['body_text'] = self._normalize_whitespace(cleaned['body_text'])
        
        # Clean subject
        if 'subject' in cleaned and cleaned['subject']:
            cleaned['subject'] = cleaned['subject'].strip()
        
        # Normalize email addresses
        if 'from_email' in cleaned and cleaned['from_email']:
            cleaned['from_email'] = cleaned['from_email'].strip().lower()
        
        return cleaned
    
    def fix_common_issues(self) -> Dict:
        """
        Auto-fix common data quality issues.
        
        Returns:
            Dictionary with fix statistics
        """
        session = self.SessionLocal()
        stats = {
            'emails_fixed': 0,
            'body_text_extracted': 0,
            'html_cleaned': 0,
            'whitespace_normalized': 0,
            'errors': 0
        }
        
        try:
            emails = session.query(Email).all()
            
            for email in emails:
                fixed = False
                
                # Fix: Extract body_text from body_html if missing
                if email.body_html and not email.body_text:
                    email.body_text = self._html_to_text(email.body_html)
                    stats['body_text_extracted'] += 1
                    fixed = True
                
                # Fix: Clean HTML content
                if email.body_html:
                    cleaned_html = self._clean_html(email.body_html)
                    if cleaned_html != email.body_html:
                        email.body_html = cleaned_html
                        stats['html_cleaned'] += 1
                        fixed = True
                
                # Fix: Normalize whitespace
                if email.body_text:
                    normalized = self._normalize_whitespace(email.body_text)
                    if normalized != email.body_text:
                        email.body_text = normalized
                        stats['whitespace_normalized'] += 1
                        fixed = True
                
                if fixed:
                    stats['emails_fixed'] += 1
            
            session.commit()
        
        except Exception as e:
            logger.error(f"Error fixing issues: {e}")
            session.rollback()
            stats['errors'] += 1
        
        finally:
            session.close()
        
        return stats
    
    def _is_valid_email_address(self, email: str) -> bool:
        """
        Validate email address format.
        
        Args:
            email: Email address string (may include display name)
            
        Returns:
            True if valid, False otherwise
        """
        if not email:
            return False
        
        # Extract email from "Name <email@domain.com>" format
        import re
        email_pattern = r'[\w\.-]+@[\w\.-]+\.\w+'
        matches = re.findall(email_pattern, email)
        
        if matches:
            # Use the first email found
            email_addr = matches[0]
        else:
            # Use the whole string if no pattern match
            email_addr = email.strip()
        
        try:
            validate_email(email_addr)
            return True
        except EmailNotValidError:
            return False
    
    def _validate_html(self, html: str) -> List[str]:
        """
        Validate HTML content.
        
        Args:
            html: HTML string
            
        Returns:
            List of validation errors
        """
        errors = []
        
        if not html:
            return errors
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # Check for common malformed HTML issues
            # (BeautifulSoup is lenient, so this is mainly for encoding issues)
            
        except Exception as e:
            errors.append(f"HTML parsing error: {str(e)}")
        
        return errors
    
    def _clean_html(self, html: str) -> str:
        """
        Clean HTML content.
        
        Args:
            html: HTML string
            
        Returns:
            Cleaned HTML string
        """
        if not html:
            return html
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Get cleaned HTML
            cleaned = str(soup)
            
            return cleaned
        
        except Exception as e:
            logger.warning(f"Error cleaning HTML: {e}")
            return html
    
    def _html_to_text(self, html: str) -> str:
        """
        Extract plain text from HTML.
        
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
            text = self._normalize_whitespace(text)
            
            return text
        
        except Exception as e:
            logger.warning(f"Error extracting text from HTML: {e}")
            return html
    
    def _normalize_whitespace(self, text: str) -> str:
        """
        Normalize whitespace in text.
        
        Args:
            text: Text string
            
        Returns:
            Normalized text string
        """
        if not text:
            return text
        
        # Split lines and strip
        lines = (line.strip() for line in text.splitlines())
        # Split multiple spaces
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        # Join non-empty chunks
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        return text
