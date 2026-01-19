"""
Test Module: SenderAnalyzer

Tests against: Day 6 Phase 3 - Sender Analysis Requirements
Coverage Target: >90%
"""

import pytest
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from src.models.email_models import Email
from src.analysis.sender_analyzer import SenderAnalyzer


class TestSenderAnalyzer:
    """Test suite for SenderAnalyzer"""
    
    def test_init(self, test_db_session):
        """Test SenderAnalyzer initialization"""
        analyzer = SenderAnalyzer(test_db_session)
        assert analyzer.db_session == test_db_session
    
    def test_get_frequent_senders(self, test_db_session):
        """Test getting frequent senders"""
        # Create emails from different senders
        senders = ["sender1@test.com", "sender2@test.com", "sender1@test.com"]
        for i, sender in enumerate(senders):
            email = Email(
                gmail_id=f"email{i}",
                subject=f"Test {i}",
                from_email=sender,
                date=datetime.now()
            )
            test_db_session.add(email)
        
        test_db_session.commit()
        
        analyzer = SenderAnalyzer(test_db_session)
        frequent = analyzer.get_frequent_senders(limit=10)
        
        assert len(frequent) == 2
        assert frequent[0]['email'] == "sender1@test.com"
        assert frequent[0]['email_count'] == 2
        assert frequent[1]['email_count'] == 1
    
    def test_get_frequent_senders_with_percentage(self, test_db_session):
        """Test frequent senders include percentage"""
        # Create 10 emails from sender1, 5 from sender2
        for i in range(10):
            email = Email(
                gmail_id=f"email{i}",
                subject="Test",
                from_email="sender1@test.com",
                date=datetime.now()
            )
            test_db_session.add(email)
        
        for i in range(5):
            email = Email(
                gmail_id=f"email{i+10}",
                subject="Test",
                from_email="sender2@test.com",
                date=datetime.now()
            )
            test_db_session.add(email)
        
        test_db_session.commit()
        
        analyzer = SenderAnalyzer(test_db_session)
        frequent = analyzer.get_frequent_senders(limit=5)
        
        assert frequent[0]['percentage'] == pytest.approx(66.67, abs=0.1)
        assert frequent[1]['percentage'] == pytest.approx(33.33, abs=0.1)
    
    def test_calculate_sender_metrics(self, test_db_session):
        """Test calculating sender metrics"""
        sender = "sender@test.com"
        dates = [datetime.now() - timedelta(days=i) for i in range(5)]
        
        for i, date in enumerate(dates):
            email = Email(
                gmail_id=f"email{i}",
                subject=f"Test {i}",
                from_email=sender,
                category="academic" if i % 2 == 0 else "meeting",
                date=date
            )
            test_db_session.add(email)
        
        test_db_session.commit()
        
        analyzer = SenderAnalyzer(test_db_session)
        metrics = analyzer.calculate_sender_metrics(sender)
        
        assert metrics['total_emails'] == 5
        assert 'email_frequency' in metrics
        assert 'date_range' in metrics
        assert 'category_distribution' in metrics
        assert metrics['email_frequency']['per_day'] > 0
        assert len(metrics['category_distribution']) == 2
    
    def test_detect_sender_category_professor(self, test_db_session):
        """Test detecting professor category"""
        analyzer = SenderAnalyzer(test_db_session)
        
        categories = [
            ("prof@university.edu", "professor"),
            ("teacher@college.edu", "professor"),
            ("instructor@school.edu", "professor")
        ]
        
        for email, expected in categories:
            category = analyzer.detect_sender_category(email)
            assert category == expected
    
    def test_detect_sender_category_service(self, test_db_session):
        """Test detecting service category"""
        analyzer = SenderAnalyzer(test_db_session)
        
        categories = [
            ("noreply@service.com", "service"),
            ("no-reply@service.com", "service"),
            ("notification@service.com", "service"),
            ("alerts@system.com", "service")
        ]
        
        for email, expected in categories:
            category = analyzer.detect_sender_category(email)
            assert category == expected
    
    def test_detect_sender_category_newsletter(self, test_db_session):
        """Test detecting newsletter category"""
        analyzer = SenderAnalyzer(test_db_session)
        
        categories = [
            ("newsletter@news.com", "newsletter"),
            ("weekly@digest.com", "newsletter"),
            ("updates@service.com", "newsletter")
        ]
        
        for email, expected in categories:
            category = analyzer.detect_sender_category(email)
            assert category == expected
    
    def test_detect_sender_category_company(self, test_db_session):
        """Test detecting company category"""
        analyzer = SenderAnalyzer(test_db_session)
        
        categories = [
            ("support@google.com", "company"),
            ("info@microsoft.com", "company"),
            ("hello@github.com", "company")
        ]
        
        for email, expected in categories:
            category = analyzer.detect_sender_category(email)
            assert category == expected
    
    def test_detect_sender_category_personal(self, test_db_session):
        """Test detecting personal category"""
        analyzer = SenderAnalyzer(test_db_session)
        
        categories = [
            ("john@gmail.com", "personal"),
            ("jane@yahoo.com", "personal"),
            ("user@example.com", "personal")
        ]
        
        for email, expected in categories:
            category = analyzer.detect_sender_category(email)
            assert category == expected
    
    def test_analyze_all_senders(self, test_db_session):
        """Test analyzing all senders"""
        # Create emails from multiple senders
        senders = ["sender1@test.com", "sender2@test.com", "sender3@test.com"]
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
        result = analyzer.analyze_all_senders()
        
        assert result['total_senders'] == 3
        assert result['total_emails'] == 3
        assert len(result['frequent_senders']) == 3
        assert 'sender_categories' in result
    
    def test_get_senders_by_category(self, test_db_session):
        """Test getting senders by category"""
        # Create emails from different categories
        emails_data = [
            ("prof@university.edu", "professor"),
            ("noreply@service.com", "service"),
            ("newsletter@news.com", "newsletter"),
            ("support@google.com", "company"),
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
        
        professors = analyzer.get_senders_by_category("professor")
        assert "prof@university.edu" in professors
        
        services = analyzer.get_senders_by_category("service")
        assert "noreply@service.com" in services
    
    def test_get_sender_activity_trends(self, test_db_session):
        """Test getting sender activity trends"""
        sender = "sender@test.com"
        
        # Create emails over last 10 days
        for i in range(10):
            email = Email(
                gmail_id=f"email{i}",
                subject="Test",
                from_email=sender,
                date=datetime.now() - timedelta(days=i)
            )
            test_db_session.add(email)
        
        test_db_session.commit()
        
        analyzer = SenderAnalyzer(test_db_session)
        trends = analyzer.get_sender_activity_trends(sender, days=30)
        
        assert trends['sender'] == sender
        assert trends['total_emails'] == 10
        assert trends['period_days'] == 30
        assert 'emails_by_day' in trends
        assert trends['average_per_day'] > 0
    
    def test_calculate_sender_metrics_empty(self, test_db_session):
        """Test calculating metrics for sender with no emails"""
        analyzer = SenderAnalyzer(test_db_session)
        metrics = analyzer.calculate_sender_metrics("nonexistent@test.com")
        
        assert metrics == {}
    
    def test_sender_category_distribution(self, test_db_session):
        """Test getting sender category distribution"""
        # Create emails from different categories
        emails_data = [
            "prof@university.edu",
            "prof@university.edu",  # Duplicate to test counting
            "noreply@service.com",
            "user@gmail.com"
        ]
        
        for i, sender in enumerate(emails_data):
            email = Email(
                gmail_id=f"email{i}",
                subject="Test",
                from_email=sender,
                date=datetime.now()
            )
            test_db_session.add(email)
        
        test_db_session.commit()
        
        analyzer = SenderAnalyzer(test_db_session)
        dist = analyzer._get_sender_category_distribution()
        
        assert 'professor' in dist or 'personal' in dist
        assert dist.get('professor', 0) >= 1 or dist.get('personal', 0) >= 1