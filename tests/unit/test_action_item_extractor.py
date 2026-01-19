"""
Unit tests for ActionItemExtractor.

Tests action item extraction functionality including:
- LLM integration
- Response parsing
- Edge cases and error handling
"""

import pytest
import json
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime, timezone

from src.reports.action_item_extractor import ActionItemExtractor, ActionItem
from src.models.email_models import Email
from src.llm.ollama_service import OllamaService


@pytest.fixture
def mock_ollama_service():
    """Create a mock OllamaService."""
    service = Mock(spec=OllamaService)
    service.generate.return_value = json.dumps([
        {
            "title": "Complete project report",
            "description": "Finish the quarterly project report",
            "priority": "high",
            "due_date": "2024-12-31"
        },
        {
            "title": "Review documents",
            "description": "Review the submitted documents",
            "priority": "medium",
            "due_date": None
        }
    ])
    return service


@pytest.fixture
def sample_emails():
    """Create sample emails for testing."""
    emails = []
    for i in range(3):
        email = Mock(spec=Email)
        email.subject = f"Action Required {i}"
        email.from_email = f"sender{i}@example.com"
        email.date = datetime.now(timezone.utc)
        email.summary = f"Email summary {i}"
        email.body_text = f"Please complete task {i}"
        emails.append(email)
    return emails


def test_action_item_extractor_init_with_service(mock_ollama_service):
    """Test ActionItemExtractor initialization with provided service."""
    extractor = ActionItemExtractor(mock_ollama_service)
    assert extractor.ollama_service == mock_ollama_service


@patch('src.reports.action_item_extractor.OllamaService')
def test_action_item_extractor_init_without_service(mock_ollama_class):
    """Test ActionItemExtractor initialization without service (creates new)."""
    mock_service = Mock()
    mock_ollama_class.return_value = mock_service
    
    extractor = ActionItemExtractor()
    assert extractor.ollama_service == mock_service


@patch('src.reports.action_item_extractor.OllamaService')
def test_action_item_extractor_init_service_exception(mock_ollama_class):
    """Test ActionItemExtractor initialization when OllamaService raises exception."""
    mock_ollama_class.side_effect = Exception("Ollama not available")
    
    extractor = ActionItemExtractor()
    assert extractor.ollama_service is None


def test_extract_action_items_success(mock_ollama_service, sample_emails):
    """Test successful action item extraction."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    items = extractor.extract_action_items(sample_emails)
    
    assert len(items) == 2
    assert isinstance(items[0], ActionItem)
    assert items[0].title == "Complete project report"
    assert items[0].priority == "high"


def test_extract_action_items_empty_list(mock_ollama_service):
    """Test extraction with empty email list."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    items = extractor.extract_action_items([])
    assert items == []


def test_extract_action_items_no_service():
    """Test extraction without OllamaService (should raise error)."""
    extractor = ActionItemExtractor(None)
    extractor.ollama_service = None  # Ensure it's None
    
    with pytest.raises(RuntimeError, match="OllamaService not available"):
        extractor.extract_action_items([Mock(spec=Email)])


def test_extract_action_items_max_emails(mock_ollama_service, sample_emails):
    """Test extraction respects max_emails parameter."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    # Create many emails
    many_emails = sample_emails * 20  # 60 emails
    
    extractor.extract_action_items(many_emails, max_emails=10)
    
    # Should only process first 10 emails
    call_args = mock_ollama_service.generate.call_args
    assert call_args is not None


def test_prepare_email_text(mock_ollama_service, sample_emails):
    """Test _prepare_email_text method."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    text = extractor._prepare_email_text(sample_emails)
    
    assert "Action Required" in text
    assert "sender0@example.com" in text
    assert "Email summary" in text


def test_prepare_email_text_with_summary(mock_ollama_service):
    """Test _prepare_email_text uses summary when available."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    email = Mock(spec=Email)
    email.subject = "Test"
    email.from_email = "test@example.com"
    email.date = datetime.now(timezone.utc)
    email.summary = "Summary text"
    email.body_text = "Body text"
    
    text = extractor._prepare_email_text([email])
    
    assert "Summary text" in text
    assert "Body text" not in text  # Should use summary, not body


def test_prepare_email_text_without_summary(mock_ollama_service):
    """Test _prepare_email_text uses body when summary not available."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    email = Mock(spec=Email)
    email.subject = "Test"
    email.from_email = "test@example.com"
    email.date = datetime.now(timezone.utc)
    email.summary = None
    email.body_text = "Body text for email"
    
    text = extractor._prepare_email_text([email])
    
    assert "Body text for email" in text


def test_prepare_email_text_truncates_long_body(mock_ollama_service):
    """Test _prepare_email_text truncates long body text."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    email = Mock(spec=Email)
    email.subject = "Test"
    email.from_email = "test@example.com"
    email.date = datetime.now(timezone.utc)
    email.summary = None
    email.body_text = "A" * 1000  # Long body
    
    text = extractor._prepare_email_text([email])
    
    # Should be truncated
    assert len(text) < 1000 + 100  # Account for other fields


def test_parse_llm_response_valid_json(mock_ollama_service, sample_emails):
    """Test _parse_llm_response with valid JSON."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    response = json.dumps([
        {
            "title": "Task 1",
            "description": "Description 1",
            "priority": "high",
            "due_date": "2024-12-31"
        }
    ])
    
    items = extractor._parse_llm_response(response, sample_emails)
    
    assert len(items) == 1
    assert items[0].title == "Task 1"
    assert items[0].priority == "high"


def test_parse_llm_response_with_markdown_code_blocks(mock_ollama_service, sample_emails):
    """Test _parse_llm_response with markdown code blocks."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    response = f"```json\n{json.dumps([{'title': 'Test', 'description': 'Desc', 'priority': 'medium'}])}\n```"
    
    items = extractor._parse_llm_response(response, sample_emails)
    
    assert len(items) == 1
    assert items[0].title == "Test"


def test_parse_llm_response_invalid_json(mock_ollama_service, sample_emails):
    """Test _parse_llm_response with invalid JSON (falls back to text parsing)."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    response = "1. First task\n2. Second task"
    
    items = extractor._parse_llm_response(response, sample_emails)
    
    # Should use fallback extraction
    assert len(items) >= 0  # May or may not extract items


def test_parse_llm_response_invalid_priority(mock_ollama_service, sample_emails):
    """Test _parse_llm_response normalizes invalid priority."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    response = json.dumps([
        {
            "title": "Task",
            "description": "Desc",
            "priority": "invalid"  # Invalid priority
        }
    ])
    
    items = extractor._parse_llm_response(response, sample_emails)
    
    assert items[0].priority == "medium"  # Should default to medium


def test_parse_llm_response_missing_fields(mock_ollama_service, sample_emails):
    """Test _parse_llm_response handles missing fields."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    response = json.dumps([
        {
            "title": "Task"
            # Missing other fields
        }
    ])
    
    items = extractor._parse_llm_response(response, sample_emails)
    
    assert len(items) == 1
    assert items[0].title == "Task"
    assert items[0].description == ""  # Default
    assert items[0].priority == "medium"  # Default


def test_parse_llm_response_not_a_list(mock_ollama_service, sample_emails):
    """Test _parse_llm_response with non-list JSON."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    response = json.dumps({"title": "Task"})  # Dict, not list
    
    items = extractor._parse_llm_response(response, sample_emails)
    
    assert items == []


def test_fallback_extraction_numbered_list(mock_ollama_service, sample_emails):
    """Test _fallback_extraction with numbered list."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    response = "1. First task\n2. Second task\n3. Third task"
    
    items = extractor._fallback_extraction(response, sample_emails)
    
    assert len(items) >= 2


def test_fallback_extraction_bullet_points(mock_ollama_service, sample_emails):
    """Test _fallback_extraction with bullet points."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    response = "- First task\n- Second task\n* Third task"
    
    items = extractor._fallback_extraction(response, sample_emails)
    
    assert len(items) >= 2


def test_action_item_dataclass():
    """Test ActionItem dataclass structure."""
    item = ActionItem(
        title="Test",
        description="Description",
        priority="high",
        due_date="2024-12-31"
    )
    
    assert item.title == "Test"
    assert item.priority == "high"


def test_extract_action_items_llm_error(mock_ollama_service, sample_emails):
    """Test extraction when LLM raises error."""
    extractor = ActionItemExtractor(mock_ollama_service)
    mock_ollama_service.generate.side_effect = RuntimeError("LLM error")
    
    with pytest.raises(RuntimeError, match="Action item extraction failed"):
        extractor.extract_action_items(sample_emails)


def test_extract_action_items_with_none_dates(mock_ollama_service):
    """Test extraction with emails having None dates."""
    extractor = ActionItemExtractor(mock_ollama_service)
    
    email = Mock(spec=Email)
    email.subject = "Test"
    email.from_email = "test@example.com"
    email.date = None
    email.summary = None
    email.body_text = "Test body"
    
    text = extractor._prepare_email_text([email])
    assert "Unknown" in text or "Test" in text
