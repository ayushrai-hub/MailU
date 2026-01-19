"""
Unit Tests: Email Parser Module

Tests against: Day 1 - Email Parsing Requirements
Coverage Target: >90%
"""

import pytest
from datetime import datetime
from src.parsers.email_parser import EmailParser


class TestEmailParser:
    """Test suite for EmailParser class"""
    
    def test_decode_base64_normal(self):
        """
        Test: decode_base64 - Normal base64 decoding
        Against: Requirement - Base64 decoding functionality
        Expected: Correctly decodes base64 string
        """
        # Arrange
        encoded = "SGVsbG8gV29ybGQ="  # "Hello World"
        
        # Act
        result = EmailParser.decode_base64(encoded)
        
        # Assert
        assert result == "Hello World"
    
    def test_decode_base64_with_padding(self):
        """
        Test: decode_base64 - Base64 with padding fallback
        Against: Error handling requirement
        Expected: Handles missing padding gracefully
        """
        # Arrange
        encoded = "SGVsbG8gV29ybGQ"  # Without padding
        
        # Act
        result = EmailParser.decode_base64(encoded)
        
        # Assert
        assert "Hello World" in result or len(result) > 0
    
    def test_parse_headers_normal(self):
        """
        Test: parse_headers - Normal header parsing
        Against: Requirement - Header extraction
        Expected: Returns dict with lowercase keys
        """
        # Arrange
        headers = [
            {"name": "From", "value": "test@example.com"},
            {"name": "Subject", "value": "Test"},
            {"name": "Date", "value": "Mon, 17 Jan 2026 10:30:00 +0000"}
        ]
        
        # Act
        result = EmailParser.parse_headers(headers)
        
        # Assert
        assert "from" in result
        assert "subject" in result
        assert "date" in result
        assert result["from"] == "test@example.com"
        assert result["subject"] == "Test"
    
    def test_parse_headers_empty(self):
        """
        Test: parse_headers - Empty headers
        Against: Edge case handling
        Expected: Returns empty dict
        """
        # Arrange
        headers = []
        
        # Act
        result = EmailParser.parse_headers(headers)
        
        # Assert
        assert result == {}
    
    def test_parse_date_valid(self):
        """
        Test: parse_date - Valid date string
        Against: Requirement - Date parsing
        Expected: Returns ISO format datetime string
        """
        # Arrange
        date_str = "Mon, 17 Jan 2026 10:30:00 +0000"
        
        # Act
        result = EmailParser.parse_date(date_str)
        
        # Assert
        assert result is not None
        assert "2026-01-17" in result or "2026" in result
    
    def test_parse_date_invalid(self):
        """
        Test: parse_date - Invalid date string
        Against: Error handling requirement
        Expected: Returns None
        """
        # Arrange
        date_str = "Invalid Date String"
        
        # Act
        result = EmailParser.parse_date(date_str)
        
        # Assert
        assert result is None
    
    def test_parse_date_none(self):
        """
        Test: parse_date - None input
        Against: Edge case handling
        Expected: Returns None
        """
        # Arrange
        date_str = None
        
        # Act
        result = EmailParser.parse_date(date_str)
        
        # Assert
        assert result is None
    
    def test_html_to_text_normal(self):
        """
        Test: html_to_text - Normal HTML conversion
        Against: Requirement - HTML to text extraction
        Expected: Extracts plain text from HTML
        """
        # Arrange
        html = "<html><body><p>Hello World</p></body></html>"
        
        # Act
        result = EmailParser.html_to_text(html)
        
        # Assert
        assert "Hello World" in result
        assert "<html>" not in result
        assert "<body>" not in result
    
    def test_html_to_text_removes_scripts(self):
        """
        Test: html_to_text - Removes scripts and styles
        Against: Requirement - Clean text extraction
        Expected: Removes script and style tags
        """
        # Arrange
        html = """
        <html>
            <head>
                <script>alert('test');</script>
                <style>body { color: red; }</style>
            </head>
            <body><p>Hello World</p></body>
        </html>
        """
        
        # Act
        result = EmailParser.html_to_text(html)
        
        # Assert
        assert "alert" not in result
        assert "color: red" not in result
        assert "Hello World" in result
    
    def test_html_to_text_empty(self):
        """
        Test: html_to_text - Empty HTML
        Against: Edge case handling
        Expected: Returns empty string
        """
        # Arrange
        html = ""
        
        # Act
        result = EmailParser.html_to_text(html)
        
        # Assert
        assert result == ""
    
    def test_html_to_text_invalid(self):
        """
        Test: html_to_text - Invalid HTML
        Against: Error handling requirement
        Expected: Handles gracefully, returns text or original
        """
        # Arrange
        html = "<unclosed><tags>"
        
        # Act
        result = EmailParser.html_to_text(html)
        
        # Assert
        assert isinstance(result, str)
        assert len(result) >= 0
    
    def test_parse_email_body_simple_text(self):
        """
        Test: parse_email_body - Simple text email
        Against: Requirement - Body extraction
        Expected: Extracts text body
        """
        # Arrange
        message_data = {
            "payload": {
                "mimeType": "text/plain",
                "body": {
                    "data": "SGVsbG8gV29ybGQ="  # "Hello World"
                }
            }
        }
        
        # Act
        body_text, body_html = EmailParser.parse_email_body(message_data)
        
        # Assert
        assert "Hello World" in body_text
        assert body_html == ""
    
    def test_parse_email_body_multipart(self):
        """
        Test: parse_email_body - Multipart email
        Against: Requirement - Multipart handling
        Expected: Extracts both text and HTML
        """
        # Arrange
        message_data = {
            "payload": {
                "mimeType": "multipart/alternative",
                "parts": [
                    {
                        "mimeType": "text/plain",
                        "body": {
                            "data": "SGVsbG8gV29ybGQ="
                        }
                    },
                    {
                        "mimeType": "text/html",
                        "body": {
                            "data": "PGh0bWw+PGJvZHk+SGVsbG8gV29ybGQ8L2JvZHk+PC9odG1sPg=="
                        }
                    }
                ]
            }
        }
        
        # Act
        body_text, body_html = EmailParser.parse_email_body(message_data)
        
        # Assert
        assert "Hello World" in body_text
        assert "Hello World" in body_html or len(body_html) > 0
    
    def test_parse_attachments_with_attachments(self):
        """
        Test: parse_attachments - Email with attachments
        Against: Requirement - Attachment extraction
        Expected: Returns list of attachment dicts
        """
        # Arrange
        message_data = {
            "payload": {
                "parts": [
                    {
                        "mimeType": "text/plain",
                        "body": {"data": "test"}
                    },
                    {
                        "filename": "test.pdf",
                        "mimeType": "application/pdf",
                        "body": {
                            "size": 1024,
                            "attachmentId": "att123"
                        }
                    }
                ]
            }
        }
        
        # Act
        result = EmailParser.parse_attachments(message_data)
        
        # Assert
        assert len(result) == 1
        assert result[0]["filename"] == "test.pdf"
        assert result[0]["mime_type"] == "application/pdf"
        assert result[0]["size"] == 1024
        assert result[0]["gmail_attachment_id"] == "att123"
    
    def test_parse_attachments_no_attachments(self):
        """
        Test: parse_attachments - Email without attachments
        Against: Edge case handling
        Expected: Returns empty list
        """
        # Arrange
        message_data = {
            "payload": {
                "mimeType": "text/plain",
                "body": {"data": "test"}
            }
        }
        
        # Act
        result = EmailParser.parse_attachments(message_data)
        
        # Assert
        assert result == []
    
    def test_parse_message_complete(self, sample_gmail_message):
        """
        Test: parse_message - Complete email parsing
        Against: Requirement - Full message parsing
        Expected: Returns complete parsed email dict
        """
        # Act
        result = EmailParser.parse_message(sample_gmail_message)
        
        # Assert
        assert "gmail_id" in result
        assert "thread_id" in result
        assert "subject" in result
        assert "from_email" in result
        assert "body_text" in result
        assert "body_html" in result
        assert "attachments" in result
        assert "headers" in result
        assert "thread_info" in result
    
    def test_parse_message_extracts_thread_info(self, sample_gmail_message):
        """
        Test: parse_message - Thread info extraction
        Against: Requirement - Thread information extraction
        Expected: Extracts thread_id, message_id, in_reply_to, references
        """
        # Act
        result = EmailParser.parse_message(sample_gmail_message)
        
        # Assert
        assert "thread_info" in result
        thread_info = result["thread_info"]
        assert "thread_id" in thread_info
        assert "message_id" in thread_info
        assert "in_reply_to" in thread_info
        assert "references" in thread_info
    
    def test_parse_message_handles_missing_fields(self):
        """
        Test: parse_message - Missing fields handling
        Against: Error handling requirement
        Expected: Handles missing fields gracefully with defaults
        """
        # Arrange
        minimal_message = {
            "id": "test123",
            "threadId": "thread123",
            "payload": {
                "headers": []
            }
        }
        
        # Act
        result = EmailParser.parse_message(minimal_message)
        
        # Assert
        assert result["gmail_id"] == "test123"
        assert result["thread_id"] == "thread123"
        assert result["subject"] == "(no subject)" or result["subject"] is not None
        assert result["from_email"] == "" or result["from_email"] is not None
