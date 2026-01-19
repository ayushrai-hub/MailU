"""
Additional tests for ActionItemExtractor to achieve 100% coverage.

Tests exception handling paths and edge cases.
"""

import pytest
import json
from unittest.mock import Mock, patch
from datetime import datetime, timezone

from src.reports.action_item_extractor import ActionItemExtractor, ActionItem
from src.models.email_models import Email


@pytest.fixture
def mock_ollama_service():
    """Create a mock OllamaService."""
    service = Mock()
    return service


@pytest.fixture
def sample_emails():
    """Sample emails for testing."""
    emails = []
    for i in range(2):
        email = Mock(spec=Email)
        email.subject = f"Email {i}"
        email.from_email = f"sender{i}@example.com"
        email.date = datetime.now(timezone.utc)
        email.summary = None
        email.body_text = f"Task {i}: Do something"
        emails.append(email)
    return emails


def test_extract_action_items_llm_exception(mock_ollama_service, sample_emails):
    """Test extract_action_items handles LLM exceptions."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    mock_ollama_service.generate.side_effect = Exception("LLM error")
    
    with pytest.raises(RuntimeError, match="Action item extraction failed"):
        extractor.extract_action_items(sample_emails)


def test_parse_llm_response_invalid_json_format(mock_ollama_service):
    """Test _parse_llm_response with malformed JSON."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    response = "Not valid JSON at all {"
    source_emails = [Mock(spec=Email)]
    
    items = extractor._parse_llm_response(response, source_emails)
    
    # Should fallback to text parsing
    assert isinstance(items, list)


def test_parse_llm_response_general_exception(mock_ollama_service):
    """Test _parse_llm_response handles general exceptions."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    # Mock json.loads to raise a non-JSONDecodeError exception
    with patch('json.loads', side_effect=ValueError("Unexpected error")):
        response = "test"
        source_emails = [Mock(spec=Email)]
        
        items = extractor._parse_llm_response(response, source_emails)
        
        # Should return empty list on general exception
        assert isinstance(items, list)


def test_parse_llm_response_empty_json_array(mock_ollama_service):
    """Test _parse_llm_response with empty JSON array."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    response = "[]"
    source_emails = [Mock(spec=Email)]
    
    items = extractor._parse_llm_response(response, source_emails)
    
    assert items == []


def test_parse_llm_response_dict_instead_of_list(mock_ollama_service):
    """Test _parse_llm_response with dict instead of list."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    response = '{"title": "Task"}'
    source_emails = [Mock(spec=Email)]
    
    items = extractor._parse_llm_response(response, source_emails)
    
    assert items == []


def test_parse_llm_response_non_dict_item(mock_ollama_service):
    """Test _parse_llm_response with non-dict items in list."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    response = '["string", 123, {"title": "Task", "description": "Desc", "priority": "high"}]'
    source_emails = [Mock(spec=Email)]
    
    items = extractor._parse_llm_response(response, source_emails)
    
    # Should only process dict items
    assert len(items) == 1


def test_fallback_extraction_empty_response(mock_ollama_service):
    """Test _fallback_extraction with empty response."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    items = extractor._fallback_extraction("", [])
    
    assert items == []


def test_fallback_extraction_multiline_description(mock_ollama_service):
    """Test _fallback_extraction with multiline descriptions."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    response = "1. First task\n   Line 2 of description\n   Line 3\n2. Second task"
    source_emails = [Mock(spec=Email)]
    
    items = extractor._fallback_extraction(response, source_emails)
    
    assert len(items) >= 2
    if items:
        assert "Line 2" in items[0].description or "Line 3" in items[0].description


def test_prepare_email_text_empty_attributes(mock_ollama_service):
    """Test _prepare_email_text with emails having None/empty attributes."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    email = Mock(spec=Email)
    email.subject = None
    email.from_email = None
    email.date = None
    email.summary = None
    email.body_text = None
    
    text = extractor._prepare_email_text([email])
    
    assert "Unknown" in text or "---" in text
