"""
Caching utilities for query and result caching.

This module provides LRU cache and TTL-based caching for database queries,
embedding results, and search results to improve performance.
"""

import hashlib
import json
import logging
import time
from functools import lru_cache, wraps
from typing import Any, Callable, Dict, Optional, TypeVar
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# Type variable for generic function decorators
F = TypeVar('F', bound=Callable[..., Any])


class TTLCache:
    """Time-To-Live cache with automatic expiration."""
    
    def __init__(self, ttl_seconds: int = 300):
        """
        Initialize TTL cache.
        
        Args:
            ttl_seconds: Time-to-live in seconds (default: 5 minutes)
        """
        self.cache: Dict[str, tuple[Any, float]] = {}
        self.ttl_seconds = ttl_seconds
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache if it hasn't expired.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found or expired
        """
        if key not in self.cache:
            return None
        
        value, expiry_time = self.cache[key]
        
        # Check if expired
        if time.time() > expiry_time:
            del self.cache[key]
            return None
        
        return value
    
    def set(self, key: str, value: Any) -> None:
        """
        Set value in cache with TTL.
        
        Args:
            key: Cache key
            value: Value to cache
        """
        expiry_time = time.time() + self.ttl_seconds
        self.cache[key] = (value, expiry_time)
    
    def clear(self) -> None:
        """Clear all entries from cache."""
        self.cache.clear()
    
    def evict_expired(self) -> int:
        """
        Remove expired entries from cache.
        
        Returns:
            Number of entries removed
        """
        current_time = time.time()
        expired_keys = [
            key for key, (_, expiry_time) in self.cache.items()
            if current_time > expiry_time
        ]
        
        for key in expired_keys:
            del self.cache[key]
        
        return len(expired_keys)


# Global cache instances
_query_cache = TTLCache(ttl_seconds=300)  # 5 minutes for queries
_search_cache = TTLCache(ttl_seconds=3600)  # 1 hour for search results
_embedding_cache: Dict[str, Any] = {}  # LRU-style cache for embeddings


def hash_query(query: Any, params: Optional[Dict[str, Any]] = None) -> str:
    """
    Generate hash for a query and parameters.
    
    Args:
        query: Query string or object
        params: Optional query parameters
        
    Returns:
        MD5 hash string
    """
    if params:
        query_str = json.dumps({"query": str(query), "params": params}, sort_keys=True)
    else:
        query_str = str(query)
    
    return hashlib.md5(query_str.encode()).hexdigest()


def cache_query(ttl_seconds: int = 300):
    """
    Decorator to cache database query results.
    
    Args:
        ttl_seconds: Cache TTL in seconds (default: 5 minutes)
        
    Example:
        @cache_query(ttl_seconds=600)
        def get_emails_by_category(session, category: str):
            return session.query(Email).filter(Email.category == category).all()
    """
    cache = TTLCache(ttl_seconds=ttl_seconds)
    
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Generate cache key from function name and arguments
            cache_key = f"{func.__name__}:{hash_query(args, kwargs)}"
            
            # Try to get from cache
            cached_result = cache.get(cache_key)
            if cached_result is not None:
                logger.debug(f"Cache hit for {func.__name__}")
                return cached_result
            
            # Execute function and cache result
            result = func(*args, **kwargs)
            cache.set(cache_key, result)
            logger.debug(f"Cached result for {func.__name__}")
            
            return result
        
        return wrapper  # type: ignore
    
    return decorator


def cache_search_result(ttl_seconds: int = 3600):
    """
    Decorator to cache search results.
    
    Args:
        ttl_seconds: Cache TTL in seconds (default: 1 hour)
        
    Example:
        @cache_search_result(ttl_seconds=3600)
        def semantic_search(query: str, k: int = 10):
            return search_service.search(query, k)
    """
    cache = TTLCache(ttl_seconds=ttl_seconds)
    
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Generate cache key from function name, query, and filters
            query = args[0] if args else kwargs.get('query', '')
            filters = kwargs.get('filters', {})
            k = kwargs.get('k', 10)
            cache_key = f"search:{hash_query(query, {'filters': filters, 'k': k})}"
            
            # Try to get from cache
            cached_result = cache.get(cache_key)
            if cached_result is not None:
                logger.debug(f"Search cache hit for query: {query[:50]}...")
                return cached_result
            
            # Execute function and cache result
            result = func(*args, **kwargs)
            cache.set(cache_key, result)
            logger.debug(f"Cached search result for query: {query[:50]}...")
            
            return result
        
        return wrapper  # type: ignore
    
    return decorator


def get_embedding_cache() -> Dict[str, Any]:
    """
    Get the embedding cache dictionary.
    
    Returns:
        Embedding cache dictionary
    """
    return _embedding_cache


def clear_query_cache() -> None:
    """Clear all query caches."""
    _query_cache.clear()
    logger.info("Query cache cleared")


def clear_search_cache() -> None:
    """Clear all search caches."""
    _search_cache.clear()
    logger.info("Search cache cleared")


def clear_all_caches() -> None:
    """Clear all caches."""
    clear_query_cache()
    clear_search_cache()
    _embedding_cache.clear()
    logger.info("All caches cleared")


def get_cache_stats() -> Dict[str, Any]:
    """
    Get cache statistics.
    
    Returns:
        Dictionary with cache statistics
    """
    return {
        "query_cache_size": len(_query_cache.cache),
        "search_cache_size": len(_search_cache.cache),
        "embedding_cache_size": len(_embedding_cache),
    }
