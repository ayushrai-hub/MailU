"""
Report generation module for MailU.

Provides comprehensive report generation functionality including:
- Multiple report types (daily, weekly, category deep dives, action items, meetings)
- Template-based report formatting using Jinja2
- Export functionality (Markdown, CSV, PDF)
"""

from src.reports.report_generator import ReportGenerator
from src.reports.export_service import ExportService

__all__ = ["ReportGenerator", "ExportService"]
