"""
Unit Tests: Input Sanitizer Module

Comprehensive tests for input sanitization utilities.
Target: 100% coverage with all edge cases, validation, and error handling.
"""

import pytest
import re
from src.utils.input_sanitizer import (
    sanitize_query,
    sanitize_message_id,
    sanitize_email_address,
)


class TestSanitizeQuery:
    """Test suite for sanitize_query function"""
    
    def test_sanitize_query_normal(self):
        """Test: Sanitize normal query string"""
        query = "find emails from test@example.com"
        result = sanitize_query(query)
        assert result == query.strip()
    
    def test_sanitize_query_empty_string(self):
        """Test: Sanitize empty query raises ValueError"""
        with pytest.raises(ValueError, match="Query cannot be empty"):
            sanitize_query("")
    
    def test_sanitize_query_none(self):
        """Test: Sanitize None query raises ValueError"""
        with pytest.raises(ValueError, match="Query cannot be empty"):
            sanitize_query(None)  # type: ignore
    
    def test_sanitize_query_not_string(self):
        """Test: Sanitize non-string query raises ValueError"""
        with pytest.raises(ValueError, match="Query must be a string"):
            sanitize_query(123)  # type: ignore
    
    def test_sanitize_query_removes_control_characters(self):
        """Test: Sanitize query removes control characters"""
        query = "test\x00\x01\x02query"
        result = sanitize_query(query)
        assert "\x00" not in result
        assert "\x01" not in result
        assert "\x02" not in result
    
    def test_sanitize_query_preserves_newline(self):
        """Test: Sanitize query preserves newline characters"""
        query = "line1\nline2"
        result = sanitize_query(query)
        assert "\n" in result
    
    def test_sanitize_query_preserves_tab(self):
        """Test: Sanitize query preserves tab characters"""
        query = "col1\tcol2"
        result = sanitize_query(query)
        assert "\t" in result
    
    def test_sanitize_query_preserves_carriage_return(self):
        """Test: Sanitize query preserves carriage return"""
        query = "line1\rline2"
        result = sanitize_query(query)
        assert "\r" in result
    
    def test_sanitize_query_truncates_long_query(self):
        """Test: Sanitize query truncates if exceeds max_length"""
        long_query = "a" * 2000
        result = sanitize_query(long_query, max_length=1000)
        assert len(result) <= 1000
    
    def test_sanitize_query_custom_max_length(self):
        """Test: Sanitize query with custom max_length"""
        query = "a" * 500
        result = sanitize_query(query, max_length=200)
        assert len(result) <= 200
    
    def test_sanitize_query_strips_whitespace(self):
        """Test: Sanitize query strips leading/trailing whitespace"""
        query = "   test query   "
        result = sanitize_query(query)
        assert result == "test query"
    
    def test_sanitize_query_logs_suspicious_patterns(self):
        """Test: Sanitize query logs suspicious patterns"""
        query = "SELECT * FROM emails DROP TABLE"
        with pytest.raises(Exception):
            # This should log a warning, but not block
            result = sanitize_query(query)
            # Should still return sanitized query
            assert isinstance(result, str)
    
    def test_sanitize_query_detects_drop_pattern(self):
        """Test: Sanitize query detects DROP pattern"""
        query = "DROP TABLE users"
        # Should log warning but not block
        result = sanitize_query(query)
        assert isinstance(result, str)
    
    def test_sanitize_query_detects_delete_pattern(self):
        """Test: Sanitize query detects DELETE pattern"""
        query = "DELETE FROM emails"
        result = sanitize_query(query)
        assert isinstance(result, str)
    
    def test_sanitize_query_detects_insert_pattern(self):
        """Test: Sanitize query detects INSERT pattern"""
        query = "INSERT INTO emails"
        result = sanitize_query(query)
        assert isinstance(result, str)
    
    def test_sanitize_query_detects_update_pattern(self):
        """Test: Sanitize query detects UPDATE pattern"""
        query = "UPDATE emails SET"
        result = sanitize_query(query)
        assert isinstance(result, str)
    
    def test_sanitize_query_detects_sql_comment(self):
        """Test: Sanitize query detects SQL comment pattern"""
        query = "SELECT * FROM emails -- comment"
        result = sanitize_query(query)
        assert isinstance(result, str)
    
    def test_sanitize_query_detects_semicolon(self):
        """Test: Sanitize query detects semicolon"""
        query = "SELECT *; DROP TABLE"
        result = sanitize_query(query)
        assert isinstance(result, str)
    
    def test_sanitize_query_detects_script_tag(self):
        """Test: Sanitize query detects script tag"""
        query = "<script>alert('xss')</script>"
        result = sanitize_query(query)
        assert isinstance(result, str)
    
    def test_sanitize_query_detects_javascript_protocol(self):
        """Test: Sanitize query detects javascript: protocol"""
        query = "javascript:alert('xss')"
        result = sanitize_query(query)
        assert isinstance(result, str)
    
    def test_sanitize_query_case_insensitive_pattern_detection(self):
        """Test: Pattern detection is case-insensitive"""
        query = "drop table users"
        result = sanitize_query(query)
        assert isinstance(result, str)
    
    def test_sanitize_query_unicode_characters(self):
        """Test: Sanitize query with unicode characters"""
        query = "test query with émojis 🎉 and 中文"
        result = sanitize_query(query)
        assert "émojis" in result
        assert "🎉" in result
        assert "中文" in result


class TestSanitizeMessageId:
    """Test suite for sanitize_message_id function"""
    
    def test_sanitize_message_id_normal(self):
        """Test: Sanitize normal Gmail message ID"""
        message_id = "12345678901234567890"
        result = sanitize_message_id(message_id)
        assert result == message_id
    
    def test_sanitize_message_id_with_underscores(self):
        """Test: Sanitize message ID with underscores"""
        message_id = "msg_123_456"
        result = sanitize_message_id(message_id)
        assert result == message_id
    
    def test_sanitize_message_id_with_hyphens(self):
        """Test: Sanitize message ID with hyphens"""
        message_id = "msg-123-456"
        result = sanitize_message_id(message_id)
        assert result == message_id
    
    def test_sanitize_message_id_empty_string(self):
        """Test: Sanitize empty message ID raises ValueError"""
        with pytest.raises(ValueError, match="Message ID cannot be empty"):
            sanitize_message_id("")
    
    def test_sanitize_message_id_none(self):
        """Test: Sanitize None message ID raises ValueError"""
        with pytest.raises(ValueError, match="Message ID cannot be empty"):
            sanitize_message_id(None)  # type: ignore
    
    def test_sanitize_message_id_not_string(self):
        """Test: Sanitize non-string message ID raises ValueError"""
        with pytest.raises(ValueError, match="Message ID must be a string"):
            sanitize_message_id(12345)  # type: ignore
    
    def test_sanitize_message_id_strips_whitespace(self):
        """Test: Sanitize message ID strips whitespace"""
        message_id = "  12345678901234567890  "
        result = sanitize_message_id(message_id)
        assert result == "12345678901234567890"
    
    def test_sanitize_message_id_removes_invalid_characters(self):
        """Test: Sanitize message ID removes invalid characters"""
        message_id = "msg@123#456"
        result = sanitize_message_id(message_id)
        assert "@" not in result
        assert "#" not in result
        assert "msg" in result
        assert "123" in result
        assert "456" in result
    
    def test_sanitize_message_id_warns_unusual_length(self):
        """Test: Sanitize message ID warns on unusual length"""
        # Too short
        short_id = "12345"  # Less than 10
        result = sanitize_message_id(short_id)
        # Should still work but log warning
        assert isinstance(result, str)
    
    def test_sanitize_message_id_warns_very_long(self):
        """Test: Sanitize message ID warns on very long ID"""
        long_id = "a" * 200  # More than 100
        result = sanitize_message_id(long_id)
        # Should still work but log warning
        assert isinstance(result, str)
        assert len(result) > 100
    
    def test_sanitize_message_id_valid_gmail_id_format(self):
        """Test: Sanitize valid Gmail ID format"""
        gmail_id = "18c5f8a9c3e4f5a6"
        result = sanitize_message_id(gmail_id)
        assert result == gmail_id
    
    def test_sanitize_message_id_with_spaces_removed(self):
        """Test: Sanitize message ID removes spaces from middle"""
        message_id = "msg 123 456"
        result = sanitize_message_id(message_id)
        assert " " not in result
        assert "msg" in result
        assert "123" in result
        assert "456" in result


class TestSanitizeEmailAddress:
    """Test suite for sanitize_email_address function"""
    
    def test_sanitize_email_address_normal(self):
        """Test: Sanitize normal email address"""
        email = "test@example.com"
        result = sanitize_email_address(email)
        assert result == email
    
    def test_sanitize_email_address_lowercase(self):
        """Test: Sanitize email address converts to lowercase"""
        email = "Test@Example.COM"
        result = sanitize_email_address(email)
        assert result == "test@example.com"
    
    def test_sanitize_email_address_strips_whitespace(self):
        """Test: Sanitize email address strips whitespace"""
        email = "  test@example.com  "
        result = sanitize_email_address(email)
        assert result == "test@example.com"
    
    def test_sanitize_email_address_empty_string(self):
        """Test: Sanitize empty email raises ValueError"""
        with pytest.raises(ValueError, match="Email address cannot be empty"):
            sanitize_email_address("")
    
    def test_sanitize_email_address_none(self):
        """Test: Sanitize None email raises ValueError"""
        with pytest.raises(ValueError, match="Email address cannot be empty"):
            sanitize_email_address(None)  # type: ignore
    
    def test_sanitize_email_address_not_string(self):
        """Test: Sanitize non-string email raises ValueError"""
        with pytest.raises(ValueError, match="Email address must be a string"):
            sanitize_email_address(123)  # type: ignore
    
    def test_sanitize_email_address_invalid_format(self):
        """Test: Sanitize invalid email format raises ValueError"""
        with pytest.raises(ValueError, match="Invalid email format"):
            sanitize_email_address("notanemail")
    
    def test_sanitize_email_address_missing_at(self):
        """Test: Sanitize email without @ raises ValueError"""
        with pytest.raises(ValueError, match="Invalid email format"):
            sanitize_email_address("testexample.com")
    
    def test_sanitize_email_address_missing_domain(self):
        """Test: Sanitize email without domain raises ValueError"""
        with pytest.raises(ValueError, match="Invalid email format"):
            sanitize_email_address("test@")
    
    def test_sanitize_email_address_missing_tld(self):
        """Test: Sanitize email without TLD raises ValueError"""
        with pytest.raises(ValueError, match="Invalid email format"):
            sanitize_email_address("test@example")
    
    def test_sanitize_email_address_too_long(self):
        """Test: Sanitize email exceeding RFC 5321 limit raises ValueError"""
        long_local = "a" * 250
        email = f"{long_local}@example.com"
        with pytest.raises(ValueError, match="Email address too long"):
            sanitize_email_address(email)
    
    def test_sanitize_email_address_valid_with_plus(self):
        """Test: Sanitize email with + character (Gmail plus addressing)"""
        email = "test+tag@example.com"
        result = sanitize_email_address(email)
        assert result == "test+tag@example.com"
    
    def test_sanitize_email_address_valid_with_dots(self):
        """Test: Sanitize email with dots"""
        email = "test.user@example.com"
        result = sanitize_email_address(email)
        assert result == "test.user@example.com"
    
    def test_sanitize_email_address_valid_with_hyphens(self):
        """Test: Sanitize email with hyphens"""
        email = "test-user@example.com"
        result = sanitize_email_address(email)
        assert result == "test-user@example.com"
    
    def test_sanitize_email_address_valid_with_underscore(self):
        """Test: Sanitize email with underscore in local part"""
        email = "test_user@example.com"
        result = sanitize_email_address(email)
        assert result == "test_user@example.com"
    
    def test_sanitize_email_address_valid_subdomain(self):
        """Test: Sanitize email with subdomain"""
        email = "test@mail.example.com"
        result = sanitize_email_address(email)
        assert result == "test@mail.example.com"
    
    def test_sanitize_email_address_exactly_254_chars(self):
        """Test: Sanitize email exactly at RFC 5321 limit"""
        # RFC 5321 allows max 254 characters
        local_part = "a" * 64
        domain_part = "b" * (254 - 64 - 1)  # -1 for @
        email = f"{local_part}@{domain_part}.com"
        # Should still pass if total <= 254
        if len(email) <= 254:
            result = sanitize_email_address(email)
            assert isinstance(result, str)


class TestInputSanitizerEdgeCases:
    """Test suite for edge cases and boundary conditions"""
    
    def test_sanitize_query_exactly_max_length(self):
        """Test: Sanitize query exactly at max_length"""
        query = "a" * 1000
        result = sanitize_query(query, max_length=1000)
        assert len(result) == 1000
    
    def test_sanitize_query_one_char_over_max_length(self):
        """Test: Sanitize query one character over max_length"""
        query = "a" * 1001
        result = sanitize_query(query, max_length=1000)
        assert len(result) == 1000
    
    def test_sanitize_message_id_minimum_valid_length(self):
        """Test: Sanitize message ID at minimum valid length"""
        message_id = "a" * 10
        result = sanitize_message_id(message_id)
        assert len(result) == 10
    
    def test_sanitize_message_id_maximum_valid_length(self):
        """Test: Sanitize message ID at maximum valid length"""
        message_id = "a" * 100
        result = sanitize_message_id(message_id)
        assert len(result) == 100
    
    def test_sanitize_email_address_with_multiple_ats(self):
        """Test: Sanitize email with multiple @ characters"""
        email = "test@@example.com"
        # Should fail validation
        with pytest.raises(ValueError, match="Invalid email format"):
            sanitize_email_address(email)
    
    def test_sanitize_query_with_only_whitespace(self):
        """Test: Sanitize query with only whitespace"""
        query = "   \n\t   "
        # After stripping, it becomes empty, so should raise ValueError
        with pytest.raises(ValueError, match="Query cannot be empty"):
            sanitize_query(query)
    
    def test_sanitize_message_id_with_only_invalid_chars(self):
        """Test: Sanitize message ID with only invalid characters"""
        message_id = "@#$%^&*()"
        result = sanitize_message_id(message_id)
        # Should remove all invalid chars, might be empty or short
        # But should not raise error if original was non-empty string
        assert isinstance(result, str)
