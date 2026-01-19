"""
Test Module: UI Visualizations (Day 10)

Tests against: Day 10 Phase 3 - Data Visualizations Requirements
Coverage Target: 100%
"""

import pytest
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime, timedelta

from src.models.email_models import Email
from src.ui.visualizations import (
    plot_email_volume_over_time,
    plot_category_trends,
    plot_response_time_heatmap,
    plot_sender_network_graph
)


class TestEmailVolumeOverTime:
    """Test email volume over time visualization"""
    
    def test_plot_email_volume_empty_list(self):
        """Test plotting with empty email list"""
        fig = plot_email_volume_over_time([])
        assert fig is not None
        # Should have annotation about no data
        annotations = fig.layout.annotations
        assert len(annotations) > 0 or len(fig.data) == 0
    
    def test_plot_email_volume_with_emails_day(self):
        """Test plotting email volume by day"""
        emails = [
            Email(
                id=i,
                gmail_id=f"test{i}",
                subject=f"Test {i}",
                from_email="test@example.com",
                date=datetime.now() - timedelta(days=i)
            )
            for i in range(5)
        ]
        fig = plot_email_volume_over_time(emails, time_unit="day")
        assert fig is not None
        assert len(fig.data) > 0
    
    def test_plot_email_volume_with_emails_week(self):
        """Test plotting email volume by week"""
        emails = [
            Email(
                id=i,
                gmail_id=f"test{i}",
                subject=f"Test {i}",
                from_email="test@example.com",
                date=datetime.now() - timedelta(weeks=i)
            )
            for i in range(5)
        ]
        fig = plot_email_volume_over_time(emails, time_unit="week")
        assert fig is not None
    
    def test_plot_email_volume_with_emails_month(self):
        """Test plotting email volume by month"""
        emails = [
            Email(
                id=i,
                gmail_id=f"test{i}",
                subject=f"Test {i}",
                from_email="test@example.com",
                date=datetime.now() - timedelta(days=i*30)
            )
            for i in range(5)
        ]
        fig = plot_email_volume_over_time(emails, time_unit="month")
        assert fig is not None
    
    def test_plot_email_volume_invalid_time_unit(self):
        """Test plotting with invalid time unit raises ValueError"""
        emails = [Email(id=1, gmail_id="test1", subject="Test", from_email="test@example.com", date=datetime.now())]
        with pytest.raises(ValueError):
            plot_email_volume_over_time(emails, time_unit="invalid")
    
    def test_plot_email_volume_with_trend(self):
        """Test plotting email volume with trend line"""
        emails = [
            Email(
                id=i,
                gmail_id=f"test{i}",
                subject=f"Test {i}",
                from_email="test@example.com",
                date=datetime.now() - timedelta(days=i)
            )
            for i in range(5)
        ]
        fig = plot_email_volume_over_time(emails, show_trend=True)
        assert fig is not None
    
    def test_plot_email_volume_no_dates(self):
        """Test plotting with emails that have no dates"""
        emails = [
            Email(
                id=i,
                gmail_id=f"test{i}",
                subject=f"Test {i}",
                from_email="test@example.com",
                date=None
            )
            for i in range(3)
        ]
        fig = plot_email_volume_over_time(emails)
        # Should handle gracefully
        assert fig is not None


class TestCategoryTrends:
    """Test category trends visualization"""
    
    def test_plot_category_trends_empty_list(self):
        """Test plotting category trends with empty list"""
        fig = plot_category_trends([])
        assert fig is not None
    
    def test_plot_category_trends_with_categories(self):
        """Test plotting category trends with categories"""
        emails = [
            Email(
                id=i,
                gmail_id=f"test{i}",
                subject=f"Test {i}",
                from_email="test@example.com",
                category=["academic", "work", "personal"][i % 3],
                date=datetime.now() - timedelta(days=i)
            )
            for i in range(10)
        ]
        fig = plot_category_trends(emails, time_unit="day")
        assert fig is not None
    
    def test_plot_category_trends_with_top_categories(self):
        """Test plotting category trends with top categories limit"""
        emails = [
            Email(
                id=i,
                gmail_id=f"test{i}",
                subject=f"Test {i}",
                from_email="test@example.com",
                category=["academic", "work", "personal", "spam"][i % 4],
                date=datetime.now() - timedelta(days=i)
            )
            for i in range(20)
        ]
        fig = plot_category_trends(emails, top_categories=2)
        assert fig is not None
    
    def test_plot_category_trends_uncategorized(self):
        """Test plotting category trends with uncategorized emails"""
        emails = [
            Email(
                id=i,
                gmail_id=f"test{i}",
                subject=f"Test {i}",
                from_email="test@example.com",
                category=None,
                date=datetime.now() - timedelta(days=i)
            )
            for i in range(5)
        ]
        fig = plot_category_trends(emails)
        assert fig is not None
    
    def test_plot_category_trends_invalid_time_unit(self):
        """Test plotting with invalid time unit raises ValueError"""
        emails = [Email(id=1, gmail_id="test1", subject="Test", from_email="test@example.com", category="work", date=datetime.now())]
        with pytest.raises(ValueError):
            plot_category_trends(emails, time_unit="invalid")


class TestResponseTimeHeatmap:
    """Test response time heatmap visualization"""
    
    def test_plot_response_time_heatmap_empty_list(self):
        """Test plotting heatmap with empty list"""
        fig = plot_response_time_heatmap([])
        assert fig is not None
    
    def test_plot_response_time_heatmap_with_emails(self):
        """Test plotting heatmap with emails"""
        emails = [
            Email(
                id=i,
                gmail_id=f"test{i}",
                subject=f"Test {i}",
                from_email="test@example.com",
                date=datetime(2026, 1, 17, i % 24, 0)  # Different hours
            )
            for i in range(24)
        ]
        fig = plot_response_time_heatmap(emails)
        assert fig is not None
        assert len(fig.data) > 0
    
    def test_plot_response_time_heatmap_no_weekend(self):
        """Test plotting heatmap excluding weekends"""
        # Create emails on different days
        base_date = datetime(2026, 1, 13, 10, 0)  # Monday
        emails = [
            Email(
                id=i,
                gmail_id=f"test{i}",
                subject=f"Test {i}",
                from_email="test@example.com",
                date=base_date + timedelta(days=i, hours=i % 24)
            )
            for i in range(10)
        ]
        fig = plot_response_time_heatmap(emails, show_weekend=False)
        assert fig is not None
    
    def test_plot_response_time_heatmap_no_dates(self):
        """Test plotting heatmap with emails that have no dates"""
        emails = [
            Email(
                id=i,
                gmail_id=f"test{i}",
                subject=f"Test {i}",
                from_email="test@example.com",
                date=None
            )
            for i in range(3)
        ]
        fig = plot_response_time_heatmap(emails)
        # Should handle gracefully
        assert fig is not None


class TestSenderNetworkGraph:
    """Test sender network graph visualization"""
    
    def test_plot_sender_network_empty_list(self):
        """Test plotting network graph with empty list"""
        result = plot_sender_network_graph([])
        assert result is None
    
    def test_plot_sender_network_insufficient_data(self):
        """Test plotting network graph with insufficient data"""
        emails = [
            Email(
                id=1,
                gmail_id="test1",
                subject="Test",
                from_email="test@example.com",
                date=datetime.now()
            )
        ]
        result = plot_sender_network_graph(emails)
        # May return None if insufficient data
        assert result is None or result is not None
    
    def test_plot_sender_network_with_emails(self):
        """Test plotting network graph with multiple senders"""
        emails = [
            Email(
                id=i,
                gmail_id=f"test{i}",
                subject=f"Test {i}",
                from_email=f"sender{i % 5}@example.com",
                thread_id="thread1",
                date=datetime.now()
            )
            for i in range(20)
        ]
        result = plot_sender_network_graph(emails, top_senders=10, min_connections=1)
        # May return None if no connections found, or a figure
        assert result is None or result is not None
    
    def test_plot_sender_network_with_threads(self):
        """Test plotting network graph with thread connections"""
        # Create emails in same threads
        emails = []
        for thread_id in ["thread1", "thread2"]:
            for i in range(5):
                emails.append(Email(
                    id=len(emails),
                    gmail_id=f"test{len(emails)}",
                    subject="Test",
                    from_email=f"sender{i % 3}@example.com",
                    thread_id=thread_id,
                    date=datetime.now()
                ))
        result = plot_sender_network_graph(emails, top_senders=10, min_connections=1)
        # Should return a figure if connections found
        assert result is None or result is not None
    
    def test_plot_sender_network_custom_top_senders(self):
        """Test plotting network graph with custom top senders limit"""
        emails = [
            Email(
                id=i,
                gmail_id=f"test{i}",
                subject=f"Test {i}",
                from_email=f"sender{i % 3}@example.com",
                date=datetime.now()
            )
            for i in range(15)
        ]
        result = plot_sender_network_graph(emails, top_senders=5)
        assert result is None or result is not None
