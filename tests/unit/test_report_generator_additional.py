"""
Additional tests for ReportGenerator to achieve 100% coverage.

Tests exception handling paths and edge cases not covered in main test file.
"""

import pytest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import Mock, patch
from jinja2 import TemplateNotFound

from src.reports.report_generator import ReportGenerator
from src.models.email_models import Email


@pytest.fixture
def test_template_dir(tmp_path):
    """Create a temporary template directory for testing."""
    template_dir = tmp_path / "templates" / "reports"
    template_dir.mkdir(parents=True)
    
    base_template = template_dir / "base_report.md.j2"
    base_template.write_text("Base: {{ total_emails }}")
    
    return template_dir


@pytest.fixture
def mock_db_session():
    """Create a mock database session."""
    session = Mock()
    query_mock = Mock()
    filter_mock = Mock()
    order_by_mock = Mock()
    
    session.query.return_value = query_mock
    query_mock.filter.return_value = filter_mock
    filter_mock.filter.return_value = filter_mock
    filter_mock.order_by.return_value = order_by_mock
    
    return session


def test_get_emails_in_range_query_exception(mock_db_session, test_template_dir):
    """Test _get_emails_in_range handles query exceptions."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    # Make query raise exception
    mock_db_session.query.side_effect = Exception("Database error")
    
    start_date = datetime.now(timezone.utc) - timedelta(days=1)
    end_date = datetime.now(timezone.utc)
    
    with pytest.raises(Exception):
        generator._get_emails_in_range(start_date, end_date)


def test_generate_report_template_not_found_error(mock_db_session, test_template_dir):
    """Test generate_report handles TemplateNotFound."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    query_mock = mock_db_session.query.return_value
    filter_mock = query_mock.filter.return_value
    order_by_mock = filter_mock.order_by.return_value
    order_by_mock.all.return_value = []
    
    # Remove base template to force error
    (test_template_dir / "base_report.md.j2").unlink()
    
    start_date = datetime.now(timezone.utc) - timedelta(days=1)
    end_date = datetime.now(timezone.utc)
    
    with pytest.raises(RuntimeError, match="Template not found"):
        generator.generate_report("daily_summary", start_date, end_date)


def test_generate_report_template_render_error(mock_db_session, test_template_dir):
    """Test generate_report handles template rendering errors."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    # Create template with invalid syntax
    base_template = test_template_dir / "base_report.md.j2"
    base_template.write_text("{{ invalid.syntax.error }}")
    
    query_mock = mock_db_session.query.return_value
    filter_mock = query_mock.filter.return_value
    order_by_mock = filter_mock.order_by.return_value
    order_by_mock.all.return_value = []
    
    start_date = datetime.now(timezone.utc) - timedelta(days=1)
    end_date = datetime.now(timezone.utc)
    
    with pytest.raises(RuntimeError, match="Failed to render report template"):
        generator.generate_report("daily_summary", start_date, end_date)


def test_generate_report_runtime_error(mock_db_session, test_template_dir):
    """Test generate_report handles general runtime errors."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    # Make _get_emails_in_range raise exception
    with patch.object(generator, '_get_emails_in_range', side_effect=Exception("Test error")):
        start_date = datetime.now(timezone.utc) - timedelta(days=1)
        end_date = datetime.now(timezone.utc)
        
        with pytest.raises(RuntimeError, match="Report generation failed"):
            generator.generate_report("daily_summary", start_date, end_date)


def test_prepare_weekly_data_empty_emails(mock_db_session, test_template_dir):
    """Test _prepare_weekly_data with empty email list."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    start_date = datetime.now(timezone.utc) - timedelta(days=7)
    end_date = datetime.now(timezone.utc)
    
    data = generator._prepare_weekly_data([], start_date, end_date)
    
    assert "daily_breakdown" in data
    assert "category_trends" in data
    assert data["daily_breakdown"] == {}
    assert data["category_trends"] == {}


def test_prepare_category_data_no_category(mock_db_session, test_template_dir):
    """Test _prepare_category_data without category filter."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    # Create emails with numeric category_confidence
    emails = []
    for i in range(2):
        email = Mock(spec=Email)
        email.category = "Test"
        email.category_confidence = 80  # Numeric value
        emails.append(email)
    
    data = generator._prepare_category_data(emails, None)
    
    assert "target_category" in data
    assert data["target_category"] is None


def test_prepare_category_data_empty_emails(mock_db_session, test_template_dir):
    """Test _prepare_category_data with empty emails."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    data = generator._prepare_category_data([], {"category": "Test"})
    
    assert "category_emails" in data
    assert data["category_insights"]["avg_confidence"] == 0


def test_prepare_meeting_data_no_keywords(mock_db_session, test_template_dir):
    """Test _prepare_meeting_data with emails without meeting keywords."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    email = Mock(spec=Email)
    email.subject = "Regular email"
    email.body_text = "Just a normal message"
    
    data = generator._prepare_meeting_data([email])
    
    assert "meeting_emails" in data
    assert data["meeting_count"] == 0


def test_format_report_content_template_not_found(mock_db_session, test_template_dir):
    """Test _format_report_content when template not found."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    # Remove base template
    (test_template_dir / "base_report.md.j2").unlink()
    
    data = {"total_emails": 10}
    
    with pytest.raises(RuntimeError):
        generator._format_report_content("nonexistent_type", data)


@pytest.fixture
def sample_emails():
    """Sample emails for testing."""
    emails = []
    base_date = datetime.now(timezone.utc)
    
    for i in range(3):
        email = Mock(spec=Email)
        email.id = i + 1
        email.date = base_date - timedelta(hours=i)
        email.category = "Test"
        email.category_confidence = 85  # Ensure numeric value
        emails.append(email)
    
    return emails
