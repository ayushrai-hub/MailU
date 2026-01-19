"""
Thread Analysis Module for Email Intelligence System.

This module provides functionality to analyze email threads, group emails by
thread_id, extract thread metadata, and store thread information in the database.
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime
from collections import Counter
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from src.models.email_models import Email, Thread

logger = logging.getLogger(__name__)


class ThreadAnalyzer:
    """Analyze email threads and extract metadata."""
    
    def __init__(self, db_session: Session):
        """
        Initialize ThreadAnalyzer with database session.
        
        Args:
            db_session: SQLAlchemy database session
        """
        self.db_session = db_session
        logger.info("ThreadAnalyzer initialized")
    
    def analyze_all_threads(self) -> Dict:
        """
        Analyze all threads in the database.
        
        Returns:
            Dictionary with analysis results:
            - total_threads: Total number of threads analyzed
            - total_emails: Total number of emails processed
            - standalone_emails: Number of emails without thread_id
            - threads_by_size: Distribution of threads by message count
            - longest_thread: Thread with most messages
            - most_active_thread: Thread with most recent activity
        """
        logger.info("Starting analysis of all threads")
        
        # Group emails by thread
        emails_by_thread = self.group_emails_by_thread()
        
        # Analyze each thread
        threads_analyzed = 0
        standalone_count = len(emails_by_thread.get(None, []))
        threads_data = []
        
        for thread_id, emails in emails_by_thread.items():
            if thread_id is None:
                continue  # Skip standalone emails
            
            # Extract and store thread metadata
            thread_metadata = self.extract_thread_metadata(emails)
            self._store_thread(thread_id, thread_metadata)
            threads_data.append({
                'thread_id': thread_id,
                'message_count': len(emails),
                'last_activity': thread_metadata.get('last_activity'),
                'participants_count': len(thread_metadata.get('participants', []))
            })
            threads_analyzed += 1
        
        # Calculate insights
        longest_thread = max(threads_data, key=lambda x: x['message_count']) if threads_data else None
        most_active_thread = max(threads_data, key=lambda x: x['last_activity']) if threads_data else None
        
        # Count threads by size
        thread_sizes = [t['message_count'] for t in threads_data]
        threads_by_size = {
            '1': len([s for s in thread_sizes if s == 1]),
            '2-5': len([s for s in thread_sizes if 2 <= s <= 5]),
            '6-10': len([s for s in thread_sizes if 6 <= s <= 10]),
            '11-20': len([s for s in thread_sizes if 11 <= s <= 20]),
            '20+': len([s for s in thread_sizes if s > 20])
        }
        
        total_emails = sum(len(emails) for emails in emails_by_thread.values())
        
        result = {
            'total_threads': threads_analyzed,
            'total_emails': total_emails,
            'standalone_emails': standalone_count,
            'threads_by_size': threads_by_size,
            'longest_thread': longest_thread,
            'most_active_thread': most_active_thread
        }
        
        logger.info(f"Thread analysis complete: {threads_analyzed} threads, {total_emails} emails")
        return result
    
    def analyze_thread(self, thread_id: str) -> Dict:
        """
        Analyze a single thread.
        
        Args:
            thread_id: Gmail thread ID to analyze
            
        Returns:
            Dictionary with thread metadata
        """
        logger.info(f"Analyzing thread: {thread_id}")
        
        # Get all emails in thread
        emails = self.db_session.query(Email).filter(
            Email.thread_id == thread_id
        ).order_by(Email.date).all()
        
        if not emails:
            logger.warning(f"No emails found for thread_id: {thread_id}")
            return {}
        
        # Extract metadata
        metadata = self.extract_thread_metadata(emails)
        
        # Store thread
        self._store_thread(thread_id, metadata)
        
        logger.info(f"Thread analysis complete: {thread_id}")
        return metadata
    
    def group_emails_by_thread(self) -> Dict[str, List[Email]]:
        """
        Group emails by thread_id.
        
        Returns:
            Dictionary mapping thread_id to list of emails
            Key None for emails without thread_id (standalone emails)
        """
        logger.info("Grouping emails by thread_id")
        
        # Query all emails
        emails = self.db_session.query(Email).all()
        
        # Group by thread_id
        emails_by_thread: Dict[str, List[Email]] = {}
        
        for email in emails:
            thread_id = email.thread_id if email.thread_id else None
            if thread_id not in emails_by_thread:
                emails_by_thread[thread_id] = []
            emails_by_thread[thread_id].append(email)
        
        # Sort emails in each thread by date
        for thread_id in emails_by_thread:
            emails_by_thread[thread_id].sort(key=lambda e: e.date or datetime.min)
        
        logger.info(f"Grouped {len(emails)} emails into {len(emails_by_thread)} threads/groups")
        return emails_by_thread
    
    def extract_thread_metadata(self, emails: List[Email]) -> Dict:
        """
        Extract metadata from a list of emails in a thread.
        
        Args:
            emails: List of Email objects in the thread
            
        Returns:
            Dictionary with thread metadata:
            - participants: List of unique sender/recipient emails
            - date_range: Tuple of (first_date, last_date)
            - message_count: Number of emails in thread
            - subject: Most common subject or first email's subject
            - topics: Extracted topics from subject + first message
            - last_activity: Date of most recent email
        """
        if not emails:
            return {}
        
        # Sort by date
        sorted_emails = sorted(emails, key=lambda e: e.date or datetime.min)
        
        # Extract participants
        participants_set = set()
        for email in emails:
            if email.from_email:
                participants_set.add(email.from_email)
            if email.to_emails:
                for to_email in email.to_emails:
                    if isinstance(to_email, dict):
                        participants_set.add(to_email.get('email', ''))
                    else:
                        participants_set.add(str(to_email))
            if email.cc_emails:
                for cc_email in email.cc_emails:
                    if isinstance(cc_email, dict):
                        participants_set.add(cc_email.get('email', ''))
                    else:
                        participants_set.add(str(cc_email))
        
        participants = [p for p in participants_set if p]
        
        # Date range
        first_date = sorted_emails[0].date
        last_date = sorted_emails[-1].date
        last_activity = last_date
        
        # Message count
        message_count = len(emails)
        
        # Subject - most common or first email's subject
        subjects = [e.subject for e in emails if e.subject]
        if subjects:
            subject_counter = Counter(subjects)
            subject = subject_counter.most_common(1)[0][0]
        else:
            subject = None
        
        # Extract topics from subject + first message body
        topics = self._extract_topics(subject, sorted_emails[0].body_text if sorted_emails else None)
        
        metadata = {
            'participants': participants,
            'date_range': (first_date, last_date),
            'message_count': message_count,
            'subject': subject,
            'topics': topics,
            'last_activity': last_activity
        }
        
        return metadata
    
    def _extract_topics(self, subject: Optional[str], body_text: Optional[str]) -> List[str]:
        """
        Extract key topics from subject and body text.
        
        Simple implementation using keywords - can be enhanced with NLP.
        
        Args:
            subject: Email subject
            body_text: Email body text
            
        Returns:
            List of extracted topics/keywords
        """
        topics = []
        
        # Combine subject and body
        text = ""
        if subject:
            text += subject + " "
        if body_text:
            # Take first 500 chars for topic extraction
            text += body_text[:500]
        
        if not text:
            return topics
        
        # Simple keyword extraction (can be enhanced with NLP)
        keywords = ['assignment', 'deadline', 'meeting', 'project', 'homework',
                   'exam', 'test', 'quiz', 'lecture', 'class', 'office hours',
                   'grade', 'submission', 'due date', 'reminder', 'notification']
        
        text_lower = text.lower()
        for keyword in keywords:
            if keyword in text_lower:
                topics.append(keyword)
        
        # Also extract potential topics from subject (first few words)
        if subject:
            words = subject.split()[:5]  # First 5 words
            topics.extend([w for w in words if len(w) > 3])  # Words longer than 3 chars
        
        # Return unique topics
        return list(set(topics[:10]))  # Limit to 10 topics
    
    def _store_thread(self, thread_id: str, metadata: Dict) -> None:
        """
        Store or update thread record in database.
        
        Args:
            thread_id: Gmail thread ID
            metadata: Thread metadata dictionary
        """
        # Check if thread exists
        thread = self.db_session.query(Thread).filter(
            Thread.gmail_thread_id == thread_id
        ).first()
        
        # Get category from first email (if available)
        first_email = self.db_session.query(Email).filter(
            Email.thread_id == thread_id
        ).order_by(Email.date).first()
        
        category = first_email.category if first_email else None
        
        if thread:
            # Update existing thread
            thread.subject = metadata.get('subject')
            thread.participants = metadata.get('participants', [])
            thread.message_count = metadata.get('message_count', 0)
            thread.last_message_date = metadata.get('last_activity')
            date_range = metadata.get('date_range', (None, None))
            thread.first_date = date_range[0] if date_range else None
            thread.topic = ', '.join(metadata.get('topics', [])[:3]) if metadata.get('topics') else None
            thread.category = category
            thread.updated_at = datetime.now()
        else:
            # Create new thread
            date_range = metadata.get('date_range', (None, None))
            thread = Thread(
                gmail_thread_id=thread_id,
                subject=metadata.get('subject'),
                participants=metadata.get('participants', []),
                message_count=metadata.get('message_count', 0),
                last_message_date=metadata.get('last_activity'),
                first_date=date_range[0] if date_range else None,
                topic=', '.join(metadata.get('topics', [])[:3]) if metadata.get('topics') else None,
                category=category
            )
            self.db_session.add(thread)
        
        try:
            self.db_session.commit()
            logger.debug(f"Thread stored/updated: {thread_id}")
        except Exception as e:
            self.db_session.rollback()
            logger.error(f"Error storing thread {thread_id}: {e}")
            raise
    
    def get_longest_threads(self, limit: int = 10) -> List[Dict]:
        """
        Get threads with most messages.
        
        Args:
            limit: Maximum number of threads to return
            
        Returns:
            List of thread dictionaries sorted by message count
        """
        threads = self.db_session.query(Thread).order_by(
            desc(Thread.message_count)
        ).limit(limit).all()
        
        return [t.to_dict() for t in threads]
    
    def get_most_active_threads(self, limit: int = 10) -> List[Dict]:
        """
        Get threads with most recent activity.
        
        Args:
            limit: Maximum number of threads to return
            
        Returns:
            List of thread dictionaries sorted by last activity
        """
        threads = self.db_session.query(Thread).order_by(
            desc(Thread.last_message_date)
        ).limit(limit).all()
        
        return [t.to_dict() for t in threads]
    
    def get_threads_with_most_participants(self, limit: int = 10) -> List[Dict]:
        """
        Get threads with most participants.
        
        Args:
            limit: Maximum number of threads to return
            
        Returns:
            List of thread dictionaries sorted by participant count
        """
        threads = self.db_session.query(Thread).all()
        
        # Sort by participant count
        threads_with_counts = []
        for thread in threads:
            participant_count = len(thread.participants) if thread.participants else 0
            threads_with_counts.append((participant_count, thread))
        
        threads_with_counts.sort(key=lambda x: x[0], reverse=True)
        
        return [t.to_dict() for _, t in threads_with_counts[:limit]]