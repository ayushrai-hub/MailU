"""
Rate limiting middleware for Gmail API calls.

Implements async rate limiting to ensure 100ms minimum delay
between Gmail API requests as per Gmail API quotas.
"""

import asyncio
import logging
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Optional
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

logger = logging.getLogger(__name__)


class RateLimiter:
    """
    Rate limiter for Gmail API (100ms between requests).
    
    This ensures we don't exceed Gmail API rate limits by enforcing
    a minimum delay between requests.
    """
    
    def __init__(self, min_delay: float = 0.1):
        """
        Initialize rate limiter.
        
        Args:
            min_delay: Minimum delay in seconds between requests (default: 0.1 = 100ms)
        """
        self.min_delay = min_delay
        self.last_request_time: dict[str, datetime] = defaultdict(lambda: datetime.min)
        self._lock = asyncio.Lock()
    
    async def wait_if_needed(self, key: str = "default") -> None:
        """
        Wait if needed to respect rate limit.
        
        Args:
            key: Key to track rate limiting (e.g., user ID, API endpoint)
        """
        async with self._lock:
            now = datetime.now()
            last_time = self.last_request_time[key]
            
            time_since_last = (now - last_time).total_seconds()
            if time_since_last < self.min_delay:
                wait_time = self.min_delay - time_since_last
                logger.debug(f"Rate limiting: waiting {wait_time:.3f}s for key '{key}'")
                await asyncio.sleep(wait_time)
            
            self.last_request_time[key] = datetime.now()


class GmailAPIRateLimitMiddleware(BaseHTTPMiddleware):
    """
    Middleware to rate limit Gmail API calls.
    
    Applies rate limiting to endpoints that interact with Gmail API.
    """
    
    def __init__(self, app, rate_limiter: Optional[RateLimiter] = None):
        """
        Initialize middleware.
        
        Args:
            app: FastAPI application
            rate_limiter: Rate limiter instance (creates new one if None)
        """
        super().__init__(app)
        self.rate_limiter = rate_limiter or RateLimiter(min_delay=0.1)
        # Endpoints that require rate limiting
        self.rate_limited_paths = [
            "/api/v1/emails",
            "/api/v1/emails/search",
            "/api/v1/chat",
        ]
    
    async def dispatch(self, request: Request, call_next) -> Response:
        """
        Process request with rate limiting.
        
        Args:
            request: FastAPI request
            call_next: Next middleware/endpoint
            
        Returns:
            Response from endpoint
        """
        # Check if this endpoint needs rate limiting
        path = request.url.path
        needs_rate_limit = any(
            path.startswith(limited_path) for limited_path in self.rate_limited_paths
        )
        
        if needs_rate_limit:
            # Use client IP as rate limit key
            client_ip = request.client.host if request.client else "unknown"
            
            try:
                await self.rate_limiter.wait_if_needed(key=client_ip)
            except Exception as e:
                logger.error(f"Rate limiting error: {e}")
                # Don't block request if rate limiter fails
                pass
        
        # Process request
        response = await call_next(request)
        return response


# Global rate limiter instance
gmail_rate_limiter = RateLimiter(min_delay=0.1)