"""
Report Generator - Core report generation infrastructure.

This module provides the ReportGenerator class for generating various types
of email reports with template-based formatting.
"""

import logging
import os
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Optional, Any
from pathlib import Path
from collections import Counter
from functools import lru_cache
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_, or_
from jinja2 import Environment, FileSystemLoader, TemplateNotFound

from src.models.email_models import Email
from src.utils.cache import cache_query, hash_query, TTLCache

logger = logging.getLogger(__name__)

# Cache for report data (TTL: 5 minutes)
_report_cache = TTLCache(ttl_seconds=300)

# Try to import OllamaService for AI summaries (optional)
try:
    from src.llm.ollama_service import OllamaService
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    OllamaService = None


class ReportGenerator:
    """Generate comprehensive email reports with template-based formatting."""
    
    # Supported report types
    REPORT_TYPES = [
        "daily_summary",
        "weekly_summary",
        "category_deep_dive",
        "action_items",
        "meeting_summary"
    ]
    
    # Date range presets
    DATE_PRESETS = {
        "last_week": lambda: (
            datetime.now(timezone.utc) - timedelta(days=7),
            datetime.now(timezone.utc)
        ),
        "last_month": lambda: (
            datetime.now(timezone.utc) - timedelta(days=30),
            datetime.now(timezone.utc)
        ),
        "today": lambda: (
            datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0),
            datetime.now(timezone.utc)
        ),
        "yesterday": lambda: (
            (datetime.now(timezone.utc) - timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0),
            datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
        ),
    }
    
    def __init__(
        self,
        db_session: Session,
        template_dir: Optional[str] = None,
        ollama_service: Optional[Any] = None
    ):
        """
        Initialize report generator.
        
        Args:
            db_session: Database session for querying emails
            template_dir: Optional custom template directory path
            ollama_service: Optional OllamaService instance for AI summaries
        """
        if db_session is None:
            raise ValueError("db_session cannot be None")
        
        self.db_session = db_session
        
        # Setup Jinja2 environment
        if template_dir:
            template_path = Path(template_dir)
        else:
            # Default to templates/reports/ relative to project root
            template_path = Path(__file__).parent.parent.parent / "templates" / "reports"
        
        if not template_path.exists():
            raise FileNotFoundError(f"Template directory not found: {template_path}")
        
        self.template_dir = template_path
        self.jinja_env = Environment(
            loader=FileSystemLoader(str(template_path)),
            autoescape=True,
            trim_blocks=True,
            lstrip_blocks=True
        )
        
        # Setup OllamaService for AI summaries (optional)
        self.ollama_service = ollama_service
        if self.ollama_service is None and OLLAMA_AVAILABLE:
            try:
                self.ollama_service = OllamaService()
                logger.info("OllamaService initialized for AI summaries")
            except Exception as e:
                logger.warning(f"Could not initialize OllamaService: {e}")
                self.ollama_service = None
        
        logger.info(f"ReportGenerator initialized with template dir: {template_path}")
    
    def generate_report(
        self,
        report_type: str,
        start_date: datetime,
        end_date: datetime,
        filters: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Generate a report of the specified type.
        
        Args:
            report_type: Type of report to generate (must be in REPORT_TYPES)
            start_date: Start date for email filtering (timezone-aware)
            end_date: End date for email filtering (timezone-aware)
            filters: Optional additional filters (category, sender, etc.)
            
        Returns:
            Generated report as markdown string
            
        Raises:
            ValueError: If report_type is invalid or dates are invalid
            RuntimeError: If report generation fails
        """
        if report_type not in self.REPORT_TYPES:
            raise ValueError(
                f"Invalid report_type: {report_type}. "
                f"Must be one of: {', '.join(self.REPORT_TYPES)}"
            )
        
        # Validate dates
        if start_date > end_date:
            raise ValueError("start_date must be before or equal to end_date")
        
        # Ensure timezone-aware dates
        if start_date.tzinfo is None:
            start_date = start_date.replace(tzinfo=timezone.utc)
        if end_date.tzinfo is None:
            end_date = end_date.replace(tzinfo=timezone.utc)
        
        try:
            # Get emails in date range
            emails = self._get_emails_in_range(start_date, end_date, filters)
            logger.info(f"Found {len(emails)} emails for report generation")
            
            # Prepare report data
            report_data = self._prepare_report_data(report_type, emails, start_date, end_date, filters)
            
            # Format and render report
            report_content = self._format_report_content(report_type, report_data)
            
            return report_content
            
        except Exception as e:
            logger.error(f"Failed to generate report: {e}", exc_info=True)
            raise RuntimeError(f"Report generation failed: {e}") from e
    
    def _get_emails_in_range(
        self,
        start_date: datetime,
        end_date: datetime,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Email]:
        """
        Get emails within date range with optional filters (with caching).
        
        Args:
            start_date: Start date (timezone-aware)
            end_date: End date (timezone-aware)
            filters: Optional filters (category, from_email, read, starred, etc.)
            
        Returns:
            List of Email objects matching criteria
        """
        # Generate cache key from dates and filters
        cache_key = f"emails_range:{start_date.isoformat()}:{end_date.isoformat()}:{hash_query(filters or {})}"
        cached_result = _report_cache.get(cache_key)
        if cached_result is not None:
            logger.debug(f"Report cache hit for date range: {start_date.date()} to {end_date.date()}")
            return cached_result
        
        try:
            # Base query - filter by date range
            query = self.db_session.query(Email).filter(
                and_(
                    Email.date >= start_date,
                    Email.date <= end_date
                )
            )
            
            # Apply additional filters
            if filters:
                if "category" in filters and filters["category"]:
                    query = query.filter(Email.category == filters["category"])
                
                if "from_email" in filters and filters["from_email"]:
                    query = query.filter(Email.from_email == filters["from_email"])
                
                if "read" in filters and filters["read"] is not None:
                    query = query.filter(Email.read == filters["read"])
                
                if "starred" in filters and filters["starred"] is not None:
                    query = query.filter(Email.starred == filters["starred"])
                
                if "has_attachments" in filters and filters["has_attachments"] is not None:
                    query = query.filter(Email.has_attachments == filters["has_attachments"])
            
            # Order by date descending (newest first)
            query = query.order_by(desc(Email.date))
            
            emails = query.all()
            logger.debug(f"Retrieved {len(emails)} emails with filters: {filters}")
            
            # Cache result
            _report_cache.set(cache_key, emails)
            
            return emails
            
        except Exception as e:
            logger.error(f"Failed to query emails: {e}", exc_info=True)
            raise
    
    def _prepare_report_data(
        self,
        report_type: str,
        emails: List[Email],
        start_date: datetime,
        end_date: datetime,
        filters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Prepare data dictionary for report template.
        
        Args:
            report_type: Type of report
            emails: List of Email objects
            start_date: Start date
            end_date: End date
            filters: Optional filters applied
            
        Returns:
            Dictionary of data for template rendering
        """
        # Calculate statistics
        total_emails = len(emails)
        unread_count = sum(1 for e in emails if not e.read)
        starred_count = sum(1 for e in emails if e.starred)
        attachments_count = sum(1 for e in emails if e.has_attachments)
        
        # Category breakdown
        category_counts: Dict[str, int] = {}
        for email in emails:
            category = email.category or "Uncategorized"
            category_counts[category] = category_counts.get(category, 0) + 1
        
        # Top senders
        sender_counts: Dict[str, int] = {}
        for email in emails:
            sender = email.from_email or "Unknown"
            sender_counts[sender] = sender_counts.get(sender, 0) + 1
        
        top_senders = sorted(
            sender_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )[:10]
        
        # Important emails (starred or with high confidence)
        important_emails = [
            e for e in emails
            if e.starred or (e.category_confidence and e.category_confidence > 80)
        ][:20]  # Limit to top 20
        
        # Base report data
        report_data = {
            "report_type": report_type,
            "generation_date": datetime.now(timezone.utc),
            "start_date": start_date,
            "end_date": end_date,
            "date_range_str": f"{start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}",
            "total_emails": total_emails,
            "unread_count": unread_count,
            "starred_count": starred_count,
            "attachments_count": attachments_count,
            "category_breakdown": category_counts,
            "top_senders": [{"email": email, "count": count} for email, count in top_senders],
            "important_emails": important_emails[:10],  # Top 10 for summary
            "all_emails": emails,
            "filters": filters or {}
        }
        
        # Add type-specific data
        if report_type == "daily_summary":
            report_data.update(self._prepare_daily_data(emails))
        elif report_type == "weekly_summary":
            report_data.update(self._prepare_weekly_data(emails, start_date, end_date))
        elif report_type == "category_deep_dive":
            report_data.update(self._prepare_category_data(emails, filters))
        elif report_type == "action_items":
            report_data["needs_llm"] = True  # Flag for LLM processing
        elif report_type == "meeting_summary":
            report_data.update(self._prepare_meeting_data(emails))
        
        return report_data
    
    def _prepare_daily_data(self, emails: List[Email]) -> Dict[str, Any]:
        """Prepare data specific to daily summary reports."""
        return {
            "day_statistics": {
                "emails_received": len(emails),
                "first_email_time": min((e.date for e in emails if e.date), default=None),
                "last_email_time": max((e.date for e in emails if e.date), default=None),
            }
        }
    
    def _prepare_weekly_data(
        self,
        emails: List[Email],
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, Any]:
        """Prepare data specific to weekly summary reports."""
        # Daily breakdown
        daily_counts: Dict[str, int] = {}
        for email in emails:
            if email.date:
                day_key = email.date.strftime("%Y-%m-%d")
                daily_counts[day_key] = daily_counts.get(day_key, 0) + 1
        
        # Category trends (categories that increased/decreased)
        category_trends = {}
        for email in emails:
            category = email.category or "Uncategorized"
            if category not in category_trends:
                category_trends[category] = 0
            category_trends[category] += 1
        
        return {
            "daily_breakdown": daily_counts,
            "category_trends": category_trends,
            "week_start": start_date,
            "week_end": end_date
        }
    
    def _prepare_category_data(
        self,
        emails: List[Email],
        filters: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Prepare data specific to category deep dive reports."""
        target_category = filters.get("category") if filters else None
        
        if target_category:
            category_emails = [e for e in emails if e.category == target_category]
        else:
            # Group by category
            category_emails = emails
        
        return {
            "target_category": target_category,
            "category_emails": category_emails,
            "category_insights": {
                "avg_confidence": sum(
                    (e.category_confidence or 0) for e in category_emails
                ) / len(category_emails) if category_emails else 0
            }
        }
    
    def _prepare_meeting_data(self, emails: List[Email]) -> Dict[str, Any]:
        """Prepare data specific to meeting summary reports."""
        # Identify meeting-related emails (heuristic: contains "meeting", "call", "zoom", etc.)
        meeting_keywords = ["meeting", "call", "zoom", "teams", "webex", "conference", "calendar"]
        
        meeting_emails = [
            e for e in emails
            if any(
                keyword.lower() in (e.subject or "").lower() or
                keyword.lower() in (e.body_text or "").lower()[:500]  # Check first 500 chars
                for keyword in meeting_keywords
            )
        ]
        
        return {
            "meeting_emails": meeting_emails,
            "meeting_count": len(meeting_emails)
        }
    
    def _format_report_content(self, report_type: str, data: Dict[str, Any]) -> str:
        """
        Format report content using Jinja2 templates.
        
        Args:
            report_type: Type of report
            data: Data dictionary for template
            
        Returns:
            Formatted report as string
        """
        try:
            # Try type-specific template first
            template_name = f"{report_type}.md.j2"
            
            try:
                template = self.jinja_env.get_template(template_name)
            except TemplateNotFound:
                # Fallback to base template
                logger.warning(f"Template {template_name} not found, using base template")
                template = self.jinja_env.get_template("base_report.md.j2")
            
            # Render template
            content = template.render(**data)
            
            return content
            
        except TemplateNotFound as e:
            logger.error(f"Template not found: {e}")
            raise RuntimeError(f"Template not found for report type: {report_type}") from e
        except Exception as e:
            logger.error(f"Template rendering failed: {e}", exc_info=True)
            raise RuntimeError(f"Failed to render report template: {e}") from e
    
    def get_date_range_from_preset(self, preset: str) -> tuple[datetime, datetime]:
        """
        Get date range from preset name.
        
        Args:
            preset: Preset name (e.g., "last_week", "last_month")
            
        Returns:
            Tuple of (start_date, end_date)
            
        Raises:
            ValueError: If preset is invalid
        """
        if preset not in self.DATE_PRESETS:
            raise ValueError(
                f"Invalid preset: {preset}. "
                f"Must be one of: {', '.join(self.DATE_PRESETS.keys())}"
            )
        
        return self.DATE_PRESETS[preset]()
    
    def generate_summary_report(
        self,
        start_date: datetime,
        end_date: datetime,
        categories: Optional[List[str]] = None,
        include_ai_summary: bool = True
    ) -> str:
        """
        Generate comprehensive summary report for date range.
        
        Similar to template-based reports but uses direct markdown generation
        for more flexibility. Useful when templates aren't needed.
        
        Args:
            start_date: Report start date
            end_date: Report end date
            categories: Filter by specific categories
            include_ai_summary: Generate AI summary of key emails
            
        Returns:
            Markdown formatted report
        """
        # Build filters
        filters = {}
        if categories:
            filters["category"] = categories[0] if len(categories) == 1 else None
        
        # Get emails
        emails = self._get_emails_in_range(start_date, end_date, filters)
        
        # If multiple categories, filter after query
        if categories and len(categories) > 1:
            emails = [e for e in emails if e.category in categories]
        
        # Generate markdown report
        return self._build_markdown_report(emails, start_date, end_date, include_ai_summary)
    
    def _build_markdown_report(
        self,
        emails: List[Email],
        start_date: datetime,
        end_date: datetime,
        include_ai_summary: bool
    ) -> str:
        """Build markdown formatted report directly (without templates)."""
        
        # Header
        report = f"""# Email Intelligence Report

**Report Period:** {start_date.strftime('%B %d, %Y')} - {end_date.strftime('%B %d, %Y')}  
**Generated:** {datetime.now(timezone.utc).strftime('%B %d, %Y at %I:%M %p')}  
**Total Emails:** {len(emails):,}

---

"""
        
        # Executive Summary (AI-generated if requested)
        if include_ai_summary and emails and self.ollama_service:
            report += "## Executive Summary\n\n"
            summary = self._generate_ai_summary(emails[:20])  # Top 20 emails
            report += f"{summary}\n\n---\n\n"
        elif include_ai_summary and emails:
            logger.warning("AI summary requested but OllamaService not available")
        
        # Statistics
        report += self._generate_statistics_section(emails)
        
        # Category Breakdown
        report += self._generate_category_breakdown_markdown(emails)
        
        # Top Senders
        report += self._generate_top_senders_section_markdown(emails)
        
        # Key Emails
        report += self._generate_key_emails_section_markdown(emails)
        
        # Action Items (keyword-based detection)
        report += self._generate_action_items_section_markdown(emails)
        
        return report
    
    def _generate_ai_summary(self, emails: List[Email]) -> str:
        """Generate AI summary of key emails using OllamaService."""
        if not self.ollama_service:
            return "_AI summary unavailable (OllamaService not configured)_"
        
        # Prepare email context
        email_summaries = []
        for email in emails[:10]:  # Top 10
            email_summaries.append(
                f"- **{email.subject or '(No Subject)'}** from {email.from_email} "
                f"on {email.date.strftime('%Y-%m-%d') if email.date else 'Unknown'}"
            )
        
        context = "\n".join(email_summaries)
        
        prompt = f"""Analyze these recent emails and provide a brief executive summary (3-4 sentences) highlighting:
1. Main themes or topics
2. Important communications
3. Any urgent items or deadlines

Recent emails:
{context}

Summary:"""
        
        try:
            response = self.ollama_service.generate(
                prompt=prompt,
                temperature=0.7,
                max_tokens=500
            )
            return response
        except Exception as e:
            logger.error(f"Failed to generate AI summary: {e}")
            return "_AI summary unavailable_"
    
    def _generate_statistics_section(self, emails: List[Email]) -> str:
        """Generate statistics section in markdown."""
        total = len(emails)
        if total == 0:
            return "## Key Statistics\n\n_No emails found in this period._\n\n---\n\n"
        
        with_attachments = sum(1 for e in emails if e.has_attachments)
        unread = sum(1 for e in emails if not e.read)
        starred = sum(1 for e in emails if e.starred)
        unique_senders = len(set(e.from_email for e in emails if e.from_email))
        
        # Calculate days span
        dates = [e.date for e in emails if e.date]
        if dates:
            date_span = (max(dates) - min(dates)).days + 1
            avg_per_day = total / date_span
        else:
            avg_per_day = 0.0
        
        section = f"""## Key Statistics

| Metric | Value |
|--------|-------|
| **Total Emails** | {total:,} |
| **Unique Senders** | {unique_senders:,} |
| **With Attachments** | {with_attachments:,} ({with_attachments/total*100:.1f}%) |
| **Unread** | {unread:,} ({unread/total*100:.1f}%) |
| **Starred** | {starred:,} ({starred/total*100:.1f}%) |
| **Average per Day** | {avg_per_day:.1f} |

---

"""
        return section
    
    def _generate_category_breakdown_markdown(self, emails: List[Email]) -> str:
        """Generate category breakdown section in markdown."""
        categories = Counter(e.category or "Uncategorized" for e in emails)
        
        section = "## Distribution by Category\n\n"
        
        for category, count in categories.most_common():
            percentage = count / len(emails) * 100 if emails else 0
            bar = "█" * int(percentage / 2)  # Visual bar
            section += f"**{category.title()}**: {count:,} ({percentage:.1f}%) `{bar}`\n\n"
        
        section += "---\n\n"
        return section
    
    def _generate_top_senders_section_markdown(self, emails: List[Email]) -> str:
        """Generate top senders section in markdown."""
        senders = Counter(
            (e.from_email, e.from_name or e.from_email.split('@')[0] if e.from_email else "Unknown")
            for e in emails
            if e.from_email
        )
        
        section = "## Top 10 Senders\n\n"
        section += "| Rank | Sender | Email | Count |\n"
        section += "|------|--------|-------|-------|\n"
        
        for i, ((email, name), count) in enumerate(senders.most_common(10), 1):
            section += f"| {i} | {name} | {email} | {count} |\n"
        
        section += "\n---\n\n"
        return section
    
    def _generate_key_emails_section_markdown(self, emails: List[Email]) -> str:
        """Generate key emails section in markdown."""
        # Filter important emails (heuristic: certain categories or starred)
        important_categories = ['academic', 'meeting', 'certification', 'transactional']
        key_emails = [
            e for e in emails
            if (e.category in important_categories if e.category else False) or e.starred
        ][:15]
        
        if not key_emails:
            return ""
        
        section = "## Key Emails\n\n"
        
        for email in key_emails:
            section += f"""### {email.subject or '(No Subject)'}
**From:** {email.from_name or email.from_email}  
**Date:** {email.date.strftime('%B %d, %Y at %I:%M %p') if email.date else 'Unknown'}  
**Category:** `{email.category or 'Uncategorized'}`  
"""
            
            if email.summary:
                section += f"**Summary:** {email.summary}\n\n"
            
            if email.gmail_link:
                section += f"[Open in Gmail]({email.gmail_link})\n\n"
            
            section += "---\n\n"
        
        return section
    
    def _generate_action_items_section_markdown(self, emails: List[Email]) -> str:
        """Extract and list potential action items using keyword detection."""
        # Keywords that suggest action items
        action_keywords = [
            'deadline', 'due', 'submit', 'complete', 'respond',
            'rsvp', 'confirm', 'review', 'approve', 'action required'
        ]
        
        action_emails = []
        for email in emails:
            text = f"{email.subject or ''} {email.body_text or ''}".lower()
            if any(keyword in text for keyword in action_keywords):
                action_emails.append(email)
        
        if not action_emails:
            return ""
        
        section = "## 🎯 Potential Action Items\n\n"
        section += "_Emails that may require your attention:_\n\n"
        
        for email in action_emails[:10]:  # Top 10
            section += f"- **{email.subject or '(No Subject)'}** from {email.from_email} "
            if email.date:
                section += f"({email.date.strftime('%b %d')})"
            else:
                section += "(Date unknown)"
            if email.gmail_link:
                section += f" - [Open]({email.gmail_link})"
            section += "\n"
        
        section += "\n---\n\n"
        return section
    
    def generate_weekly_digest(self) -> str:
        """Generate weekly email digest (last 7 days)."""
        end_date = datetime.now(timezone.utc)
        start_date = end_date - timedelta(days=7)
        
        return self.generate_summary_report(
            start_date,
            end_date,
            include_ai_summary=True
        )
    
    def generate_monthly_report(self) -> str:
        """Generate monthly email report (last 30 days)."""
        end_date = datetime.now(timezone.utc)
        start_date = end_date - timedelta(days=30)
        
        return self.generate_summary_report(
            start_date,
            end_date,
            include_ai_summary=True
        )
    
    def generate_category_deep_dive_report(self, category: str) -> str:
        """Generate detailed report for specific category."""
        # Get all emails in this category (no date limit for deep dive)
        emails = self.db_session.query(Email).filter(
            Email.category == category
        ).order_by(desc(Email.date)).limit(100).all()
        
        if not emails:
            return f"# Deep Dive: {category.title()} Emails\n\n_No emails found in this category._\n"
        
        # Use the oldest and newest email dates as range
        dates = [e.date for e in emails if e.date]
        start_date = min(dates) if dates else datetime.now(timezone.utc)
        end_date = max(dates) if dates else datetime.now(timezone.utc)
        
        report = f"""# Deep Dive: {category.title()} Emails

**Total in Category:** {len(emails):,}  
**Generated:** {datetime.now(timezone.utc).strftime('%B %d, %Y')}

---

## Analysis

"""
        
        # Top senders in this category
        senders = Counter(e.from_email for e in emails if e.from_email)
        report += "### Top Senders\n\n"
        for sender, count in senders.most_common(5):
            report += f"- **{sender}**: {count} emails\n"
        
        report += "\n### Recent Emails\n\n"
        for email in emails[:20]:
            date_str = email.date.strftime('%Y-%m-%d') if email.date else 'Unknown'
            report += f"- **{email.subject or '(No Subject)'}** - {date_str}\n"
        
        return report
