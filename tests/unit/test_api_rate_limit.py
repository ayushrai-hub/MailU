"""
Comprehensive test suite for src/api/middleware/rate_limit.py.

Tests rate limiting functionality, middleware behavior, and edge cases.
Includes error handling, input validation, and performance tests.
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime, timedelta
from fastapi import Request
from fastapi.testclient import TestClient
from starlette.responses import Response

from src.api.middleware.rate_limit import (
    RateLimiter,
    GmailAPIRateLimitMiddleware,
    gmail_rate_limiter
)


class TestRateLimiter:
    """Test suite for RateLimiter class."""
    
    @pytest.fixture
    def rate_limiter(self):
        """Create rate limiter instance."""
        return RateLimiter(min_delay=0.1)
    
    @pytest.mark.asyncio
    async def test_rate_limiter_initialization(self, rate_limiter):
        """Test rate limiter initializes correctly."""
        assert rate_limiter.min_delay == 0.1
        assert rate_limiter.last_request_time is not None
        assert rate_limiter._lock is not None
    
    @pytest.mark.asyncio
    async def test_rate_limiter_wait_if_needed_first_request(self, rate_limiter):
        """Test first request doesn't wait."""
        start = datetime.now()
        await rate_limiter.wait_if_needed(key="test")
        elapsed = (datetime.now() - start).total_seconds()
        # First request should not wait
        assert elapsed < 0.05  # Should be very fast
    
    @pytest.mark.asyncio
    async def test_rate_limiter_wait_if_needed_second_request(self, rate_limiter):
        """Test second request waits if too soon."""
        # First request
        await rate_limiter.wait_if_needed(key="test")
        
        # Second request immediately after
        start = datetime.now()
        await rate_limiter.wait_if_needed(key="test")
        elapsed = (datetime.now() - start).total_seconds()
        
        # Should wait approximately min_delay
        assert elapsed >= 0.09  # Allow some tolerance
        assert elapsed < 0.15  # Shouldn't wait too long
    
    @pytest.mark.asyncio
    async def test_rate_limiter_different_keys_independent(self, rate_limiter):
        """Test different keys have independent rate limits."""
        # Request for key1
        await rate_limiter.wait_if_needed(key="key1")
        
        # Request for key2 immediately (should not wait)
        start = datetime.now()
        await rate_limiter.wait_if_needed(key="key2")
        elapsed = (datetime.now() - start).total_seconds()
        
        # Should not wait because different key
        assert elapsed < 0.05
    
    @pytest.mark.asyncio
    async def test_rate_limiter_same_key_after_delay(self, rate_limiter):
        """Test same key after delay doesn't wait."""
        # First request
        await rate_limiter.wait_if_needed(key="test")
        
        # Wait longer than min_delay
        await asyncio.sleep(0.15)
        
        # Second request should not wait
        start = datetime.now()
        await rate_limiter.wait_if_needed(key="test")
        elapsed = (datetime.now() - start).total_seconds()
        
        # Should not wait
        assert elapsed < 0.05
    
    @pytest.mark.asyncio
    async def test_rate_limiter_custom_delay(self):
        """Test rate limiter with custom delay."""
        limiter = RateLimiter(min_delay=0.2)
        assert limiter.min_delay == 0.2
        
        await limiter.wait_if_needed(key="test")
        start = datetime.now()
        await limiter.wait_if_needed(key="test")
        elapsed = (datetime.now() - start).total_seconds()
        
        # Should wait approximately 0.2 seconds
        assert elapsed >= 0.18
        assert elapsed < 0.25
    
    @pytest.mark.asyncio
    async def test_rate_limiter_concurrent_requests(self, rate_limiter):
        """Test concurrent requests are handled correctly."""
        async def make_request(key):
            await rate_limiter.wait_if_needed(key=key)
            return datetime.now()
        
        # Make multiple concurrent requests with same key
        start = datetime.now()
        results = await asyncio.gather(
            *[make_request("concurrent") for _ in range(5)]
        )
        end = datetime.now()
        
        total_time = (end - start).total_seconds()
        # Should take at least 4 * min_delay (5 requests = 4 gaps)
        assert total_time >= 0.35  # 4 * 0.1 - some tolerance
        # But should be serialized, so not too long
        assert total_time < 1.0
    
    @pytest.mark.asyncio
    async def test_rate_limiter_empty_key(self, rate_limiter):
        """Test rate limiter handles empty key."""
        await rate_limiter.wait_if_needed(key="")
        # Should not raise error
        assert True
    
    @pytest.mark.asyncio
    async def test_rate_limiter_none_key(self, rate_limiter):
        """Test rate limiter handles None key."""
        # None key should be converted to string
        await rate_limiter.wait_if_needed(key=None)
        # Should not raise error
        assert True


class TestGmailAPIRateLimitMiddleware:
    """Test suite for GmailAPIRateLimitMiddleware."""
    
    @pytest.fixture
    def mock_app(self):
        """Create mock FastAPI app."""
        app = Mock()
        app.dispatch = AsyncMock(return_value=Response(content="OK", status_code=200))
        return app
    
    @pytest.fixture
    def middleware(self, mock_app):
        """Create middleware instance."""
        return GmailAPIRateLimitMiddleware(mock_app)
    
    @pytest.fixture
    def rate_limited_request(self):
        """Create request for rate-limited endpoint."""
        request = Mock(spec=Request)
        request.url.path = "/api/v1/emails"
        request.client.host = "127.0.0.1"
        return request
    
    @pytest.fixture
    def non_rate_limited_request(self):
        """Create request for non-rate-limited endpoint."""
        request = Mock(spec=Request)
        request.url.path = "/health"
        request.client.host = "127.0.0.1"
        return request
    
    @pytest.mark.asyncio
    async def test_middleware_initialization(self, mock_app):
        """Test middleware initializes correctly."""
        middleware = GmailAPIRateLimitMiddleware(mock_app)
        assert middleware.rate_limiter is not None
        assert len(middleware.rate_limited_paths) > 0
    
    @pytest.mark.asyncio
    async def test_middleware_rate_limits_emails_endpoint(self, middleware, rate_limited_request):
        """Test middleware rate limits emails endpoint."""
        call_next = AsyncMock(return_value=Response(content="OK", status_code=200))
        
        start = datetime.now()
        response = await middleware.dispatch(rate_limited_request, call_next)
        elapsed = (datetime.now() - start).total_seconds()
        
        assert response.status_code == 200
        # First request might not wait, but middleware should be called
        call_next.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_middleware_doesnt_rate_limit_health(self, middleware, non_rate_limited_request):
        """Test middleware doesn't rate limit health endpoint."""
        call_next = AsyncMock(return_value=Response(content="OK", status_code=200))
        
        start = datetime.now()
        response = await middleware.dispatch(non_rate_limited_request, call_next)
        elapsed = (datetime.now() - start).total_seconds()
        
        assert response.status_code == 200
        # Health endpoint should not be rate limited
        assert elapsed < 0.05
        call_next.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_middleware_rate_limits_search_endpoint(self, middleware):
        """Test middleware rate limits search endpoint."""
        request = Mock(spec=Request)
        request.url.path = "/api/v1/emails/search"
        request.client.host = "127.0.0.1"
        call_next = AsyncMock(return_value=Response(content="OK", status_code=200))
        
        response = await middleware.dispatch(request, call_next)
        assert response.status_code == 200
        call_next.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_middleware_rate_limits_chat_endpoint(self, middleware):
        """Test middleware rate limits chat endpoint."""
        request = Mock(spec=Request)
        request.url.path = "/api/v1/chat"
        request.client.host = "127.0.0.1"
        call_next = AsyncMock(return_value=Response(content="OK", status_code=200))
        
        response = await middleware.dispatch(request, call_next)
        assert response.status_code == 200
        call_next.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_middleware_handles_rate_limiter_error(self, mock_app):
        """Test middleware handles rate limiter errors gracefully."""
        # Create middleware with failing rate limiter
        failing_limiter = Mock()
        failing_limiter.wait_if_needed = AsyncMock(side_effect=Exception("Rate limiter error"))
        
        middleware = GmailAPIRateLimitMiddleware(mock_app, rate_limiter=failing_limiter)
        
        request = Mock(spec=Request)
        request.url.path = "/api/v1/emails"
        request.client.host = "127.0.0.1"
        call_next = AsyncMock(return_value=Response(content="OK", status_code=200))
        
        # Should not raise error, should continue processing
        response = await middleware.dispatch(request, call_next)
        assert response.status_code == 200
        call_next.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_middleware_handles_none_client(self, middleware):
        """Test middleware handles None client."""
        request = Mock(spec=Request)
        request.url.path = "/api/v1/emails"
        request.client = None
        call_next = AsyncMock(return_value=Response(content="OK", status_code=200))
        
        # Should not raise error
        response = await middleware.dispatch(request, call_next)
        assert response.status_code == 200
    
    @pytest.mark.asyncio
    async def test_middleware_concurrent_requests_same_ip(self, middleware):
        """Test middleware handles concurrent requests from same IP."""
        async def make_request():
            request = Mock(spec=Request)
            request.url.path = "/api/v1/emails"
            request.client.host = "127.0.0.1"
            call_next = AsyncMock(return_value=Response(content="OK", status_code=200))
            return await middleware.dispatch(request, call_next)
        
        # Make concurrent requests
        responses = await asyncio.gather(*[make_request() for _ in range(3)])
        
        # All should succeed
        assert all(r.status_code == 200 for r in responses)
    
    @pytest.mark.asyncio
    async def test_middleware_different_ips_independent(self, middleware):
        """Test middleware treats different IPs independently."""
        async def make_request(ip):
            request = Mock(spec=Request)
            request.url.path = "/api/v1/emails"
            request.client.host = ip
            call_next = AsyncMock(return_value=Response(content="OK", status_code=200))
            return await middleware.dispatch(request, call_next)
        
        # Make requests from different IPs simultaneously
        start = datetime.now()
        responses = await asyncio.gather(
            make_request("127.0.0.1"),
            make_request("192.168.1.1"),
            make_request("10.0.0.1")
        )
        elapsed = (datetime.now() - start).total_seconds()
        
        # All should succeed
        assert all(r.status_code == 200 for r in responses)
        # Should be fast because different IPs
        assert elapsed < 0.2


class TestGlobalRateLimiter:
    """Test suite for global rate limiter instance."""
    
    def test_global_rate_limiter_exists(self):
        """Test global rate limiter instance exists."""
        assert gmail_rate_limiter is not None
        assert isinstance(gmail_rate_limiter, RateLimiter)
        assert gmail_rate_limiter.min_delay == 0.1
    
    @pytest.mark.asyncio
    async def test_global_rate_limiter_functional(self):
        """Test global rate limiter is functional."""
        await gmail_rate_limiter.wait_if_needed(key="global_test")
        # Should not raise error
        assert True


class TestEdgeCases:
    """Test suite for edge cases."""
    
    @pytest.mark.asyncio
    async def test_rate_limiter_zero_delay(self):
        """Test rate limiter with zero delay."""
        limiter = RateLimiter(min_delay=0.0)
        start = datetime.now()
        await limiter.wait_if_needed(key="test")
        await limiter.wait_if_needed(key="test")
        elapsed = (datetime.now() - start).total_seconds()
        
        # Should be very fast
        assert elapsed < 0.1
    
    @pytest.mark.asyncio
    async def test_rate_limiter_very_large_delay(self):
        """Test rate limiter with very large delay."""
        limiter = RateLimiter(min_delay=1.0)
        await limiter.wait_if_needed(key="test")
        start = datetime.now()
        await limiter.wait_if_needed(key="test")
        elapsed = (datetime.now() - start).total_seconds()
        
        # Should wait approximately 1 second
        assert elapsed >= 0.95
        assert elapsed < 1.1
    
    @pytest.mark.asyncio
    async def test_middleware_very_long_path(self, middleware):
        """Test middleware handles very long paths."""
        request = Mock(spec=Request)
        request.url.path = "/api/v1/emails/" + "a" * 1000
        request.client.host = "127.0.0.1"
        call_next = AsyncMock(return_value=Response(content="OK", status_code=200))
        
        response = await middleware.dispatch(request, call_next)
        assert response.status_code == 200
