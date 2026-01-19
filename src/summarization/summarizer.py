"""
Email Summarization Module for Email Intelligence System.

This module provides functionality to generate concise summaries of emails
using LLM (Ollama) with category-specific prompts for better quality.
"""

import logging
from typing import List, Dict, Optional
from datetime import datetime
from sqlalchemy.orm import Session

from src.models.email_models import Email
from src.llm.ollama_service import OllamaService
from src.summarization.summary_prompts import get_summary_prompt

logger = logging.getLogger(__name__)


class EmailSummarizer:
    """Generate summaries for emails using LLM."""
    
    def __init__(self, ollama_service: OllamaService):
        """
        Initialize EmailSummarizer with Ollama service.
        
        Args:
            ollama_service: OllamaService instance for LLM interactions
        """
        self.ollama_service = ollama_service
        logger.info("EmailSummarizer initialized")
    
    def summarize_email(self, email: Email) -> str:
        """
        Summarize a single email.
        
        Args:
            email: Email object to summarize
            
        Returns:
            Generated summary string (empty if error)
        """
        logger.debug(f"Summarizing email: {email.id} ({email.gmail_id})")
        
        # Prepare email content
        email_content = self._prepare_email_content(email)
        
        if not email_content:
            logger.warning(f"Empty email content for email {email.id}")
            return ""
        
        # Get category-specific prompt
        prompt = get_summary_prompt(
            email_content=email_content,
            subject=email.subject,
            sender=email.from_email,
            date=email.date.isoformat() if email.date else None,
            category=email.category
        )
        
        try:
            # Generate summary using LLM
            summary = self.ollama_service.generate(
                prompt=prompt,
                temperature=0.7,
                max_tokens=500
            )
            
            # Validate and clean summary
            summary = self._validate_summary(summary, email)
            
            logger.debug(f"Summary generated for email {email.id}: {len(summary)} chars")
            return summary
            
        except Exception as e:
            logger.error(f"Error summarizing email {email.id}: {e}")
            return ""
    
    def summarize_batch(
        self,
        emails: List[Email],
        batch_size: int = 50,
        db_session: Optional[Session] = None
    ) -> List[str]:
        """
        Summarize a batch of emails with progress tracking.
        
        Args:
            emails: List of Email objects to summarize
            batch_size: Number of emails to process per batch
            db_session: Optional database session to update summaries
            
        Returns:
            List of summary strings (parallel to emails list)
        """
        logger.info(f"Starting batch summarization: {len(emails)} emails, batch_size={batch_size}")
        
        summaries = []
        processed = 0
        errors = 0
        
        for i in range(0, len(emails), batch_size):
            batch = emails[i:i + batch_size]
            batch_num = (i // batch_size) + 1
            total_batches = (len(emails) + batch_size - 1) // batch_size
            
            logger.info(f"Processing batch {batch_num}/{total_batches} ({len(batch)} emails)")
            
            for email in batch:
                try:
                    # Skip if already has summary
                    if email.summary and len(email.summary.strip()) > 0:
                        logger.debug(f"Skipping email {email.id} - already has summary")
                        summaries.append(email.summary)
                        processed += 1
                        continue
                    
                    # Generate summary
                    summary = self.summarize_email(email)
                    
                    if summary:
                        summaries.append(summary)
                        
                        # Update database if session provided
                        if db_session:
                            email.summary = summary
                            email.updated_at = datetime.now()
                            try:
                                db_session.commit()
                            except Exception as e:
                                logger.error(f"Error updating summary for email {email.id}: {e}")
                                db_session.rollback()
                    else:
                        summaries.append("")
                        errors += 1
                        logger.warning(f"Empty summary generated for email {email.id}")
                    
                    processed += 1
                    
                except Exception as e:
                    logger.error(f"Error processing email {email.id}: {e}")
                    summaries.append("")
                    errors += 1
                    processed += 1
            
            logger.info(f"Batch {batch_num} complete: {processed}/{len(emails)} processed, {errors} errors")
        
        logger.info(f"Batch summarization complete: {processed} emails, {errors} errors")
        return summaries
    
    def summarize_all_emails(self, db_session: Session) -> Dict:
        """
        Summarize all emails in database that don't have summaries.
        
        Args:
            db_session: Database session
            
        Returns:
            Dictionary with summary statistics
        """
        logger.info("Starting summarization of all emails")
        
        # Count already summarized emails BEFORE processing
        already_summarized = db_session.query(Email).filter(
            Email.summary != None,
            Email.summary != ""
        ).count()
        
        # Get all emails without summaries or with empty summaries
        emails = db_session.query(Email).filter(
            (Email.summary == None) | (Email.summary == "")
        ).all()
        
        if not emails:
            logger.info("No emails need summarization")
            return {
                'total_emails': 0,
                'processed': 0,
                'errors': 0,
                'already_summarized': already_summarized
            }
        
        logger.info(f"Found {len(emails)} emails to summarize")
        
        # Process in batches
        summaries = self.summarize_batch(emails, batch_size=50, db_session=db_session)
        
        # Calculate statistics
        successful = len([s for s in summaries if s])
        errors = len([s for s in summaries if not s])
        
        result = {
            'total_emails': len(emails),
            'processed': len(summaries),
            'successful': successful,
            'errors': errors,
            'already_summarized': already_summarized
        }
        
        logger.info(f"Summarization complete: {successful} successful, {errors} errors")
        return result
    
    def _prepare_email_content(self, email: Email) -> str:
        """
        Prepare email content for summarization.
        
        Args:
            email: Email object
            
        Returns:
            Combined subject + body text (truncated to 2000 chars)
        """
        parts = []
        
        if email.subject:
            parts.append(email.subject)
        
        # Prefer body_text over body_html
        body = email.body_text or email.body_html or ""
        
        if body:
            # Remove HTML tags if present
            if email.body_html and not email.body_text:
                # Simple HTML tag removal (basic)
                import re
                body = re.sub(r'<[^>]+>', '', body)
            
            parts.append(body)
        
        content = " ".join(parts)
        
        # Truncate to max 2000 chars for prompt (keep subject, truncate body if needed)
        if len(content) > 2000:
            subject_part = email.subject if email.subject else ""
            if subject_part and len(subject_part) < 2000:
                # Keep subject, truncate body
                max_body_length = 2000 - len(subject_part) - 4  # Reserve space for " ..."
                body_part = content[len(subject_part):].strip()
                if len(body_part) > max_body_length:
                    content = subject_part + " " + body_part[:max_body_length] + "..."
                else:
                    content = content[:1997] + "..."
            else:
                # Subject is long or doesn't exist, just truncate
                content = content[:1997] + "..."
        
        return content.strip()
    
    def _validate_summary(self, summary: str, email: Email) -> str:
        """
        Validate and clean summary.
        
        Args:
            summary: Generated summary string
            email: Email object for context
            
        Returns:
            Validated and cleaned summary
        """
        if not summary:
            return ""
        
        # Strip whitespace
        summary = summary.strip()
        
        # Remove common LLM artifacts
        summary = summary.replace("Summary:", "").strip()
        summary = summary.replace("Email Summary:", "").strip()
        
        # Check if summary is just copy of subject - fix this first
        if email.subject and summary.lower() == email.subject.lower():
            logger.warning(f"Summary is duplicate of subject for email {email.id}")
            # Try to generate a better summary by adding context
            if email.body_text:
                summary = f"{summary}. {email.body_text[:100]}..."
        
        # Minimum length check (after duplicate fix)
        if len(summary) < 20:
            logger.warning(f"Summary too short for email {email.id}: {len(summary)} chars")
            return ""
        
        # Maximum length check (500 chars)
        if len(summary) > 500:
            summary = summary[:497] + "..."
            logger.debug(f"Summary truncated for email {email.id}")
        
        return summary
    
    def re_summarize_email(self, email: Email, force: bool = False) -> str:
        """
        Re-summarize an email (useful for improving quality).
        
        Args:
            email: Email object to re-summarize
            force: If True, re-summarize even if summary exists
            
        Returns:
            New summary string
        """
        if email.summary and not force:
            logger.debug(f"Email {email.id} already has summary, use force=True to re-summarize")
            return email.summary
        
        return self.summarize_email(email)