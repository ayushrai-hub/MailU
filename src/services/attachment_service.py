"""
Attachment handling service for emails.

This module provides:
- Download attachments from Gmail API
- Store attachments locally
- Attachment viewer and preview
- Search emails by attachment criteria
"""

import os
import base64
import logging
from typing import List, Dict, Optional, Any, Tuple
from pathlib import Path
from datetime import datetime

from sqlalchemy import func, or_, and_
from sqlalchemy.orm import Session

from src.models.email_models import Email, Attachment
from src.services.gmail_service import GmailService

logger = logging.getLogger(__name__)


class AttachmentError(Exception):
    """Custom exception for attachment-related errors."""
    pass


class AttachmentService:
    """
    Service for handling email attachments.
    
    Provides download, storage, viewing, and search capabilities.
    """
    
    # Supported image MIME types for preview
    IMAGE_MIME_TYPES = [
        'image/jpeg', 'image/jpg', 'image/png', 'image/gif',
        'image/bmp', 'image/webp', 'image/svg+xml'
    ]
    
    # Supported document MIME types
    DOCUMENT_MIME_TYPES = [
        'application/pdf', 'text/plain', 'text/csv',
        'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'application/vnd.ms-excel', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    ]
    
    def __init__(
        self,
        db_session: Session,
        gmail_service: Optional[GmailService] = None,
        storage_base_path: str = "./attachments"
    ):
        """
        Initialize AttachmentService.
        
        Args:
            db_session: SQLAlchemy database session
            gmail_service: Optional GmailService instance for downloading
            storage_base_path: Base path for storing attachments (default: ./attachments)
        """
        if not db_session:
            raise ValueError("db_session cannot be None")
        self.db_session = db_session
        self.gmail_service = gmail_service
        self.storage_base_path = Path(storage_base_path)
        
        # Create storage directory if it doesn't exist
        self.storage_base_path.mkdir(parents=True, exist_ok=True)
        
        logger.debug(f"AttachmentService initialized with storage path: {self.storage_base_path}")
    
    def download_attachment(
        self,
        message_id: str,
        attachment_id: str,
        filename: Optional[str] = None
    ) -> Tuple[bytes, str]:
        """
        Download attachment from Gmail API.
        
        Args:
            message_id: Gmail message ID
            attachment_id: Gmail attachment ID
            filename: Optional filename for the attachment
            
        Returns:
            Tuple of (attachment_data: bytes, filename: str)
            
        Raises:
            AttachmentError: If download fails or GmailService is not available
        """
        if not message_id:
            raise AttachmentError("Message ID cannot be empty")
        
        if not attachment_id:
            raise AttachmentError("Attachment ID cannot be empty")
        
        if not self.gmail_service:
            raise AttachmentError("GmailService is not available")
        
        try:
            # Download attachment using Gmail API
            attachment = self.gmail_service.service.users().messages().attachments().get(
                userId='me',
                messageId=message_id,
                id=attachment_id
            ).execute()
            
            # Decode base64 data
            attachment_data = base64.urlsafe_b64decode(attachment['data'])
            
            # Get filename from response or use provided/default
            if not filename:
                filename = attachment.get('filename', f'attachment_{attachment_id}')
            
            logger.debug(f"Downloaded attachment {attachment_id} from message {message_id}")
            return attachment_data, filename
            
        except Exception as e:
            logger.error(f"Error downloading attachment {attachment_id}: {e}")
            raise AttachmentError(f"Failed to download attachment: {e}")
    
    def store_attachment(
        self,
        email: Email,
        attachment_data: bytes,
        filename: str,
        mime_type: str,
        gmail_attachment_id: str,
        storage_path: Optional[str] = None
    ) -> Attachment:
        """
        Store attachment locally and create database record.
        
        Args:
            email: Email object this attachment belongs to
            attachment_data: Attachment file data (bytes)
            filename: Attachment filename
            mime_type: MIME type of the attachment
            gmail_attachment_id: Gmail attachment ID
            storage_path: Optional custom storage path (auto-generated if None)
            
        Returns:
            Attachment database object
            
        Raises:
            AttachmentError: If storage fails
        """
        if not email:
            raise AttachmentError("Email cannot be None")
        
        if not attachment_data:
            raise AttachmentError("Attachment data cannot be empty")
        
        if not filename:
            raise AttachmentError("Filename cannot be empty")
        
        try:
            # Generate storage path if not provided
            if not storage_path:
                # Organize by email date: attachments/YYYY/MM/email_id/filename
                email_date = email.date if email.date else datetime.now()
                date_path = email_date.strftime('%Y/%m')
                storage_path = self.storage_base_path / date_path / str(email.id) / filename
            else:
                storage_path = Path(storage_path)
            
            # Create directory structure
            storage_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write file
            with open(storage_path, 'wb') as f:
                f.write(attachment_data)
            
            # Create or update database record
            existing = self.db_session.query(Attachment).filter(
                Attachment.email_id == email.id,
                Attachment.gmail_attachment_id == gmail_attachment_id
            ).first()
            
            if existing:
                # Update existing attachment
                existing.filename = filename
                existing.size = len(attachment_data)
                existing.mime_type = mime_type
                existing.storage_path = str(storage_path)
                attachment = existing
            else:
                # Create new attachment record
                attachment = Attachment(
                    email_id=email.id,
                    filename=filename,
                    size=len(attachment_data),
                    mime_type=mime_type,
                    gmail_attachment_id=gmail_attachment_id,
                    storage_path=str(storage_path)
                )
                self.db_session.add(attachment)
            
            self.db_session.commit()
            
            logger.debug(f"Stored attachment {filename} for email {email.id}")
            return attachment
            
        except Exception as e:
            self.db_session.rollback()
            logger.error(f"Error storing attachment: {e}")
            raise AttachmentError(f"Failed to store attachment: {e}")
    
    def download_and_store_attachment(
        self,
        email: Email,
        gmail_message_id: str,
        gmail_attachment_id: str,
        filename: Optional[str] = None,
        mime_type: Optional[str] = None
    ) -> Attachment:
        """
        Download attachment from Gmail and store it locally.
        
        This is a convenience method that combines download and store.
        
        Args:
            email: Email object this attachment belongs to
            gmail_message_id: Gmail message ID
            gmail_attachment_id: Gmail attachment ID
            filename: Optional filename (will be fetched from Gmail if not provided)
            mime_type: Optional MIME type (will be fetched from database if available)
            
        Returns:
            Attachment database object
            
        Raises:
            AttachmentError: If download or storage fails
        """
        # Check if attachment already exists in database
        existing = self.db_session.query(Attachment).filter(
            Attachment.email_id == email.id,
            Attachment.gmail_attachment_id == gmail_attachment_id
        ).first()
        
        if existing and existing.storage_path and os.path.exists(existing.storage_path):
            logger.debug(f"Attachment already stored: {existing.filename}")
            return existing
        
        # Get filename and MIME type from existing record if available
        if existing:
            if not filename:
                filename = existing.filename
            if not mime_type:
                mime_type = existing.mime_type
        
        # Download attachment
        attachment_data, downloaded_filename = self.download_attachment(
            message_id=gmail_message_id,
            attachment_id=gmail_attachment_id,
            filename=filename
        )
        
        # Use downloaded filename if filename wasn't provided
        if not filename:
            filename = downloaded_filename
        
        # Use default MIME type if not provided
        if not mime_type:
            mime_type = self._guess_mime_type(filename)
        
        # Store attachment
        return self.store_attachment(
            email=email,
            attachment_data=attachment_data,
            filename=filename,
            mime_type=mime_type,
            gmail_attachment_id=gmail_attachment_id
        )
    
    def get_attachment(self, attachment_id: int) -> Optional[Attachment]:
        """
        Get attachment by ID.
        
        Args:
            attachment_id: Attachment database ID
            
        Returns:
            Attachment object or None if not found
        """
        try:
            return self.db_session.query(Attachment).filter(
                Attachment.id == attachment_id
            ).first()
        except Exception as e:
            logger.error(f"Error getting attachment {attachment_id}: {e}")
            return None
    
    def get_email_attachments(self, email: Email) -> List[Attachment]:
        """
        Get all attachments for an email.
        
        Args:
            email: Email object
            
        Returns:
            List of Attachment objects
        """
        try:
            return self.db_session.query(Attachment).filter(
                Attachment.email_id == email.id
            ).order_by(Attachment.filename).all()
        except Exception as e:
            logger.error(f"Error getting attachments for email {email.id}: {e}")
            return []
    
    def read_attachment_file(self, attachment: Attachment) -> Optional[bytes]:
        """
        Read attachment file from storage.
        
        Args:
            attachment: Attachment object
            
        Returns:
            File data as bytes, or None if file doesn't exist or read fails
        """
        if not attachment or not attachment.storage_path:
            return None
        
        try:
            storage_path = Path(attachment.storage_path)
            if not storage_path.exists():
                logger.warning(f"Attachment file not found: {storage_path}")
                return None
            
            with open(storage_path, 'rb') as f:
                return f.read()
                
        except Exception as e:
            logger.error(f"Error reading attachment file: {e}")
            return None
    
    def search_emails_by_attachment(
        self,
        filename: Optional[str] = None,
        mime_type: Optional[str] = None,
        min_size: Optional[int] = None,
        max_size: Optional[int] = None
    ) -> List[Email]:
        """
        Search emails by attachment criteria.
        
        Args:
            filename: Filename pattern to search for (partial match)
            mime_type: MIME type to filter by (exact match)
            min_size: Minimum attachment size in bytes
            max_size: Maximum attachment size in bytes
            
        Returns:
            List of Email objects that match the criteria
        """
        try:
            query = self.db_session.query(Email).join(Attachment)
            
            # Build filters
            conditions = []
            
            if filename:
                conditions.append(Attachment.filename.ilike(f'%{filename}%'))
            
            if mime_type:
                conditions.append(Attachment.mime_type == mime_type)
            
            if min_size is not None:
                conditions.append(Attachment.size >= min_size)
            
            if max_size is not None:
                conditions.append(Attachment.size <= max_size)
            
            if conditions:
                query = query.filter(and_(*conditions))
            
            # Get distinct emails
            emails = query.distinct().order_by(Email.date.desc()).all()
            
            logger.debug(f"Found {len(emails)} emails matching attachment criteria")
            return emails
            
        except Exception as e:
            logger.error(f"Error searching emails by attachment: {e}")
            return []
    
    def get_attachment_count_by_type(self) -> Dict[str, int]:
        """
        Get count of attachments grouped by MIME type.
        
        Returns:
            Dictionary mapping MIME type to count
        """
        try:
            results = self.db_session.query(
                Attachment.mime_type,
                func.count(Attachment.id).label('count')
            ).group_by(Attachment.mime_type).all()
            
            return {mime_type: count for mime_type, count in results if mime_type}
            
        except Exception as e:
            logger.error(f"Error getting attachment count by type: {e}")
            return {}
    
    def can_preview(self, attachment: Attachment) -> bool:
        """
        Check if attachment can be previewed in browser.
        
        Args:
            attachment: Attachment object
            
        Returns:
            True if attachment can be previewed
        """
        if not attachment or not attachment.mime_type:
            return False
        
        mime_type = attachment.mime_type.lower()
        return mime_type in self.IMAGE_MIME_TYPES or mime_type in self.DOCUMENT_MIME_TYPES
    
    def is_image(self, attachment: Attachment) -> bool:
        """
        Check if attachment is an image.
        
        Args:
            attachment: Attachment object
            
        Returns:
            True if attachment is an image
        """
        if not attachment or not attachment.mime_type:
            return False
        
        return attachment.mime_type.lower() in self.IMAGE_MIME_TYPES
    
    def is_pdf(self, attachment: Attachment) -> bool:
        """
        Check if attachment is a PDF.
        
        Args:
            attachment: Attachment object
            
        Returns:
            True if attachment is a PDF
        """
        if not attachment or not attachment.mime_type:
            return False
        
        return attachment.mime_type.lower() == 'application/pdf'
    
    def delete_attachment(self, attachment_id: int, delete_file: bool = True) -> bool:
        """
        Delete attachment from database and optionally from storage.
        
        Args:
            attachment_id: Attachment database ID
            delete_file: Whether to delete the file from storage (default: True)
            
        Returns:
            True if deleted, False if not found
            
        Raises:
            AttachmentError: If deletion fails
        """
        try:
            attachment = self.get_attachment(attachment_id)
            
            if not attachment:
                return False
            
            # Delete file if requested and exists
            if delete_file and attachment.storage_path:
                try:
                    storage_path = Path(attachment.storage_path)
                    if storage_path.exists():
                        storage_path.unlink()
                        logger.debug(f"Deleted attachment file: {storage_path}")
                except Exception as e:
                    logger.warning(f"Failed to delete attachment file: {e}")
            
            # Delete database record
            self.db_session.delete(attachment)
            self.db_session.commit()
            
            logger.debug(f"Deleted attachment {attachment_id}")
            return True
            
        except Exception as e:
            self.db_session.rollback()
            logger.error(f"Error deleting attachment: {e}")
            raise AttachmentError(f"Failed to delete attachment: {e}")
    
    def _guess_mime_type(self, filename: str) -> str:
        """
        Guess MIME type from filename extension.
        
        Args:
            filename: Filename
            
        Returns:
            MIME type string
        """
        extension = Path(filename).suffix.lower()
        
        mime_types = {
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.gif': 'image/gif',
            '.pdf': 'application/pdf',
            '.txt': 'text/plain',
            '.csv': 'text/csv',
            '.doc': 'application/msword',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            '.xls': 'application/vnd.ms-excel',
            '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        }
        
        return mime_types.get(extension, 'application/octet-stream')
    
    def __repr__(self):
        return f"<AttachmentService(storage_path={self.storage_base_path}, gmail_service={self.gmail_service is not None})>"
