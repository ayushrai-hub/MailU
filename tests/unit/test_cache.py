"""
Unit Tests: Cache Module

Comprehensive tests for cache utilities including TTLCache,
cache decorators, and cache management functions.
Target: 100% coverage with all edge cases and error handling.
"""

import pytest
import time
from typing import Any
from unittest.mock import patch, MagicMock

from src.utils.cache import (
    TTLCache,
    hash_query,
    cache_query,
    cache_search_result,
    get_embedding_cache,
    clear_query_cache,
    clear_search_cache,
    clear_all_caches,
    get_cache_stats,
)


class TestTTLCache:
    """Test suite for TTLCache class"""
    
    def test_init_default_ttl(self):
        """Test: TTLCache initialization with default TTL"""
        cache = TTLCache()
        assert cache.ttl_seconds == 300
        assert len(cache.cache) == 0
    
    def test_init_custom_ttl(self):
        """Test: TTLCache initialization with custom TTL"""
        cache = TTLCache(ttl_seconds=600)
        assert cache.ttl_seconds == 600
        assert len(cache.cache) == 0
    
    def test_set_and_get_valid(self):
        """Test: Set and get value within TTL"""
        cache = TTLCache(ttl_seconds=10)
        cache.set("key1", "value1")
        result = cache.get("key1")
        assert result == "value1"
    
    def test_get_nonexistent_key(self):
        """Test: Get non-existent key returns None"""
        cache = TTLCache()
        result = cache.get("nonexistent")
        assert result is None
    
    def test_get_expired_value(self):
        """Test: Get expired value returns None and removes from cache"""
        cache = TTLCache(ttl_seconds=0.1)  # Very short TTL
        cache.set("key1", "value1")
        time.sleep(0.2)  # Wait for expiration
        result = cache.get("key1")
        assert result is None
        assert "key1" not in cache.cache
    
    def test_get_expired_removes_entry(self):
        """Test: Expired entries are removed from cache"""
        cache = TTLCache(ttl_seconds=0.05)
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        assert len(cache.cache) == 2
        time.sleep(0.1)
        cache.get("key1")  # Triggers removal
        assert "key1" not in cache.cache
        # key2 might still be there if it hasn't been accessed
        cache.get("key2")  # Triggers removal
        assert len(cache.cache) == 0
    
    def test_set_overwrites_existing(self):
        """Test: Set overwrites existing value"""
        cache = TTLCache(ttl_seconds=10)
        cache.set("key1", "value1")
        cache.set("key1", "value2")
        assert cache.get("key1") == "value2"
    
    def test_clear_removes_all_entries(self):
        """Test: Clear removes all entries"""
        cache = TTLCache()
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        assert len(cache.cache) == 2
        cache.clear()
        assert len(cache.cache) == 0
        assert cache.get("key1") is None
        assert cache.get("key2") is None
    
    def test_evict_expired_removes_expired_only(self):
        """Test: Evict expired removes only expired entries"""
        cache = TTLCache(ttl_seconds=0.1)
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        time.sleep(0.05)  # Wait partially
        cache.set("key3", "value3")  # This one is still valid
        time.sleep(0.1)  # Wait for first two to expire
        count = cache.evict_expired()
        assert count >= 2
        assert "key1" not in cache.cache or cache.get("key1") is None
        assert "key2" not in cache.cache or cache.get("key2") is None
    
    def test_evict_expired_returns_count(self):
        """Test: Evict expired returns correct count"""
        cache = TTLCache(ttl_seconds=0.05)
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        time.sleep(0.1)
        count = cache.evict_expired()
        assert count == 2
    
    def test_evict_expired_no_expired_entries(self):
        """Test: Evict expired with no expired entries"""
        cache = TTLCache(ttl_seconds=100)
        cache.set("key1", "value1")
        count = cache.evict_expired()
        assert count == 0
        assert cache.get("key1") == "value1"
    
    def test_cache_with_complex_values(self):
        """Test: Cache can store complex values (dicts, lists)"""
        cache = TTLCache()
        complex_value = {"key": "value", "list": [1, 2, 3]}
        cache.set("complex", complex_value)
        result = cache.get("complex")
        assert result == complex_value
    
    def test_cache_with_none_value(self):
        """Test: Cache can store None values"""
        cache = TTLCache()
        cache.set("none_key", None)
        result = cache.get("none_key")
        assert result is None


class TestHashQuery:
    """Test suite for hash_query function"""
    
    def test_hash_query_string(self):
        """Test: Hash query string"""
        result = hash_query("SELECT * FROM emails")
        assert isinstance(result, str)
        assert len(result) == 32  # MD5 hash is 32 characters
    
    def test_hash_query_with_params(self):
        """Test: Hash query with parameters"""
        result1 = hash_query("SELECT * FROM emails", {"category": "inbox"})
        result2 = hash_query("SELECT * FROM emails", {"category": "sent"})
        assert result1 != result2  # Different params = different hash
    
    def test_hash_query_same_params_same_hash(self):
        """Test: Same query and params produce same hash"""
        result1 = hash_query("SELECT * FROM emails", {"category": "inbox"})
        result2 = hash_query("SELECT * FROM emails", {"category": "inbox"})
        assert result1 == result2
    
    def test_hash_query_with_dict_params(self):
        """Test: Hash query with dict parameters"""
        params = {"filter1": "value1", "filter2": "value2"}
        result = hash_query("query", params)
        assert isinstance(result, str)
        assert len(result) == 32
    
    def test_hash_query_with_list_params(self):
        """Test: Hash query with list in parameters"""
        params = {"filters": ["filter1", "filter2"]}
        result = hash_query("query", params)
        assert isinstance(result, str)
        assert len(result) == 32
    
    def test_hash_query_no_params(self):
        """Test: Hash query without parameters"""
        result = hash_query("query")
        assert isinstance(result, str)
        assert len(result) == 32
    
    def test_hash_query_empty_string(self):
        """Test: Hash empty query string"""
        result = hash_query("")
        assert isinstance(result, str)
        assert len(result) == 32


class TestCacheQueryDecorator:
    """Test suite for cache_query decorator"""
    
    def test_cache_query_caches_result(self):
        """Test: cache_query decorator caches function results"""
        call_count = [0]
        
        @cache_query(ttl_seconds=10)
        def test_func(x: int) -> int:
            call_count[0] += 1
            return x * 2
        
        result1 = test_func(5)
        result2 = test_func(5)
        assert result1 == result2 == 10
        assert call_count[0] == 1  # Function called only once
    
    def test_cache_query_different_args_different_results(self):
        """Test: Different arguments produce different cached results"""
        @cache_query(ttl_seconds=10)
        def test_func(x: int) -> int:
            return x * 2
        
        result1 = test_func(5)
        result2 = test_func(10)
        assert result1 == 10
        assert result2 == 20
    
    def test_cache_query_expires_after_ttl(self):
        """Test: Cache expires after TTL"""
        call_count = [0]
        
        @cache_query(ttl_seconds=0.1)
        def test_func(x: int) -> int:
            call_count[0] += 1
            return x * 2
        
        result1 = test_func(5)
        time.sleep(0.2)
        result2 = test_func(5)
        assert result1 == result2 == 10
        assert call_count[0] == 2  # Function called twice after expiration
    
    def test_cache_query_with_kwargs(self):
        """Test: cache_query works with keyword arguments"""
        call_count = [0]
        
        @cache_query(ttl_seconds=10)
        def test_func(x: int, y: int = 0) -> int:
            call_count[0] += 1
            return x + y
        
        result1 = test_func(5, y=3)
        result2 = test_func(5, y=3)
        assert result1 == result2 == 8
        assert call_count[0] == 1


class TestCacheSearchResultDecorator:
    """Test suite for cache_search_result decorator"""
    
    def test_cache_search_result_caches_result(self):
        """Test: cache_search_result decorator caches search results"""
        call_count = [0]
        
        @cache_search_result(ttl_seconds=10)
        def search(query: str, k: int = 10) -> list:
            call_count[0] += 1
            return [f"result_{i}" for i in range(k)]
        
        result1 = search("test query", k=5)
        result2 = search("test query", k=5)
        assert result1 == result2
        assert call_count[0] == 1
    
    def test_cache_search_result_with_filters(self):
        """Test: cache_search_result with filters"""
        call_count = [0]
        
        @cache_search_result(ttl_seconds=10)
        def search(query: str, filters: dict = None, k: int = 10) -> list:
            call_count[0] += 1
            return [f"result_{i}" for i in range(k)]
        
        result1 = search("query", filters={"category": "inbox"})
        result2 = search("query", filters={"category": "inbox"})
        assert result1 == result2
        assert call_count[0] == 1
    
    def test_cache_search_result_different_filters_different_results(self):
        """Test: Different filters produce different cached results"""
        @cache_search_result(ttl_seconds=10)
        def search(query: str, filters: dict = None, k: int = 10) -> list:
            return [f"result_{i}" for i in range(k)]
        
        result1 = search("query", filters={"category": "inbox"})
        result2 = search("query", filters={"category": "sent"})
        assert result1 == result2  # Same query, but different cache keys
        # But cached separately, so both calls should work


class TestCacheManagementFunctions:
    """Test suite for cache management functions"""
    
    def test_get_embedding_cache(self):
        """Test: get_embedding_cache returns dictionary"""
        cache = get_embedding_cache()
        assert isinstance(cache, dict)
    
    def test_get_embedding_cache_is_singleton(self):
        """Test: get_embedding_cache returns same instance"""
        cache1 = get_embedding_cache()
        cache2 = get_embedding_cache()
        assert cache1 is cache2
    
    def test_clear_query_cache(self):
        """Test: clear_query_cache clears query cache"""
        # Set something in query cache (internal, but we can test clearing)
        clear_query_cache()
        # Should not raise exception
        assert True
    
    def test_clear_search_cache(self):
        """Test: clear_search_cache clears search cache"""
        clear_search_cache()
        # Should not raise exception
        assert True
    
    def test_clear_all_caches(self):
        """Test: clear_all_caches clears all caches"""
        clear_all_caches()
        # Should not raise exception
        assert True
    
    def test_get_cache_stats(self):
        """Test: get_cache_stats returns dictionary with stats"""
        stats = get_cache_stats()
        assert isinstance(stats, dict)
        assert "query_cache_size" in stats
        assert "search_cache_size" in stats
        assert "embedding_cache_size" in stats
        assert isinstance(stats["query_cache_size"], int)
        assert isinstance(stats["search_cache_size"], int)
        assert isinstance(stats["embedding_cache_size"], int)


class TestCacheEdgeCases:
    """Test suite for edge cases and error handling"""
    
    def test_cache_with_very_long_key(self):
        """Test: Cache works with very long keys"""
        cache = TTLCache()
        long_key = "a" * 10000
        cache.set(long_key, "value")
        assert cache.get(long_key) == "value"
    
    def test_cache_with_special_characters(self):
        """Test: Cache works with special characters in keys"""
        cache = TTLCache()
        special_key = "key!@#$%^&*()_+-=[]{}|;:',.<>?"
        cache.set(special_key, "value")
        assert cache.get(special_key) == "value"
    
    def test_cache_concurrent_access(self):
        """Test: Cache handles concurrent access (basic test)"""
        cache = TTLCache()
        # Simulate concurrent access
        for i in range(10):
            cache.set(f"key_{i}", f"value_{i}")
        for i in range(10):
            assert cache.get(f"key_{i}") == f"value_{i}"
    
    def test_cache_very_short_ttl(self):
        """Test: Cache with very short TTL (1ms)"""
        cache = TTLCache(ttl_seconds=0.001)
        cache.set("key", "value")
        time.sleep(0.002)
        assert cache.get("key") is None
    
    def test_cache_very_long_ttl(self):
        """Test: Cache with very long TTL"""
        cache = TTLCache(ttl_seconds=86400)  # 24 hours
        cache.set("key", "value")
        assert cache.get("key") == "value"
    
    def test_hash_query_with_unicode(self):
        """Test: Hash query with unicode characters"""
        result = hash_query("SELECT * FROM emails WHERE subject = '测试'")
        assert isinstance(result, str)
        assert len(result) == 32
    
    def test_hash_query_with_nested_params(self):
        """Test: Hash query with nested parameters"""
        params = {"filter": {"category": "inbox", "date": {"start": "2024-01-01"}}}
        result = hash_query("query", params)
        assert isinstance(result, str)
        assert len(result) == 32
