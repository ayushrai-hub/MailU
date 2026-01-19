"""
Gmail Label Service

Service for filtering and organizing emails by Gmail labels.
Provides query builders for common label-based filters.
"""

import logging
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, not_
from sqlalchemy.orm import Query

from src.models.email_models import Email

logger = logging.getLogger(__name__)


class LabelService:
    """Service for Gmail label-based filtering and organization."""
    
    # Gmail system labels
    GMAIL_LABELS = {
        'INBOX': 'INBOX',
        'STARRED': 'STARRED',
        'SENT': 'SENT',
        'DRAFTS': 'DRAFT',
        'SPAM': 'SPAM',
        'TRASH': 'TRASH',
        'IMPORTANT': 'IMPORTANT',
        'CATEGORY_PROMOTIONS': 'CATEGORY_PROMOTIONS',
        'CATEGORY_PURCHASES': 'CATEGORY_PURCHASES',
        'SNOOZED': 'SNOOZED',
        'SCHEDULED': 'SCHEDULED',
        'UNREAD': 'UNREAD',
    }
    
    def __init__(self, session: Session, user_email: Optional[str] = None):
        """
        Initialize label service.
        
        Args:
            session: Database session
            user_email: User's email address (for detecting sent emails)
        """
        self.session = session
        self.user_email = user_email
    
    def _has_label(self, label: str) -> Query:
        """Check if email has specific label in labels JSON."""
        # SQLite JSON query: labels LIKE '%"label"%'
        return self.session.query(Email).filter(
            Email.labels.contains(f'"{label}"')
        )
    
    def get_inbox_emails(
        self,
        include_starred: bool = True,
        include_important: bool = True
    ) -> Query:
        """
        Get emails in inbox (not spam, not trash, not drafts).
        
        Args:
            include_starred: Include starred emails
            include_important: Include important emails
            
        Returns:
            SQLAlchemy query object
        """
        query = self.session.query(Email).filter(
            ~self._has_label_filter('SPAM'),
            ~self._has_label_filter('TRASH'),
            ~self._has_label_filter('DRAFT')
        )
        
        # Filter out sent emails if user_email is known
        if self.user_email:
            query = query.filter(Email.from_email != self.user_email)
        
        return query
    
    def get_starred_emails(self) -> Query:
        """Get all starred emails."""
        return self.session.query(Email).filter(Email.starred == True)
    
    def get_sent_emails(self) -> Query:
        """Get all sent emails."""
        if self.user_email:
            # Emails where user is sender
            return self.session.query(Email).filter(Email.from_email == self.user_email)
        else:
            # Fallback to label check
            return self._has_label_filter('SENT')
    
    def get_drafts(self) -> Query:
        """Get all draft emails."""
        return self._has_label_filter('DRAFT')
    
    def get_spam_emails(self) -> Query:
        """Get all spam emails."""
        return self._has_label_filter('SPAM')
    
    def get_trash_emails(self) -> Query:
        """Get all trashed/deleted emails."""
        return self._has_label_filter('TRASH')
    
    def get_important_emails(self) -> Query:
        """Get all important emails."""
        return self._has_label_filter('IMPORTANT')
    
    def get_purchases_emails(self) -> Query:
        """Get purchase-related emails."""
        return self.session.query(Email).filter(
            or_(
                self._has_label_filter('CATEGORY_PURCHASES'),
                Email.category.in_(['payments', 'transactional'])
            )
        )
    
    def get_snoozed_emails(self) -> Query:
        """Get snoozed emails."""
        return self._has_label_filter('SNOOZED')
    
    def get_scheduled_emails(self) -> Query:
        """Get scheduled emails."""
        return self._has_label_filter('SCHEDULED')
    
    def get_unread_emails(self) -> Query:
        """Get unread emails."""
        return self.session.query(Email).filter(Email.read == False)
    
    def get_all_mail(self) -> Query:
        """Get all mail (no filters)."""
        return self.session.query(Email)
    
    def _has_label_filter(self, label: str):
        """Create filter condition for label presence in JSON column."""
        # For SQLite, we check if label string exists in labels JSON
        # Labels are stored as JSON array, so we check for the label
        return Email.labels.contains(f'"{label}"') | Email.labels.contains(f"'{label}'")
    
    def filter_by_label(self, label_name: str) -> Optional[Query]:
        """
        Filter emails by label name.
        
        Args:
            label_name: Name of label (case-insensitive)
            
        Returns:
            SQLAlchemy query or None if label not recognized
        """
        label_upper = label_name.upper()
        
        # Map label names to methods
        label_methods = {
            'INBOX': self.get_inbox_emails,
            'STARRED': self.get_starred_emails,
            'SENT': self.get_sent_emails,
            'DRAFTS': self.get_drafts,
            'DRAFT': self.get_drafts,
            'SPAM': self.get_spam_emails,
            'TRASH': self.get_trash_emails,
            'BIN': self.get_trash_emails,
            'IMPORTANT': self.get_important_emails,
            'PURCHASES': self.get_purchases_emails,
            'SNOOZED': self.get_snoozed_emails,
            'SCHEDULED': self.get_scheduled_emails,
            'UNREAD': self.get_unread_emails,
            'ALL': self.get_all_mail,
            'ALL_MAIL': self.get_all_mail,
        }
        
        method = label_methods.get(label_upper)
        if method:
            return method()
        else:
            logger.warning(f"Unknown label: {label_name}")
            return None
    
    def get_label_stats(self) -> Dict[str, int]:
        """
        Get statistics for each label.
        
        Returns:
            Dictionary with label names and counts
        """
        stats = {}
        
        stats['inbox'] = self.get_inbox_emails().count()
        stats['starred'] = self.get_starred_emails().count()
        stats['sent'] = self.get_sent_emails().count()
        stats['drafts'] = self.get_drafts().count()
        stats['spam'] = self.get_spam_emails().count()
        stats['trash'] = self.get_trash_emails().count()
        stats['important'] = self.get_important_emails().count()
        stats['purchases'] = self.get_purchases_emails().count()
        stats['snoozed'] = self.get_snoozed_emails().count()
        stats['scheduled'] = self.get_scheduled_emails().count()
        stats['unread'] = self.get_unread_emails().count()
        stats['all'] = self.get_all_mail().count()
        
        return stats
    
    def get_emails_with_multiple_labels(self, label_names: List[str]) -> Query:
        """
        Get emails that have all specified labels.
        
        Args:
            label_names: List of label names
            
        Returns:
            SQLAlchemy query
        """
        query = self.session.query(Email)
        
        for label in label_names:
            query = query.filter(self._has_label_filter(label))
        
        return query
