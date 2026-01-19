"""
Comprehensive test suite for src/utils/data_quality_report.py.

Tests data quality report generation with error handling, input validation, and edge cases.
"""

import pytest
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

from src.utils.data_quality_report import DataQualityReport


class TestDataQualityReportInitialization:
    """Test suite for DataQualityReport initialization."""
    
    def test_data_quality_report_init_default(self):
        """Test DataQualityReport initializes with default database URL."""
        report = DataQualityReport()
        assert report.validator is not None
        assert report.database_url == "sqlite:///./mailu.db"
    
    def test_data_quality_report_init_custom_url(self):
        """Test DataQualityReport initializes with custom database URL."""
        custom_url = "sqlite:///./custom.db"
        report = DataQualityReport(database_url=custom_url)
        assert report.database_url == custom_url


class TestGenerateReport:
    """Test suite for generate_report method."""
    
    @pytest.fixture
    def report(self):
        """Create DataQualityReport instance."""
        return DataQualityReport()
    
    @pytest.fixture
    def mock_stats(self):
        """Create mock validation statistics."""
        return {
            'total_emails': 100,
            'valid_count': 95,
            'invalid_count': 5,
            'invalid_emails': {},  # Dict mapping email_id to errors, not a count
            'success_rate': 95.0,
            'error_breakdown': {
                'Missing gmail_id': 2,
                'Invalid from_email format': 3
            },
            'missing_fields': {
                'body_text': 1,
                'subject': 0
            }
        }
    
    def test_generate_report_basic(self, report, mock_stats):
        """Test basic report generation."""
        with patch.object(report.validator, 'validate_all_emails', return_value=mock_stats):
            result = report.generate_report()
            assert isinstance(result, str)
            assert "# Data Quality Report" in result
            assert "Total Emails" in result
            assert "100" in result
    
    def test_generate_report_with_output_file(self, report, mock_stats):
        """Test report generation with output file."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.md') as tmp_file:
            tmp_path = tmp_file.name
        
        try:
            with patch.object(report.validator, 'validate_all_emails', return_value=mock_stats):
                result = report.generate_report(output_file=tmp_path)
                assert isinstance(result, str)
                # Verify file was created
                assert Path(tmp_path).exists()
                # Verify file content
                file_content = Path(tmp_path).read_text()
                assert "# Data Quality Report" in file_content
        finally:
            if Path(tmp_path).exists():
                Path(tmp_path).unlink()
    
    def test_generate_report_excellent_success_rate(self, report):
        """Test report with excellent success rate (>= 99%)."""
        stats = {
            'total_emails': 100,
            'valid_count': 99,
            'invalid_count': 1,
            'invalid_emails': {},
            'success_rate': 99.0,
            'error_breakdown': {},
            'missing_fields': {}
        }
        with patch.object(report.validator, 'validate_all_emails', return_value=stats):
            result = report.generate_report()
            assert "✅" in result
            assert "Excellent" in result
    
    def test_generate_report_good_success_rate(self, report):
        """Test report with good success rate (95-99%)."""
        stats = {
            'total_emails': 100,
            'valid_count': 96,
            'invalid_count': 4,
            'invalid_emails': {},
            'success_rate': 96.0,
            'error_breakdown': {},
            'missing_fields': {}
        }
        with patch.object(report.validator, 'validate_all_emails', return_value=stats):
            result = report.generate_report()
            assert "⚠️" in result
            assert "Good" in result
    
    def test_generate_report_acceptable_success_rate(self, report):
        """Test report with acceptable success rate (90-95%)."""
        stats = {
            'total_emails': 100,
            'valid_count': 92,
            'invalid_count': 8,
            'invalid_emails': {},
            'success_rate': 92.0,
            'error_breakdown': {},
            'missing_fields': {}
        }
        with patch.object(report.validator, 'validate_all_emails', return_value=stats):
            result = report.generate_report()
            assert "⚠️" in result
            assert "Acceptable" in result
    
    def test_generate_report_needs_improvement(self, report):
        """Test report with needs improvement success rate (< 90%)."""
        stats = {
            'total_emails': 100,
            'valid_count': 85,
            'invalid_count': 15,
            'invalid_emails': {},
            'success_rate': 85.0,
            'error_breakdown': {},
            'missing_fields': {}
        }
        with patch.object(report.validator, 'validate_all_emails', return_value=stats):
            result = report.generate_report()
            assert "❌" in result
            assert "Needs Improvement" in result
    
    def test_generate_report_with_error_breakdown(self, report, mock_stats):
        """Test report includes error breakdown."""
        with patch.object(report.validator, 'validate_all_emails', return_value=mock_stats):
            result = report.generate_report()
            assert "Error Breakdown" in result
            assert "Missing gmail_id" in result
            assert "Invalid from_email format" in result
    
    def test_generate_report_with_missing_fields(self, report, mock_stats):
        """Test report includes missing fields section."""
        with patch.object(report.validator, 'validate_all_emails', return_value=mock_stats):
            result = report.generate_report()
            assert "Missing Fields" in result
            assert "body_text" in result
    
    def test_generate_report_empty_stats(self, report):
        """Test report generation with empty statistics."""
        stats = {
            'total_emails': 0,
            'valid_count': 0,
            'invalid_count': 0,
            'invalid_emails': {},
            'success_rate': 0.0,
            'error_breakdown': {},
            'missing_fields': {}
        }
        with patch.object(report.validator, 'validate_all_emails', return_value=stats):
            result = report.generate_report()
            assert isinstance(result, str)
            assert "Total Emails" in result
            assert "0" in result
    
    def test_generate_report_no_error_breakdown(self, report):
        """Test report without error breakdown."""
        stats = {
            'total_emails': 100,
            'valid_count': 100,
            'invalid_count': 0,
            'invalid_emails': {},
            'success_rate': 100.0,
            'error_breakdown': {},
            'missing_fields': {}
        }
        with patch.object(report.validator, 'validate_all_emails', return_value=stats):
            result = report.generate_report()
            # Should not have error breakdown section if empty
            assert "Error Breakdown" not in result or "| Error Type | Count |" not in result
    
    def test_generate_report_no_missing_fields(self, report):
        """Test report without missing fields."""
        stats = {
            'total_emails': 100,
            'valid_count': 100,
            'invalid_count': 0,
            'invalid_emails': {},
            'success_rate': 100.0,
            'error_breakdown': {},
            'missing_fields': {}
        }
        with patch.object(report.validator, 'validate_all_emails', return_value=stats):
            result = report.generate_report()
            # Should not have missing fields section if empty
            assert "Missing Fields" not in result or "| Field | Missing Count |" not in result


class TestEdgeCases:
    """Test suite for edge cases."""
    
    @pytest.fixture
    def report(self):
        """Create DataQualityReport instance."""
        return DataQualityReport()
    
    def test_generate_report_validator_error(self, report):
        """Test report generation handles validator errors."""
        with patch.object(report.validator, 'validate_all_emails', side_effect=Exception("Validator error")):
            with pytest.raises(Exception):
                report.generate_report()
    
    def test_generate_report_invalid_output_path(self, report, mock_stats):
        """Test report generation with invalid output path."""
        invalid_path = "/nonexistent/directory/report.md"
        with patch.object(report.validator, 'validate_all_emails', return_value=mock_stats):
            # Should handle path errors gracefully or raise
            try:
                result = report.generate_report(output_file=invalid_path)
                # If it doesn't raise, verify result
                assert isinstance(result, str)
            except (OSError, PermissionError):
                # Expected behavior
                pass
    
    def test_generate_report_very_large_stats(self, report):
        """Test report generation with very large statistics."""
        stats = {
            'total_emails': 1000000,
            'valid_count': 999000,
            'invalid_count': 1000,
            'invalid_emails': {},
            'success_rate': 99.9,
            'error_breakdown': {f'Error {i}': i for i in range(100)},
            'missing_fields': {f'Field {i}': i for i in range(50)}
        }
        with patch.object(report.validator, 'validate_all_emails', return_value=stats):
            result = report.generate_report()
            assert isinstance(result, str)
            assert "1000000" in result
    
    def test_generate_report_special_characters_in_errors(self, report):
        """Test report generation with special characters in error messages."""
        stats = {
            'total_emails': 100,
            'valid_count': 95,
            'invalid_count': 5,
            'invalid_emails': {},
            'success_rate': 95.0,
            'error_breakdown': {
                'Error @#$%^&*()': 2,
                'Error with "quotes"': 3
            },
            'missing_fields': {}
        }
        with patch.object(report.validator, 'validate_all_emails', return_value=stats):
            result = report.generate_report()
            assert isinstance(result, str)
            # Should handle special characters
            assert "Error Breakdown" in result
