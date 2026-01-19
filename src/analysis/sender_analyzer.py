"""
Sender Analysis Module for Email Intelligence System.

This module provides functionality to analyze email senders, calculate metrics,
detect sender categories, and generate sender insights.
"""

import logging
import re
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from collections import Counter
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from src.models.email_models import Email

logger = logging.getLogger(__name__)


class SenderAnalyzer:
    """Analyze email senders and calculate metrics."""
    
    def __init__(self, db_session: Session):
        """
        Initialize SenderAnalyzer with database session.
        
        Args:
            db_session: SQLAlchemy database session
        """
        self.db_session = db_session
        logger.info("SenderAnalyzer initialized")
    
    def analyze_all_senders(self) -> Dict:
        """
        Analyze all senders in the database.
        
        Returns:
            Dictionary with analysis results:
            - total_senders: Total number of unique senders
            - total_emails: Total number of emails
            - frequent_senders: List of top senders
            - sender_categories: Distribution by category
        """
        logger.info("Starting analysis of all senders")
        
        # Get frequent senders
        frequent_senders = self.get_frequent_senders(limit=20)
        
        # Get category distribution
        sender_categories = self._get_sender_category_distribution()
        
        # Total counts
        total_senders = self.db_session.query(Email.from_email).distinct().count()
        total_emails = self.db_session.query(Email).count()
        
        result = {
            'total_senders': total_senders,
            'total_emails': total_emails,
            'frequent_senders': frequent_senders,
            'sender_categories': sender_categories
        }
        
        logger.info(f"Sender analysis complete: {total_senders} senders, {total_emails} emails")
        return result
    
    def get_frequent_senders(self, limit: int = 20) -> List[Dict]:
        """
        Get most frequent senders.
        
        Args:
            limit: Maximum number of senders to return
            
        Returns:
            List of sender dictionaries with metrics
        """
        logger.info(f"Getting top {limit} frequent senders")
        
        # Query sender counts
        sender_counts = self.db_session.query(
            Email.from_email,
            func.count(Email.id).label('email_count')
        ).group_by(Email.from_email).order_by(
            desc('email_count')
        ).limit(limit).all()
        
        # Get total email count for percentage calculation
        total_emails = self.db_session.query(Email).count()
        
        # Build result list
        frequent_senders = []
        for sender_email, email_count in sender_counts:
            if not sender_email:
                continue
            
            # Calculate percentage
            percentage = (email_count / total_emails * 100) if total_emails > 0 else 0
            
            # Get sender metrics
            metrics = self.calculate_sender_metrics(sender_email)
            
            # Detect category
            category = self.detect_sender_category(sender_email)
            
            frequent_senders.append({
                'email': sender_email,
                'email_count': email_count,
                'percentage': round(percentage, 2),
                'category': category,
                'metrics': metrics
            })
        
        logger.info(f"Found {len(frequent_senders)} frequent senders")
        return frequent_senders
    
    def calculate_sender_metrics(self, sender_email: str) -> Dict:
        """
        Calculate metrics for a specific sender.
        
        Args:
            sender_email: Sender email address
            
        Returns:
            Dictionary with sender metrics:
            - email_frequency: Emails per day/week/month
            - date_range: First and last email dates
            - category_distribution: Emails by category
            - email_volume_trends: Basic trend information
        """
        logger.debug(f"Calculating metrics for sender: {sender_email}")
        
        # Get all emails from sender
        emails = self.db_session.query(Email).filter(
            Email.from_email == sender_email
        ).order_by(Email.date).all()
        
        if not emails:
            return {}
        
        # Date range
        first_date = emails[0].date
        last_date = emails[-1].date
        
        # Calculate frequency
        date_range_days = (last_date - first_date).days + 1 if first_date and last_date else 1
        emails_per_day = len(emails) / date_range_days if date_range_days > 0 else 0
        emails_per_week = emails_per_day * 7
        emails_per_month = emails_per_day * 30
        
        # Category distribution
        categories = [e.category for e in emails if e.category]
        category_distribution = dict(Counter(categories))
        
        # Email volume trends (simple: compare first half vs second half)
        mid_point = len(emails) // 2
        first_half_count = len(emails[:mid_point])
        second_half_count = len(emails[mid_point:])
        
        if first_half_count > 0:
            trend = (second_half_count - first_half_count) / first_half_count * 100
        else:
            trend = 0
        
        metrics = {
            'email_frequency': {
                'per_day': round(emails_per_day, 2),
                'per_week': round(emails_per_week, 2),
                'per_month': round(emails_per_month, 2)
            },
            'date_range': {
                'first_email': first_date.isoformat() if first_date else None,
                'last_email': last_date.isoformat() if last_date else None,
                'days_span': date_range_days
            },
            'category_distribution': category_distribution,
            'email_volume_trend': round(trend, 2),
            'total_emails': len(emails)
        }
        
        return metrics
    
    def detect_sender_category(self, sender_email: str) -> str:
        """
        Detect sender category based on email patterns.
        
        Args:
            sender_email: Sender email address
            
        Returns:
            Detected category string (professor, service, company, personal, newsletter)
        """
        if not sender_email:
            return "unknown"
        
        sender_lower = sender_email.lower()
        domain = sender_lower.split('@')[1] if '@' in sender_lower else ""
        
        # Professors - .edu domain + academic keywords
        if '.edu' in domain:
            # Check for academic keywords in domain
            academic_keywords = ['edu', 'university', 'college', 'school']
            if any(keyword in domain for keyword in academic_keywords):
                return "professor"
        
        # Services - automated patterns
        if any(pattern in sender_lower for pattern in [
            'noreply', 'no-reply', 'donotreply', 'do-not-reply',
            'notification', 'notifications', 'automated', 'automation',
            'alerts', 'alert', 'system', 'admin'
        ]):
            return "service"
        
        # Newsletters
        if any(pattern in sender_lower for pattern in [
            'newsletter', 'news', 'updates', 'digest', 'weekly', 'monthly'
        ]):
            return "newsletter"
        
        # Companies - common company domains (basic check)
        company_domains = [
            'google.com', 'microsoft.com', 'amazon.com', 'apple.com',
            'facebook.com', 'twitter.com', 'linkedin.com', 'github.com',
            'salesforce.com', 'shopify.com', 'stripe.com'
        ]
        if domain in company_domains:
            return "company"
        
        # Personal - default for others
        return "personal"
    
    def _get_sender_category_distribution(self) -> Dict[str, int]:
        """
        Get distribution of senders by detected category.
        
        Returns:
            Dictionary mapping category to count
        """
        # Get all unique senders
        senders = self.db_session.query(Email.from_email).distinct().all()
        
        category_counts = {}
        for (sender_email,) in senders:
            if sender_email:
                category = self.detect_sender_category(sender_email)
                category_counts[category] = category_counts.get(category, 0) + 1
        
        return category_counts
    
    def get_senders_by_category(self, category: str) -> List[str]:
        """
        Get all senders in a specific category.
        
        Args:
            category: Sender category (professor, service, company, personal, newsletter)
            
        Returns:
            List of sender email addresses
        """
        senders = self.db_session.query(Email.from_email).distinct().all()
        
        matching_senders = []
        for (sender_email,) in senders:
            if sender_email and self.detect_sender_category(sender_email) == category:
                matching_senders.append(sender_email)
        
        return matching_senders
    
    def get_sender_activity_trends(self, sender_email: str, days: int = 30) -> Dict:
        """
        Get sender activity trends over time.
        
        Args:
            sender_email: Sender email address
            days: Number of days to analyze
            
        Returns:
            Dictionary with activity trends
        """
        # Get emails in date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        emails = self.db_session.query(Email).filter(
            Email.from_email == sender_email,
            Email.date >= start_date,
            Email.date <= end_date
        ).order_by(Email.date).all()
        
        # Group by day
        emails_by_day = {}
        for email in emails:
            if email.date:
                day_key = email.date.strftime('%Y-%m-%d')
                emails_by_day[day_key] = emails_by_day.get(day_key, 0) + 1
        
        return {
            'sender': sender_email,
            'period_days': days,
            'total_emails': len(emails),
            'emails_by_day': emails_by_day,
            'average_per_day': round(len(emails) / days, 2) if days > 0 else 0
        }