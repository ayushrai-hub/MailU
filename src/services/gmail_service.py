"""
Gmail Service Module
Handles Gmail API interactions for fetching emails
"""

import time
import random
import logging
from typing import List, Dict, Optional, Tuple
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from src.parsers.email_parser import EmailParser

# Setup logging
logger = logging.getLogger(__name__)


class GmailService:
    """Service class for Gmail API operations"""
    
    SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
    
    def __init__(self, token_path: str = "token.json"):
        """
        Initialize Gmail service
        
        Args:
            token_path: Path to OAuth token JSON file
        """
        self.token_path = token_path
        self.service = self._get_service()
        self.parser = EmailParser()
        self.rate_limit_delay = 0.1  # 100ms between requests
    
    def _get_service(self):
        """Get authenticated Gmail API service"""
        try:
            logger.debug(f"Building Gmail service from token: {self.token_path}")
            creds = Credentials.from_authorized_user_file(
                self.token_path,
                self.SCOPES
            )
            service = build("gmail", "v1", credentials=creds)
            logger.info("Gmail service initialized successfully")
            return service
        except Exception as e:
            logger.error(
                f"Error building Gmail service in _get_service() from token_path={self.token_path}: {e}",
                exc_info=True,
                extra={"function": "_get_service", "token_path": self.token_path}
            )
            raise
    
    def _api_call_with_retry(self, api_func, max_retries: int = 3, initial_delay: float = 1.0):
        """
        Execute API call with exponential backoff retry logic
        
        Args:
            api_func: Function that makes the API call
            max_retries: Maximum number of retry attempts (default: 3)
            initial_delay: Initial delay in seconds (default: 1.0)
            
        Returns:
            API response
            
        Raises:
            HttpError: If all retries fail
        """
        for attempt in range(max_retries):
            try:
                return api_func()
            except HttpError as error:
                status_code = error.resp.status if hasattr(error, 'resp') else None
                
                # Check if it's a retryable error
                if status_code in [429, 500, 503] and attempt < max_retries - 1:
                    # Exponential backoff with jitter to prevent thundering herd
                    base_delay = initial_delay * (2 ** attempt)
                    # Add jitter: random value between 0 and 25% of base delay
                    jitter = random.uniform(0, base_delay * 0.25)
                    delay = min(base_delay + jitter, 10.0)  # Cap at 10 seconds
                    logger.warning(
                        f"API call failed (attempt {attempt + 1}/{max_retries}): "
                        f"Status {status_code}. Retrying in {delay:.2f}s..."
                    )
                    time.sleep(delay)
                    continue
                else:
                    status_code = error.resp.status if hasattr(error, 'resp') else None
                    logger.error(
                        f"API call failed after {attempt + 1} attempts in _api_call_with_retry(): {error}",
                        exc_info=True,
                        extra={
                            "function": "_api_call_with_retry",
                            "attempt": attempt + 1,
                            "max_retries": max_retries,
                            "status_code": status_code
                        }
                    )
                    raise
            except Exception as e:
                logger.error(
                    f"Unexpected error in _api_call_with_retry(): {e}",
                    exc_info=True,
                    extra={"function": "_api_call_with_retry", "max_retries": max_retries}
                )
                raise
    
    def list_emails(
        self,
        max_results: int = 500,
        page_token: Optional[str] = None,
        query: Optional[str] = None
    ) -> Dict:
        """
        List email message IDs from Gmail
        
        Args:
            max_results: Maximum number of results per page (max 500)
            page_token: Token for pagination
            query: Gmail search query (e.g., "from:example@gmail.com")
            
        Returns:
            Dict with 'messages' list and 'nextPageToken' if more pages exist
        """
        params = {
            'userId': 'me',
            'maxResults': min(max_results, 500)  # Gmail API max is 500
        }
        
        if page_token:
            params['pageToken'] = page_token
        
        if query:
            params['q'] = query
        
        logger.debug(f"Listing emails: max_results={max_results}, query={query}, page_token={'present' if page_token else 'none'}")
        
        def api_call():
            return self.service.users().messages().list(**params).execute()
        
        try:
            results = self._api_call_with_retry(api_call)
            message_count = len(results.get('messages', []))
            logger.info(f"Listed {message_count} emails (has_next_page: {bool(results.get('nextPageToken'))})")
            return results
        except HttpError as error:
            error_msg = f"Error listing emails in GmailService.list_emails() with max_results={max_results}, query={query}"
            logger.error(
                error_msg,
                exc_info=True,
                extra={
                    "function": "list_emails",
                    "max_results": max_results,
                    "query": query,
                    "page_token": "present" if page_token else "none",
                    "status_code": error.resp.status if hasattr(error, 'resp') else None
                }
            )
            raise
    
    def get_email(self, message_id: str, format: str = 'full') -> Dict:
        """
        Get full email content by message ID
        
        Args:
            message_id: Gmail message ID
            format: Message format ('full', 'metadata', 'minimal', 'raw')
            
        Returns:
            Gmail API message dict
            
        Raises:
            ValueError: If message_id or format is invalid
        """
        # Input validation
        if not message_id or not isinstance(message_id, str):
            raise ValueError(f"Invalid message_id: {message_id}. Must be a non-empty string.")
        if format not in ['full', 'metadata', 'minimal', 'raw']:
            raise ValueError(f"Invalid format: {format}. Must be one of: full, metadata, minimal, raw.")
        
        logger.debug(f"Fetching email {message_id} with format={format}")
        
        def api_call():
            return self.service.users().messages().get(
                userId='me',
                id=message_id,
                format=format
            ).execute()
        
        # Rate limiting BEFORE API call to prevent quota issues
        time.sleep(self.rate_limit_delay)
        
        try:
            message = self._api_call_with_retry(api_call)
            
            logger.debug(f"Successfully fetched email {message_id}")
            return message
        except HttpError as error:
            error_msg = f"Error fetching email {message_id} in GmailService.get_email() with format={format}"
            logger.error(
                error_msg,
                exc_info=True,
                extra={
                    "function": "get_email",
                    "message_id": message_id,
                    "format": format,
                    "status_code": error.resp.status if hasattr(error, 'resp') else None
                }
            )
            raise
    
    def get_parsed_email(self, message_id: str) -> Optional[Dict]:
        """
        Get and parse email by message ID
        
        Args:
            message_id: Gmail message ID
            
        Returns:
            Parsed email dict or None if error
            
        Raises:
            ValueError: If message_id is invalid
        """
        # Input validation
        if not message_id or not isinstance(message_id, str):
            logger.error(f"Invalid message_id: {message_id}")
            return None
        try:
            message = self.get_email(message_id, format='full')
            parsed = self.parser.parse_message(message)
            logger.debug(f"Successfully parsed email {message_id}")
            return parsed
        except Exception as e:
            logger.error(
                f"Error parsing email {message_id} in get_parsed_email(): {e}",
                exc_info=True,
                extra={"function": "get_parsed_email", "message_id": message_id}
            )
            return None
    
    def fetch_all_message_ids(
        self,
        max_emails: Optional[int] = None,
        batch_size: int = 500,
        query: Optional[str] = None
    ) -> List[str]:
        """
        Fetch all message IDs with pagination
        
        Args:
            max_emails: Maximum number of emails to fetch (None = all)
            batch_size: Number of emails per page (max 500)
            query: Gmail search query
            
        Returns:
            List of message IDs
        """
        all_ids = []
        page_token = None
        
        while True:
            # Calculate how many to fetch in this batch
            remaining = None
            if max_emails:
                remaining = max_emails - len(all_ids)
                if remaining <= 0:
                    break
                batch_size = min(batch_size, remaining)
            
            # Fetch batch
            results = self.list_emails(
                max_results=batch_size,
                page_token=page_token,
                query=query
            )
            
            messages = results.get('messages', [])
            if not messages:
                break
            
            # Add IDs to list
            all_ids.extend([msg['id'] for msg in messages])
            
            # Check if we've reached the limit
            if max_emails and len(all_ids) >= max_emails:
                break
            
            # Get next page token
            page_token = results.get('nextPageToken')
            if not page_token:
                break
            
            # Small delay between pages
            time.sleep(0.2)
        
        return all_ids[:max_emails] if max_emails else all_ids
    
    def fetch_and_parse_emails(
        self,
        max_emails: Optional[int] = None,
        batch_size: int = 100,
        query: Optional[str] = None
    ) -> List[Dict]:
        """
        Fetch and parse emails with pagination and rate limiting
        
        Args:
            max_emails: Maximum number of emails to fetch (None = all)
            batch_size: Number of emails per batch (for progress tracking)
            query: Gmail search query
            
        Returns:
            List of parsed email dicts
        """
        # First, get all message IDs
        logger.info("Fetching message IDs...")
        message_ids = self.fetch_all_message_ids(
            max_emails=max_emails,
            batch_size=500,  # Use max for ID fetching
            query=query
        )
        
        logger.info(f"Found {len(message_ids)} emails. Fetching full content...")
        
        # Then fetch and parse each email
        parsed_emails = []
        total = len(message_ids)
        
        for i, message_id in enumerate(message_ids, 1):
            email_data = self.get_parsed_email(message_id)
            if email_data:
                parsed_emails.append(email_data)
            
            # Progress update
            if i % batch_size == 0 or i == total:
                logger.info(f"Progress: {i}/{total} emails ({len(parsed_emails)} parsed successfully)")
        
        logger.info(f"Completed: {len(parsed_emails)}/{total} emails parsed")
        return parsed_emails
