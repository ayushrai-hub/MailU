"""
Additional tests for ExportService to achieve 100% coverage.

Tests exception handling paths and edge cases.
"""

import pytest
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

from src.reports.export_service import ExportService
from src.models.email_models import Email
from src.reports.action_item_extractor import ActionItem


@pytest.fixture
def export_service():
    """Create ExportService instance."""
    return ExportService()


@pytest.fixture
def sample_emails():
    """Sample emails for testing."""
    emails = []
    for i in range(2):
        email = Mock(spec=Email)
        email.id = i + 1
        email.gmail_id = f"gmail_{i}"
        email.date = None
        emails.append(email)
    return emails


def test_export_markdown_file_error(export_service):
    """Test export_markdown handles file write errors."""
    # Use invalid path that can't be created
    with patch('pathlib.Path.write_bytes', side_effect=PermissionError("Permission denied")):
        with pytest.raises(RuntimeError, match="Markdown export failed"):
            export_service.export_markdown("# Test", "/invalid/path/file.md")


def test_export_csv_file_error(export_service, sample_emails):
    """Test export_csv handles file write errors."""
    with patch('pathlib.Path.write_bytes', side_effect=PermissionError("Permission denied")):
        with pytest.raises(RuntimeError, match="CSV export failed"):
            export_service.export_csv(sample_emails, "/invalid/path/file.csv")


def test_export_csv_exception(export_service):
    """Test export_csv handles pandas/dataframe errors."""
    # Make pandas DataFrame raise exception
    with patch('pandas.DataFrame', side_effect=Exception("DataFrame error")):
        email = Mock(spec=Email)
        email.id = 1
        
        with pytest.raises(RuntimeError, match="CSV export failed"):
            export_service.export_csv([email])


def test_export_pdf_exception_handling(export_service):
    """Test export_pdf handles exceptions during PDF generation."""
    with patch('builtins.__import__') as mock_import:
        def import_side_effect(name, *args, **kwargs):
            if name == 'markdown_pdf':
                raise ImportError()
            elif name == 'weasyprint':
                weasyprint_module = Mock()
                HTML_class = Mock()
                html_instance = Mock()
                html_instance.write_pdf.side_effect = Exception("PDF generation failed")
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
        
        # Should return None on exception, not raise
        result = export_service.export_pdf("# Test")
        assert result is None


def test_export_action_items_csv_file_error(export_service):
    """Test export_action_items_csv handles file write errors."""
    action_items = [
        ActionItem(title="Task", description="Desc", priority="high")
    ]
    
    with patch('pathlib.Path.write_bytes', side_effect=PermissionError("Permission denied")):
        with pytest.raises(RuntimeError, match="Action items CSV export failed"):
            export_service.export_action_items_csv(action_items, "/invalid/path/file.csv")


def test_export_action_items_csv_exception(export_service):
    """Test export_action_items_csv handles pandas errors."""
    action_items = [ActionItem(title="Task", description="Desc", priority="high")]
    
    with patch('pandas.DataFrame', side_effect=Exception("DataFrame error")):
        with pytest.raises(RuntimeError, match="Action items CSV export failed"):
            export_service.export_action_items_csv(action_items)
