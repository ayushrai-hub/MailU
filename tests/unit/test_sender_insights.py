"""
Test Module: SenderInsights

Tests against: Day 6 Phase 3 - Sender Insights Report Generation
Coverage Target: >90%
"""

import pytest
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock, MagicMock

from src.models.email_models import Email
from src.analysis.sender_analyzer import SenderAnalyzer
from src.analysis.sender_insights import SenderInsights


class TestSenderInsights:
    """Test suite for SenderInsights"""
    
    def test_init(self, test_db_session):
        """Test SenderInsights initialization"""
        analyzer = SenderAnalyzer(test_db_session)
        insights = SenderInsights(analyzer)
        assert insights.sender_analyzer == analyzer
    
    def test_generate_sender_report(self, test_db_session, tmp_path):
        """Test generating sender report"""
        # Create test emails
        senders = ["sender1@test.com", "sender2@test.com", "sender1@test.com"]
        for i, sender in enumerate(senders):
            email = Email(
                gmail_id=f"email{i}",
                subject="Test",
                from_email=sender,
                date=datetime.now()
            )
            test_db_session.add(email)
        
        test_db_session.commit()
        
        analyzer = SenderAnalyzer(test_db_session)
        insights = SenderInsights(analyzer)
        
        output_path = tmp_path / "sender_report.md"
        report = insights.generate_sender_report(str(output_path))
        
        assert len(report) > 0
        assert "Sender Analytics Report" in report
        assert "Summary" in report
        assert "Top Senders" in report
        assert output_path.exists()
    
    def test_report_contains_summary(self, test_db_session, tmp_path):
        """Test report contains summary section"""
        # Create test emails
        for i in range(5):
            email = Email(
                gmail_id=f"email{i}",
                subject="Test",
                from_email=f"sender{i%2}@test.com",
                date=datetime.now()
            )
            test_db_session.add(email)
        
        test_db_session.commit()
        
        analyzer = SenderAnalyzer(test_db_session)
        insights = SenderInsights(analyzer)
        
        output_path = tmp_path / "report.md"
        report = insights.generate_sender_report(str(output_path))
        
        assert "Total Senders" in report
        assert "Total Emails" in report
    
    def test_report_contains_top_senders(self, test_db_session, tmp_path):
        """Test report contains top senders section"""
        # Create emails from multiple senders
        for i in range(10):
            email = Email(
                gmail_id=f"email{i}",
                subject="Test",
                from_email=f"sender{i%3}@test.com",
                date=datetime.now()
            )
            test_db_session.add(email)
        
        test_db_session.commit()
        
        analyzer = SenderAnalyzer(test_db_session)
        insights = SenderInsights(analyzer)
        
        output_path = tmp_path / "report.md"
        report = insights.generate_sender_report(str(output_path))
        
        assert "Top Senders" in report
        assert "sender" in report.lower()
    
    def test_report_contains_categories(self, test_db_session, tmp_path):
        """Test report contains category analysis"""
        # Create emails from different categories
        emails_data = [
            ("prof@university.edu", "professor"),
            ("noreply@service.com", "service"),
            ("user@gmail.com", "personal")
        ]
        
        for i, (sender, _) in enumerate(emails_data):
            email = Email(
                gmail_id=f"email{i}",
                subject="Test",
                from_email=sender,
                date=datetime.now()
            )
            test_db_session.add(email)
        
        test_db_session.commit()
        
        analyzer = SenderAnalyzer(test_db_session)
        insights = SenderInsights(analyzer)
        
        output_path = tmp_path / "report.md"
        report = insights.generate_sender_report(str(output_path))
        
        assert "Category Analysis" in report or "Sender Categories" in report
    
    def test_report_contains_insights(self, test_db_session, tmp_path):
        """Test report contains insights section"""
        # Create test emails
        for i in range(5):
            email = Email(
                gmail_id=f"email{i}",
                subject="Test",
                from_email="sender1@test.com",
                date=datetime.now()
            )
            test_db_session.add(email)
        
        test_db_session.commit()
        
        analyzer = SenderAnalyzer(test_db_session)
        insights = SenderInsights(analyzer)
        
        output_path = tmp_path / "report.md"
        report = insights.generate_sender_report(str(output_path))
        
        assert "Insights" in report or "Key Findings" in report
    
    def test_report_file_creation(self, test_db_session, tmp_path):
        """Test report file is created"""
        analyzer = SenderAnalyzer(test_db_session)
        insights = SenderInsights(analyzer)
        
        output_path = tmp_path / "reports" / "sender_report.md"
        insights.generate_sender_report(str(output_path))
        
        assert output_path.exists()
        assert output_path.parent.exists()  # Directory created
    
    def test_report_content_structure(self, test_db_session, tmp_path):
        """Test report has proper structure"""
        # Create test data
        for i in range(3):
            email = Email(
                gmail_id=f"email{i}",
                subject="Test",
                from_email="sender@test.com",
                date=datetime.now()
            )
            test_db_session.add(email)
        
        test_db_session.commit()
        
        analyzer = SenderAnalyzer(test_db_session)
        insights = SenderInsights(analyzer)
        
        output_path = tmp_path / "report.md"
        report = insights.generate_sender_report(str(output_path))
        
        # Check for markdown structure
        assert "# " in report  # Header
        assert "## " in report  # Section
        assert "*" in report  # Footer or emphasis