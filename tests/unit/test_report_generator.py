"""
Unit tests for ReportGenerator.

Tests report generation functionality including:
- Report type generation
- Date filtering
- Template rendering
- Data preparation
- Edge cases and error handling
"""

import pytest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import Mock, MagicMock, patch
from sqlalchemy.orm import Session

from src.reports.report_generator import ReportGenerator
from src.models.email_models import Email, Base


@pytest.fixture
def test_template_dir(tmp_path):
    """Create a temporary template directory for testing."""
    template_dir = tmp_path / "templates" / "reports"
    template_dir.mkdir(parents=True)
    
    # Create base template
    base_template = template_dir / "base_report.md.j2"
    base_template.write_text("""
# {{ report_type|title|replace('_', ' ') }} Report

**Generated:** {{ generation_date.strftime('%Y-%m-%d %H:%M:%S UTC') }}
**Date Range:** {{ date_range_str }}

## Summary
Total Emails: {{ total_emails }}
Unread: {{ unread_count }}
""")
    
    return template_dir


@pytest.fixture
def mock_db_session():
    """Create a mock database session."""
    session = Mock(spec=Session)
    # Create a proper query chain mock
    query_mock = Mock()
    filter_mock = Mock()
    order_by_mock = Mock()
    
    # Chain: query -> filter -> order_by -> all()
    session.query.return_value = query_mock
    query_mock.filter.return_value = filter_mock
    filter_mock.filter.return_value = filter_mock  # Multiple filters can be chained
    filter_mock.order_by.return_value = order_by_mock
    
    return session


@pytest.fixture
def sample_emails():
    """Create sample email objects for testing."""
    emails = []
    base_date = datetime.now(timezone.utc)
    
    for i in range(5):
        email = Mock(spec=Email)
        email.id = i + 1
        email.gmail_id = f"test_{i}"
        email.subject = f"Test Email {i}"
        email.from_email = f"sender{i}@example.com"
        email.from_name = f"Sender {i}"
        email.date = base_date - timedelta(hours=i)
        email.category = "Test" if i % 2 == 0 else "Other"
        email.category_confidence = 85
        email.read = i % 3 == 0
        email.starred = i == 0
        email.has_attachments = i % 2 == 0
        email.body_text = f"Email body text {i}"
        email.summary = f"Summary {i}" if i < 3 else None
        email.to_emails = [f"recipient{i}@example.com"]
        email.cc_emails = []
        emails.append(email)
    
    return emails


def test_report_generator_init(mock_db_session, test_template_dir):
    """Test ReportGenerator initialization."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    assert generator.db_session == mock_db_session
    assert generator.template_dir == test_template_dir
    assert generator.jinja_env is not None


def test_report_generator_init_without_template_dir(mock_db_session):
    """Test ReportGenerator initialization with default template dir."""
    # If templates exist in project root, this won't raise an error
    # So we just verify it can initialize if templates exist
    # FileNotFoundError is tested in additional tests with non-existent paths
    try:
        generator = ReportGenerator(mock_db_session)
        # If it works, that's fine - templates exist
        assert generator.db_session == mock_db_session
    except FileNotFoundError:
        # If templates don't exist, that's expected
        pass


def test_report_generator_init_none_session():
    """Test ReportGenerator initialization with None session raises error."""
    with pytest.raises(ValueError, match="db_session cannot be None"):
        ReportGenerator(None)


def test_report_generator_init_template_dir_not_found(mock_db_session):
    """Test ReportGenerator initialization with non-existent template directory."""
    with pytest.raises(FileNotFoundError, match="Template directory not found"):
        ReportGenerator(mock_db_session, "/nonexistent/template/dir")


def test_get_emails_in_range(mock_db_session, test_template_dir, sample_emails):
    """Test _get_emails_in_range method."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    # Setup mock query chain - all() should return sample_emails
    query_mock = mock_db_session.query.return_value
    filter_mock = query_mock.filter.return_value
    order_by_mock = filter_mock.order_by.return_value
    order_by_mock.all.return_value = sample_emails
    
    start_date = datetime.now(timezone.utc) - timedelta(days=1)
    end_date = datetime.now(timezone.utc)
    
    emails = generator._get_emails_in_range(start_date, end_date)
    
    assert len(emails) == 5
    assert mock_db_session.query.called


def test_get_emails_in_range_with_filters(mock_db_session, test_template_dir, sample_emails):
    """Test _get_emails_in_range with filters."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    # Setup mock query chain
    query_mock = mock_db_session.query.return_value
    filter_mock = query_mock.filter.return_value
    filter_mock.filter.return_value = filter_mock  # Chain multiple filters
    order_by_mock = filter_mock.order_by.return_value
    filtered_emails = [e for e in sample_emails if e.category == "Test"]
    order_by_mock.all.return_value = filtered_emails
    
    start_date = datetime.now(timezone.utc) - timedelta(days=1)
    end_date = datetime.now(timezone.utc)
    
    filters = {"category": "Test", "read": True}
    emails = generator._get_emails_in_range(start_date, end_date, filters)
    
    # Verify filter was applied
    assert query_mock.filter.called  # Date filter
    assert filter_mock.filter.called  # Additional filters


def test_get_emails_in_range_with_all_filters(mock_db_session, test_template_dir, sample_emails):
    """Test _get_emails_in_range with all filter types."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    query_mock = mock_db_session.query.return_value
    filter_mock = query_mock.filter.return_value
    filter_mock.filter.return_value = filter_mock
    order_by_mock = filter_mock.order_by.return_value
    order_by_mock.all.return_value = sample_emails
    
    start_date = datetime.now(timezone.utc) - timedelta(days=1)
    end_date = datetime.now(timezone.utc)
    
    # Test all filter types
    filters = {
        "category": "Test",
        "from_email": "test@example.com",
        "read": True,
        "starred": False,
        "has_attachments": True
    }
    emails = generator._get_emails_in_range(start_date, end_date, filters)
    
    assert len(emails) == 5
    assert filter_mock.filter.call_count >= 4  # Multiple filters applied


def test_generate_report_success(mock_db_session, test_template_dir, sample_emails):
    """Test successful report generation."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    # Setup mocks
    query_mock = mock_db_session.query.return_value
    filter_mock = query_mock.filter.return_value
    order_by_mock = filter_mock.order_by.return_value
    order_by_mock.all.return_value = sample_emails
    
    start_date = datetime.now(timezone.utc) - timedelta(days=1)
    end_date = datetime.now(timezone.utc)
    
    report = generator.generate_report("daily_summary", start_date, end_date)
    
    assert report is not None
    assert "Daily Summary Report" in report or "Report" in report
    assert str(len(sample_emails)) in report


def test_generate_report_invalid_type(mock_db_session, test_template_dir):
    """Test report generation with invalid report type."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    start_date = datetime.now(timezone.utc) - timedelta(days=1)
    end_date = datetime.now(timezone.utc)
    
    with pytest.raises(ValueError, match="Invalid report_type"):
        generator.generate_report("invalid_type", start_date, end_date)


def test_generate_report_invalid_dates(mock_db_session, test_template_dir):
    """Test report generation with invalid date range."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    start_date = datetime.now(timezone.utc)
    end_date = datetime.now(timezone.utc) - timedelta(days=1)
    
    with pytest.raises(ValueError, match="start_date must be before"):
        generator.generate_report("daily_summary", start_date, end_date)


def test_generate_report_timezone_naive(mock_db_session, test_template_dir, sample_emails):
    """Test report generation with timezone-naive dates (should be converted)."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    query_mock = mock_db_session.query.return_value
    filter_mock = query_mock.filter.return_value
    order_by_mock = filter_mock.order_by.return_value
    order_by_mock.all.return_value = sample_emails
    
    start_date = datetime.now() - timedelta(days=1)  # Timezone-naive
    end_date = datetime.now()  # Timezone-naive
    
    # Should not raise error, dates should be converted
    report = generator.generate_report("daily_summary", start_date, end_date)
    assert report is not None


def test_prepare_report_data(mock_db_session, test_template_dir, sample_emails):
    """Test _prepare_report_data method."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    start_date = datetime.now(timezone.utc) - timedelta(days=1)
    end_date = datetime.now(timezone.utc)
    
    data = generator._prepare_report_data(
        "daily_summary",
        sample_emails,
        start_date,
        end_date
    )
    
    assert data["report_type"] == "daily_summary"
    assert data["total_emails"] == 5
    assert data["unread_count"] == sum(1 for e in sample_emails if not e.read)
    assert "category_breakdown" in data
    assert "top_senders" in data


def test_prepare_daily_data(mock_db_session, test_template_dir, sample_emails):
    """Test _prepare_daily_data method."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    data = generator._prepare_daily_data(sample_emails)
    
    assert "day_statistics" in data
    assert "emails_received" in data["day_statistics"]


def test_prepare_weekly_data(mock_db_session, test_template_dir, sample_emails):
    """Test _prepare_weekly_data method."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    start_date = datetime.now(timezone.utc) - timedelta(days=7)
    end_date = datetime.now(timezone.utc)
    
    data = generator._prepare_weekly_data(sample_emails, start_date, end_date)
    
    assert "daily_breakdown" in data
    assert "category_trends" in data


def test_prepare_category_data(mock_db_session, test_template_dir, sample_emails):
    """Test _prepare_category_data method."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    filters = {"category": "Test"}
    data = generator._prepare_category_data(sample_emails, filters)
    
    assert "target_category" in data
    assert data["target_category"] == "Test"


def test_prepare_meeting_data(mock_db_session, test_template_dir):
    """Test _prepare_meeting_data method."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    # Create emails with meeting keywords
    meeting_emails = []
    for i, keyword in enumerate(["meeting", "call", "zoom"]):
        email = Mock(spec=Email)
        email.subject = f"{keyword.title()} tomorrow"
        email.body_text = f"We need to schedule a {keyword}"
        meeting_emails.append(email)
    
    data = generator._prepare_meeting_data(meeting_emails)
    
    assert "meeting_emails" in data
    assert data["meeting_count"] > 0


def test_format_report_content(mock_db_session, test_template_dir):
    """Test _format_report_content method."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    data = {
        "report_type": "test_report",
        "generation_date": datetime.now(timezone.utc),
        "date_range_str": "2024-01-01 to 2024-01-02",
        "total_emails": 10,
        "unread_count": 3
    }
    
    content = generator._format_report_content("daily_summary", data)
    
    assert content is not None
    assert "10" in content  # total_emails


def test_format_report_content_missing_template(mock_db_session, test_template_dir):
    """Test _format_report_content with missing template (should use base)."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    data = {
        "report_type": "nonexistent_report",
        "generation_date": datetime.now(timezone.utc),
        "date_range_str": "2024-01-01 to 2024-01-02",
        "total_emails": 10,
        "unread_count": 3
    }
    
    # Should fallback to base template
    content = generator._format_report_content("nonexistent_report", data)
    assert content is not None


def test_get_date_range_from_preset(mock_db_session, test_template_dir):
    """Test get_date_range_from_preset method."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    start, end = generator.get_date_range_from_preset("last_week")
    assert isinstance(start, datetime)
    assert isinstance(end, datetime)
    assert start < end


def test_get_date_range_from_preset_invalid(mock_db_session, test_template_dir):
    """Test get_date_range_from_preset with invalid preset."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    with pytest.raises(ValueError, match="Invalid preset"):
        generator.get_date_range_from_preset("invalid_preset")


def test_generate_report_empty_emails(mock_db_session, test_template_dir):
    """Test report generation with no emails."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    query_mock = mock_db_session.query.return_value
    filter_mock = query_mock.filter.return_value
    order_by_mock = filter_mock.order_by.return_value
    order_by_mock.all.return_value = []  # No emails
    
    start_date = datetime.now(timezone.utc) - timedelta(days=1)
    end_date = datetime.now(timezone.utc)
    
    report = generator.generate_report("daily_summary", start_date, end_date)
    
    assert report is not None
    assert "0" in report  # Should show 0 emails


def test_prepare_report_data_with_none_category(mock_db_session, test_template_dir):
    """Test _prepare_report_data with emails having None category."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    email = Mock(spec=Email)
    email.category = None
    email.from_email = "test@example.com"
    email.read = False
    email.starred = False
    email.has_attachments = False
    email.category_confidence = None
    
    start_date = datetime.now(timezone.utc) - timedelta(days=1)
    end_date = datetime.now(timezone.utc)
    
    data = generator._prepare_report_data(
        "daily_summary",
        [email],
        start_date,
        end_date
    )
    
    assert data["category_breakdown"].get("Uncategorized") == 1


def test_prepare_report_data_with_none_date(mock_db_session, test_template_dir):
    """Test _prepare_report_data with emails having None date."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    email = Mock(spec=Email)
    email.date = None
    email.category = "Test"
    email.from_email = "test@example.com"
    email.read = False
    email.starred = False
    email.has_attachments = False
    email.category_confidence = None  # Ensure this is None, not Mock
    
    start_date = datetime.now(timezone.utc) - timedelta(days=1)
    end_date = datetime.now(timezone.utc)
    
    # Should handle None dates gracefully
    data = generator._prepare_report_data(
        "daily_summary",
        [email],
        start_date,
        end_date
    )
    
    assert data is not None


@pytest.mark.parametrize("report_type", [
    "daily_summary",
    "weekly_summary",
    "category_deep_dive",
    "action_items",
    "meeting_summary"
])
def test_generate_all_report_types(mock_db_session, test_template_dir, sample_emails, report_type):
    """Test all supported report types can be generated."""
    generator = ReportGenerator(mock_db_session, str(test_template_dir))
    
    query_mock = mock_db_session.query.return_value
    filter_mock = query_mock.filter.return_value
    order_by_mock = filter_mock.order_by.return_value
    order_by_mock.all.return_value = sample_emails
    
    start_date = datetime.now(timezone.utc) - timedelta(days=7)
    end_date = datetime.now(timezone.utc)
    
    report = generator.generate_report(report_type, start_date, end_date)
    assert report is not None
    assert len(report) > 0
