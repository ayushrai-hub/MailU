"""
Classification Service

Service for classifying emails in the database using the hybrid classifier.
"""

import logging
from typing import Dict, List, Optional, Tuple
from sqlalchemy.orm import Session
from tqdm import tqdm

from src.classification.hybrid_classifier import HybridClassifier
from src.models.email_models import Email
from src.db.database import get_engine, get_session_local

logger = logging.getLogger(__name__)


class ClassificationService:
    """
    Service for classifying emails in the database.
    
    Processes emails in batches and updates their category and confidence scores.
    """
    
    def __init__(
        self,
        classifier: Optional[HybridClassifier] = None,
        database_url: str = "sqlite:///./mailu.db"
    ):
        """
        Initialize classification service.
        
        Args:
            classifier: HybridClassifier instance (created if not provided)
            database_url: Database connection URL
        """
        self.classifier = classifier or HybridClassifier()
        self.engine = get_engine(database_url)
        self.SessionLocal = get_session_local(self.engine)
        self.database_url = database_url
    
    def _email_to_dict(self, email: Email) -> Dict:
        """
        Convert Email model to dictionary for classification.
        
        Args:
            email: Email model instance
            
        Returns:
            Dictionary with email data
        """
        return {
            "subject": email.subject or "",
            "body_text": email.body_text or "",
            "from_email": email.from_email or "",
            "gmail_id": email.gmail_id
        }
    
    def classify_email(self, email: Email, session: Optional[Session] = None) -> Tuple[str, float]:
        """
        Classify a single email and update database.
        
        Args:
            email: Email model instance
            session: Database session (creates new if not provided)
            
        Returns:
            Tuple of (category, confidence_score)
        """
        should_close = False
        if session is None:
            session = self.SessionLocal()
            should_close = True
        
        try:
            # Convert to dict
            email_dict = self._email_to_dict(email)
            
            # Classify
            category, confidence = self.classifier.classify(email_dict)
            
            # Update email
            email.category = category
            email.category_confidence = int(confidence * 100)  # Store as 0-100
            
            # Commit if using our own session
            if should_close:
                session.commit()
            
            return (category, confidence)
        
        except Exception as e:
            logger.error(f"Error classifying email {email.gmail_id}: {e}")
            if should_close:
                session.rollback()
            return ("general", 0.3)
        
        finally:
            if should_close:
                session.close()
    
    def classify_all_emails(
        self,
        batch_size: int = 100,
        skip_classified: bool = False,
        show_progress: bool = True
    ) -> Dict:
        """
        Classify all emails in the database.
        
        Args:
            batch_size: Number of emails to process in each batch
            skip_classified: If True, skip emails that already have a category
            show_progress: If True, show progress bar
            
        Returns:
            Dictionary with statistics:
                - total: Total emails processed
                - classified: Number successfully classified
                - failed: Number that failed
                - categories: Dict of category counts
        """
        session = self.SessionLocal()
        
        try:
            # Query emails
            query = session.query(Email)
            
            if skip_classified:
                # Only classify emails without category
                query = query.filter(Email.category.is_(None))
            
            total_emails = query.count()
            
            if total_emails == 0:
                logger.info("No emails to classify")
                return {
                    "total": 0,
                    "classified": 0,
                    "failed": 0,
                    "categories": {}
                }
            
            logger.info(f"Classifying {total_emails} emails (batch size: {batch_size})")
            
            # Statistics
            classified_count = 0
            failed_count = 0
            category_counts = {}
            
            # Process in batches
            iterator = query.all()
            if show_progress:
                iterator = tqdm(iterator, desc="Classifying emails", total=total_emails)
            
            for email in iterator:
                try:
                    category, confidence = self.classify_email(email, session)
                    
                    if category:
                        classified_count += 1
                        category_counts[category] = category_counts.get(category, 0) + 1
                    else:
                        failed_count += 1
                
                except Exception as e:
                    logger.warning(f"Failed to classify email {email.gmail_id}: {e}")
                    failed_count += 1
                    continue
            
            # Commit all changes
            session.commit()
            
            # Log statistics
            logger.info(f"Classification complete:")
            logger.info(f"  Total: {total_emails}")
            logger.info(f"  Classified: {classified_count}")
            logger.info(f"  Failed: {failed_count}")
            logger.info(f"  Categories: {category_counts}")
            
            return {
                "total": total_emails,
                "classified": classified_count,
                "failed": failed_count,
                "categories": category_counts
            }
        
        except Exception as e:
            logger.error(f"Error in classify_all_emails: {e}")
            session.rollback()
            raise
        
        finally:
            session.close()
    
    def classify_batch(
        self,
        email_ids: Optional[List[int]] = None,
        limit: Optional[int] = None
    ) -> Dict:
        """
        Classify a specific batch of emails.
        
        Args:
            email_ids: List of email IDs to classify (if None, classifies all)
            limit: Maximum number of emails to classify
            
        Returns:
            Dictionary with statistics
        """
        session = self.SessionLocal()
        
        try:
            query = session.query(Email)
            
            if email_ids:
                query = query.filter(Email.id.in_(email_ids))
            
            if limit:
                query = query.limit(limit)
            
            emails = query.all()
            
            if not emails:
                logger.info("No emails found to classify")
                return {
                    "total": 0,
                    "classified": 0,
                    "failed": 0,
                    "categories": {}
                }
            
            logger.info(f"Classifying {len(emails)} emails")
            
            classified_count = 0
            failed_count = 0
            category_counts = {}
            
            for email in tqdm(emails, desc="Classifying batch"):
                try:
                    category, confidence = self.classify_email(email, session)
                    
                    if category:
                        classified_count += 1
                        category_counts[category] = category_counts.get(category, 0) + 1
                    else:
                        failed_count += 1
                
                except Exception as e:
                    logger.warning(f"Failed to classify email {email.gmail_id}: {e}")
                    failed_count += 1
                    continue
            
            session.commit()
            
            return {
                "total": len(emails),
                "classified": classified_count,
                "failed": failed_count,
                "categories": category_counts
            }
        
        except Exception as e:
            logger.error(f"Error in classify_batch: {e}")
            session.rollback()
            raise
        
        finally:
            session.close()
