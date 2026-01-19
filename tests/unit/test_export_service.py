"""
Unit tests for ExportService.

Tests export functionality including:
- Markdown export
- CSV export
- PDF export (optional)
- Edge cases and error handling
"""

import pytest
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timezone

from src.reports.export_service import ExportService
from src.models.email_models import Email
from src.reports.action_item_extractor import ActionItem


@pytest.fixture
def export_service():
    """Create ExportService instance."""
    return ExportService()


@pytest.fixture
def sample_emails():
    """Create sample email objects for testing."""
    emails = []
    for i in range(3):
        email = Mock(spec=Email)
        email.id = i + 1
        email.gmail_id = f"gmail_{i}"
        email.thread_id = f"thread_{i}"
        email.subject = f"Email {i}"
        email.from_name = f"Sender {i}"
        email.from_email = f"sender{i}@example.com"
        email.to_emails = [f"recipient{i}@example.com"]
        email.cc_emails = []
        email.date = datetime.now(timezone.utc)
        email.category = "Test"
        email.category_confidence = 85
        email.read = i % 2 == 0
        email.starred = False
        email.has_attachments = False
        email.gmail_link = f"https://mail.google.com/mail/{i}"
        email.created_at = datetime.now(timezone.utc)
        email.body_text = f"Body text {i}"
        email.summary = f"Summary {i}"
        emails.append(email)
    return emails


def test_export_markdown_bytes(export_service):
    """Test markdown export returns bytes."""
    content = "# Test Report\n\nContent here"
    
    result = export_service.export_markdown(content)
    
    assert isinstance(result, bytes)
    assert b"Test Report" in result


def test_export_markdown_to_file(export_service):
    """Test markdown export to file."""
    content = "# Test Report\n\nContent here"
    
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.md') as f:
        output_path = f.name
    
    try:
        result = export_service.export_markdown(content, output_path)
        
        assert isinstance(result, bytes)
        assert Path(output_path).exists()
        assert b"Test Report" in result
    finally:
        Path(output_path).unlink(missing_ok=True)


def test_export_csv_empty_list(export_service):
    """Test CSV export with empty email list."""
    result = export_service.export_csv([])
    
    assert isinstance(result, bytes)
    assert len(result) == 0 or b"" == result


def test_export_csv_with_emails(export_service, sample_emails):
    """Test CSV export with emails."""
    result = export_service.export_csv(sample_emails)
    
    assert isinstance(result, bytes)
    assert b"sender0@example.com" in result
    assert b"Email 0" in result


def test_export_csv_to_file(export_service, sample_emails):
    """Test CSV export to file."""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as f:
        output_path = f.name
    
    try:
        result = export_service.export_csv(sample_emails, output_path)
        
        assert isinstance(result, bytes)
        assert Path(output_path).exists()
        assert b"sender0@example.com" in result
    finally:
        Path(output_path).unlink(missing_ok=True)


def test_export_csv_with_body(export_service, sample_emails):
    """Test CSV export including body text."""
    result = export_service.export_csv(sample_emails, include_body=True)
    
    assert isinstance(result, bytes)
    assert b"Body text" in result
    assert b"Summary" in result


def test_export_csv_without_body(export_service, sample_emails):
    """Test CSV export without body text."""
    result = export_service.export_csv(sample_emails, include_body=False)
    
    assert isinstance(result, bytes)
    # Body columns should not be present or empty


def test_export_csv_none_fields(export_service):
    """Test CSV export handles None fields."""
    email = Mock(spec=Email)
    email.id = 1
    email.gmail_id = "test"
    email.thread_id = None
    email.subject = None
    email.from_name = None
    email.from_email = "test@example.com"
    email.to_emails = None
    email.cc_emails = None
    email.date = None
    email.category = None
    email.category_confidence = None
    email.read = False
    email.starred = False
    email.has_attachments = False
    email.gmail_link = None
    email.created_at = None
    email.body_text = None
    email.summary = None
    
    result = export_service.export_csv([email])
    
    assert isinstance(result, bytes)
    assert b"test@example.com" in result


def test_export_pdf_with_weasyprint(export_service):
    """Test PDF export using weasyprint."""
    # Mock the dynamic imports inside the method
    with patch('builtins.__import__') as mock_import:
        # First import (markdown_pdf) should fail, second (weasyprint) should succeed
        def import_side_effect(name, *args, **kwargs):
            if name == 'markdown_pdf':
                raise ImportError("No module named 'markdown_pdf'")
            elif name == 'weasyprint':
                weasyprint_module = Mock()
                HTML_class = Mock()
                html_instance = Mock()
                html_instance.write_pdf.return_value = b"PDF content"
                HTML_class.return_value = html_instance
                weasyprint_module.HTML = HTML_class
                return weasyprint_module
            elif name == 'markdown':
                markdown_module = Mock()
                md_class = Mock()
                md_instance = Mock()
                md_instance.convert.return_value = "<html>Test</html>"
                md_class.return_value = md_instance
                markdown_module.Markdown = md_class
                return markdown_module
            return __import__(name, *args, **kwargs)
        
        mock_import.side_effect = import_side_effect
        result = export_service.export_pdf("# Test")
        
        assert result == b"PDF content"


def test_export_pdf_with_markdown_pdf(export_service):
    """Test PDF export using markdown-pdf."""
    import sys
    from unittest.mock import MagicMock
    
    # Create mock modules
    markdown_module = MagicMock()
    md_class = MagicMock()
    md_instance = MagicMock()
    md_instance.convert.return_value = "<html>Test</html>"
    md_class.return_value = md_instance
    markdown_module.Markdown = md_class
    
    markdown_pdf_module = MagicMock()
    pdf_generator = MagicMock()
    pdf_generator.generate.return_value = b"PDF content"
    markdown_pdf_module.MarkdownPdf.return_value = pdf_generator
    
    # Mock sys.modules for the imports
    with patch.dict('sys.modules', {
        'markdown': markdown_module,
        'markdown_pdf': markdown_pdf_module
    }):
        # Test without output_path
        result = export_service.export_pdf("# Test")
        assert result == b"PDF content"
        
        # Test with output_path (to cover lines 162-165)
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as f:
            output_path = f.name
        
        try:
            result = export_service.export_pdf("# Test", output_path)
            assert result == b"PDF content"
            assert Path(output_path).exists()
        finally:
            Path(output_path).unlink(missing_ok=True)


def test_export_pdf_not_available(export_service):
    """Test PDF export when libraries not available."""
    # Mock ImportError for both libraries
    with patch.dict('sys.modules', {'weasyprint': None, 'markdown_pdf': None}):
        result = export_service.export_pdf("# Test")
        
        assert result is None


def test_export_pdf_to_file(export_service):
    """Test PDF export to file."""
    with patch('builtins.__import__') as mock_import:
        def import_side_effect(name, *args, **kwargs):
            if name == 'markdown_pdf':
                raise ImportError("No module named 'markdown_pdf'")
            elif name == 'weasyprint':
                weasyprint_module = Mock()
                HTML_class = Mock()
                html_instance = Mock()
                html_instance.write_pdf.return_value = b"PDF content"
                HTML_class.return_value = html_instance
                weasyprint_module.HTML = HTML_class
                return weasyprint_module
            elif name == 'markdown':
                markdown_module = Mock()
                md_class = Mock()
                md_instance = Mock()
                md_instance.convert.return_value = "<html>Test</html>"
                md_class.return_value = md_instance
                markdown_module.Markdown = md_class
                return markdown_module
            return __import__(name, *args, **kwargs)
        
        mock_import.side_effect = import_side_effect
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as f:
            output_path = f.name
        
        try:
            result = export_service.export_pdf("# Test", output_path)
            
            assert result == b"PDF content"
            assert Path(output_path).exists()
        finally:
            Path(output_path).unlink(missing_ok=True)


def test_export_action_items_csv(export_service):
    """Test action items CSV export."""
    action_items = [
        ActionItem(
            title="Task 1",
            description="Description 1",
            priority="high",
            due_date="2024-12-31"
        ),
        ActionItem(
            title="Task 2",
            description="Description 2",
            priority="medium",
            due_date=None
        )
    ]
    
    result = export_service.export_action_items_csv(action_items)
    
    assert isinstance(result, bytes)
    assert b"Task 1" in result
    assert b"high" in result


def test_export_action_items_csv_to_file(export_service):
    """Test action items CSV export to file."""
    action_items = [
        ActionItem(
            title="Task 1",
            description="Desc",
            priority="high",
            source_email=Mock(spec=Email, subject="Email Subject", from_email="test@example.com")
        )
    ]
    
    with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as f:
        output_path = f.name
    
    try:
        result = export_service.export_action_items_csv(action_items, output_path)
        
        assert isinstance(result, bytes)
        assert Path(output_path).exists()
    finally:
        Path(output_path).unlink(missing_ok=True)


def test_export_action_items_csv_none_fields(export_service):
    """Test action items CSV export with None fields."""
    action_item = ActionItem(
        title="Task",
        description="Desc",
        priority="medium",
        due_date=None,
        source_email=None
    )
    
    result = export_service.export_action_items_csv([action_item])
    
    assert isinstance(result, bytes)
    assert b"Task" in result
