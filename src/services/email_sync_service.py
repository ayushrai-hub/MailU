"""
Email Sync Service
Synchronizes emails from Gmail API to local database with batch processing
"""

import logging
import time
from datetime import datetime
from typing import List, Optional, Dict, Tuple
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from src.services.gmail_service import GmailService
from src.models.email_models import Email, Attachment, Thread
from src.db.database import get_engine, get_session_local

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmailSyncService:
    """Service for syncing emails from Gmail to database with batch processing"""
    
    def __init__(
        self, 
        gmail_service: Optional[GmailService] = None,
        database_url: str = "sqlite:///./mailu.db",
        token_path: str = "token.json"
    ):
        """
        Initialize email sync service
        
        Args:
            gmail_service: GmailService instance (created if not provided)
            database_url: Database connection URL
            token_path: Path to OAuth token file (used if gmail_service not provided)
        """
        self.gmail_service = gmail_service or GmailService(token_path=token_path)
        self.engine = get_engine(database_url)
        self.SessionLocal = get_session_local(self.engine)
        self.database_url = database_url
    
    def _email_exists(self, session: Session, gmail_id: str) -> bool:
        """Check if email already exists in database"""
        return session.query(Email).filter_by(gmail_id=gmail_id).first() is not None
    
    def _create_gmail_link(self, gmail_id: str) -> str:
        """Generate Gmail link for email"""
        return f"https://mail.google.com/mail/u/0/#inbox/{gmail_id}"
    
    def _parse_date(self, date_str: Optional[str]) -> Optional[datetime]:
        """Parse date string to datetime object"""
        # Input validation
        if not date_str:
            return None
        
        if not isinstance(date_str, str):
            logger.warning(f"Invalid date_str type in _parse_date(): expected str, got {type(date_str)}")
            return None
        
        try:
            from email.utils import parsedate_to_datetime
            return parsedate_to_datetime(date_str)
        except (ValueError, TypeError, AttributeError) as e:
            logger.debug(f"Failed to parse date string '{date_str}': {e}")
            return None
    
    def store_email(self, session: Session, email_data: Dict) -> Optional[Email]:
        """
        Store a single email in the database with input validation
        
        Args:
            session: Database session
            email_data: Parsed email data from EmailParser (must contain 'gmail_id')
            
        Returns:
            Email object or None if error
        """
        # Input validation
        if not email_data:
            logger.error("Cannot store email: email_data is None or empty")
            return None
        if not isinstance(email_data, dict):
            logger.error(f"Cannot store email: email_data must be a dict, got {type(email_data)}")
            return None
        
        gmail_id = email_data.get('gmail_id')
        if not gmail_id:
            logger.error("Cannot store email: missing required field 'gmail_id'")
            return None
        if not isinstance(gmail_id, str):
            logger.error(f"Cannot store email: gmail_id must be a string, got {type(gmail_id)}")
            return None
        
        # Check for duplicates
        if self._email_exists(session, gmail_id):
            logger.debug(f"Email {gmail_id} already exists, skipping")
            return None
        
        try:
            # Parse date
            date_parsed = self._parse_date(email_data.get('date'))
            
            # Extract read/starred status from labels
            labels = email_data.get('labels', [])
            is_read = 'UNREAD' not in labels
            is_starred = 'STARRED' in labels
            
            # Parse to_emails - handle both list and string formats
            to_emails = email_data.get('to_emails', [])
            if isinstance(to_emails, str):
                # If it's a string, convert to list
                to_emails = [to_emails] if to_emails else []
            elif not isinstance(to_emails, list):
                to_emails = []
            
            # Create email record
            email = Email(
                gmail_id=gmail_id,
                thread_id=email_data.get('thread_id', ''),
                subject=email_data.get('subject', '(no subject)'),
                from_name=email_data.get('from_name', ''),
                from_email=email_data.get('from_email', ''),
                to_emails=to_emails,
                cc_emails=email_data.get('cc_emails', []),
                bcc_emails=email_data.get('bcc_emails', []),
                body_text=email_data.get('body_text', ''),
                body_html=email_data.get('body_html', ''),
                date=date_parsed,
                labels=labels,
                has_attachments=len(email_data.get('attachments', [])) > 0,
                read=is_read,
                starred=is_starred,
                gmail_link=self._create_gmail_link(gmail_id)
            )
            
            session.add(email)
            session.flush()  # Get the email ID
            
            return email
            
        except IntegrityError as e:
            logger.warning(
                f"Integrity error storing email {gmail_id} in store_email(): {e}",
                exc_info=True,
                extra={"function": "store_email", "gmail_id": gmail_id, "error_type": "IntegrityError"}
            )
            session.rollback()
            return None
        except Exception as e:
            logger.error(
                f"Error storing email {gmail_id} in store_email(): {e}",
                exc_info=True,
                extra={"function": "store_email", "gmail_id": gmail_id}
            )
            session.rollback()
            return None
    
    def store_attachments(self, session: Session, email_obj: Email, attachments: List[Dict]) -> None:
        """
        Store attachments for an email.
        
        Args:
            session: Database session
            email_obj: Email object
            attachments: List of attachment dictionaries
        """
        for att_data in attachments:
            try:
                attachment = Attachment(
                    email_id=email_obj.id,
                    filename=att_data.get('filename', ''),
                    size=att_data.get('size', 0),
                    mime_type=att_data.get('mime_type', ''),
                    gmail_attachment_id=att_data.get('gmail_attachment_id', ''),
                    content_id=att_data.get('content_id')  # For inline images
                )
                session.add(attachment)
            except Exception as e:
                filename = att_data.get('filename', 'unknown')
                logger.warning(
                    f"Error storing attachment {filename} in store_attachments() for email_id={email_obj.id}: {e}",
                    exc_info=True,
                    extra={"function": "store_attachments", "email_id": email_obj.id, "filename": filename}
                )
                # Continue with other attachments
    
    def update_thread(self, session: Session, email_data: Dict) -> Optional[Thread]:
        """
        Update or create thread for an email.
        
        Args:
            session: Database session
            email_data: Parsed email data
            
        Returns:
            Thread object or None if error
        """
        thread_id = email_data.get('thread_id')
        if not thread_id:
            return None
        
        try:
            # Check if thread exists
            thread = session.query(Thread).filter_by(gmail_thread_id=thread_id).first()
            
            # Extract participants from email
            participants = set()
            if email_data.get('from_email'):
                participants.add(email_data.get('from_email'))
            if email_data.get('to_emails'):
                if isinstance(email_data.get('to_emails'), list):
                    for item in email_data.get('to_emails'):
                        if isinstance(item, dict) and 'email' in item:
                            participants.add(item['email'])
                        elif isinstance(item, str):
                            participants.add(item)
                elif isinstance(email_data.get('to_emails'), str):
                    participants.add(email_data.get('to_emails'))
            
            date_parsed = self._parse_date(email_data.get('date'))
            
            if thread:
                # Update existing thread
                thread.message_count = (thread.message_count or 0) + 1
                if date_parsed:
                    # Handle timezone-aware vs naive datetime comparison
                    from datetime import timezone
                    # Normalize to naive datetime for comparison
                    date_naive = date_parsed.replace(tzinfo=None) if date_parsed.tzinfo else date_parsed
                    last_date_naive = thread.last_message_date.replace(tzinfo=None) if thread.last_message_date and thread.last_message_date.tzinfo else thread.last_message_date
                    first_date_naive = thread.first_date.replace(tzinfo=None) if thread.first_date and thread.first_date.tzinfo else thread.first_date
                    
                    if not thread.last_message_date or date_naive > last_date_naive:
                        thread.last_message_date = date_parsed
                    if not thread.first_date or date_naive < first_date_naive:
                        thread.first_date = date_parsed
                thread.subject = thread.subject or email_data.get('subject')
                # Update participants
                existing_participants = set(thread.participants or [])
                existing_participants.update(participants)
                thread.participants = list(existing_participants)
            else:
                # Create new thread
                thread = Thread(
                    gmail_thread_id=thread_id,
                    subject=email_data.get('subject', ''),
                    participants=list(participants),
                    message_count=1,
                    last_message_date=date_parsed,
                    first_date=date_parsed
                )
                session.add(thread)
            
            return thread
            
        except Exception as e:
            logger.warning(
                f"Error updating thread {thread_id} in update_thread(): {e}",
                exc_info=True,
                extra={"function": "update_thread", "thread_id": thread_id}
            )
            return None
    
    def process_batch(
        self, 
        session: Session, 
        message_ids: List[str],
        skip_existing: bool = True
    ) -> Tuple[int, int, int]:
        """
        Process a batch of message IDs.
        
        Args:
            session: Database session
            message_ids: List of Gmail message IDs
            skip_existing: Skip emails that already exist
            
        Returns:
            Tuple of (success_count, skipped_count, failure_count)
        """
        success_count = 0
        skipped_count = 0
        failure_count = 0
        
        for message_id in message_ids:
            try:
                # Check if exists (if skip_existing is True)
                if skip_existing and self._email_exists(session, message_id):
                    skipped_count += 1
                    continue
                
                # Fetch and parse email
                email_data = self.gmail_service.get_parsed_email(message_id)
                if not email_data:
                    failure_count += 1
                    logger.warning(f"Failed to parse email {message_id}")
                    continue
                
                # Store email
                email = self.store_email(session, email_data)
                if not email:
                    failure_count += 1
                    continue
                
                # Store attachments
                attachments = email_data.get('attachments', [])
                if attachments:
                    self.store_attachments(session, email, attachments)
                
                # Update thread
                self.update_thread(session, email_data)
                
                success_count += 1
                
            except Exception as e:
                failure_count += 1
                logger.error(
                    f"Error processing email {message_id} in process_batch(): {e}",
                    exc_info=True,
                    extra={"function": "process_batch", "message_id": message_id, "skip_existing": skip_existing}
                )
                # Continue processing other emails
                continue
        
        return success_count, skipped_count, failure_count
    
    def sync_emails(
        self,
        batch_size: int = 100,
        max_emails: Optional[int] = None,
        query: Optional[str] = None,
        skip_existing: bool = True
    ) -> Dict:
        """
        Sync emails from Gmail to database with batch processing.
        
        Args:
            batch_size: Number of emails to process per batch (default: 100)
            max_emails: Maximum number of emails to sync (None = all)
            query: Gmail search query (e.g., "from:example@gmail.com")
            skip_existing: Skip emails that already exist in database
            
        Returns:
            Dict with sync statistics:
            - total_fetched: Total message IDs fetched
            - stored: Successfully stored emails
            - skipped: Skipped emails (duplicates)
            - errors: Failed emails
            - success_rate: Success rate percentage
        """
        start_time = time.time()
        logger.info(f"Starting email sync (max={max_emails}, batch_size={batch_size})")
        
        # Fetch all message IDs first
        logger.info("Fetching message IDs from Gmail...")
        message_ids = self.gmail_service.fetch_all_message_ids(
            max_emails=max_emails,
            batch_size=500,  # Use max for ID fetching
            query=query
        )
        
        total_count = len(message_ids)
        logger.info(f"Found {total_count} emails. Processing in batches of {batch_size}...")
        
        # Initialize stats
        stats = {
            'total_fetched': total_count,
            'stored': 0,
            'skipped': 0,
            'errors': 0
        }
        
        session = self.SessionLocal()
        try:
            # Process in batches
            for i in range(0, total_count, batch_size):
                batch = message_ids[i:i + batch_size]
                batch_num = (i // batch_size) + 1
                total_batches = (total_count + batch_size - 1) // batch_size
                
                logger.info(f"Processing batch {batch_num}/{total_batches} ({len(batch)} emails)...")
                
                # Process batch
                success, skipped, failure = self.process_batch(session, batch, skip_existing=skip_existing)
                
                # Commit batch
                try:
                    session.commit()
                    stats['stored'] += success
                    stats['skipped'] += skipped
                    stats['errors'] += failure
                except Exception as e:
                    logger.error(
                        f"Error committing batch {batch_num}/{total_batches} in sync_emails(): {e}",
                        exc_info=True,
                        extra={
                            "function": "sync_emails",
                            "batch_num": batch_num,
                            "total_batches": total_batches,
                            "batch_size": len(batch)
                        }
                    )
                    session.rollback()
                    stats['errors'] += len(batch)
                
                # Progress update
                processed = i + len(batch)
                elapsed = time.time() - start_time
                rate = processed / elapsed if elapsed > 0 else 0
                remaining = (total_count - processed) / rate if rate > 0 else 0
                
                logger.info(
                    f"Progress: {processed}/{total_count} ({100 * processed / total_count:.1f}%) | "
                    f"Stored: {stats['stored']}, Skipped: {stats['skipped']}, Errors: {stats['errors']} | "
                    f"Rate: {rate:.1f} emails/sec | ETA: {remaining:.0f}s"
                )
                
        except KeyboardInterrupt:
            logger.warning("Sync interrupted by user")
            session.rollback()
        except Exception as e:
            logger.error(
                f"Error during sync in sync_emails() with batch_size={batch_size}, max_emails={max_emails}, query={query}: {e}",
                exc_info=True,
                extra={
                    "function": "sync_emails",
                    "batch_size": batch_size,
                    "max_emails": max_emails,
                    "query": query
                }
            )
            session.rollback()
            raise
        finally:
            session.close()
        
        # Calculate final stats
        elapsed = time.time() - start_time
        stats['success_rate'] = (stats['stored'] / total_count * 100) if total_count > 0 else 0
        stats['elapsed_time'] = elapsed
        stats['rate'] = total_count / elapsed if elapsed > 0 else 0
        
        logger.info(
            f"Sync complete: {stats['stored']}/{stats['total_fetched']} stored "
            f"({stats['success_rate']:.1f}% success rate) in {elapsed:.1f}s"
        )
        
        return stats
    
    def get_sync_stats(self) -> Dict:
        """Get current database statistics"""
        session = self.SessionLocal()
        try:
            total_emails = session.query(Email).count()
            total_attachments = session.query(Attachment).count()
            emails_with_attachments = session.query(Email).filter(Email.has_attachments == True).count()
            
            return {
                'total_emails': total_emails,
                'total_attachments': total_attachments,
                'emails_with_attachments': emails_with_attachments
            }
        finally:
            session.close()
