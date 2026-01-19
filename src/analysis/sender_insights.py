"""
Sender Insights Report Generator for Email Intelligence System.

This module generates markdown reports with sender analytics and insights.
"""

import logging
from typing import Dict, List
from datetime import datetime
from pathlib import Path

from src.analysis.sender_analyzer import SenderAnalyzer

logger = logging.getLogger(__name__)


class SenderInsights:
    """Generate sender analytics reports."""
    
    def __init__(self, sender_analyzer: SenderAnalyzer):
        """
        Initialize SenderInsights with SenderAnalyzer.
        
        Args:
            sender_analyzer: SenderAnalyzer instance
        """
        self.sender_analyzer = sender_analyzer
        logger.info("SenderInsights initialized")
    
    def generate_sender_report(self, output_path: str = "reports/sender_analytics.md") -> str:
        """
        Generate markdown report with sender analytics.
        
        Args:
            output_path: Path to save the report file
            
        Returns:
            Generated report content as string
        """
        logger.info(f"Generating sender report: {output_path}")
        
        # Analyze all senders
        analysis = self.sender_analyzer.analyze_all_senders()
        
        # Get frequent senders
        frequent_senders = self.sender_analyzer.get_frequent_senders(limit=20)
        
        # Generate report
        report_lines = []
        
        # Header
        report_lines.append("# Sender Analytics Report")
        report_lines.append(f"\n**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        report_lines.append("---\n")
        
        # Summary
        report_lines.append("## Summary")
        report_lines.append(f"- **Total Senders:** {analysis['total_senders']}")
        report_lines.append(f"- **Total Emails:** {analysis['total_emails']}")
        report_lines.append(f"- **Top Senders Analyzed:** {len(frequent_senders)}\n")
        
        # Sender Categories
        report_lines.append("## Sender Categories")
        report_lines.append("\nDistribution of senders by detected category:\n")
        
        category_dist = analysis.get('sender_categories', {})
        for category, count in sorted(category_dist.items(), key=lambda x: x[1], reverse=True):
            report_lines.append(f"- **{category.capitalize()}:** {count} senders")
        report_lines.append("")
        
        # Top Senders
        report_lines.append("## Top Senders")
        report_lines.append("\nMost frequent email senders:\n")
        
        for idx, sender in enumerate(frequent_senders[:20], 1):
            report_lines.append(f"### {idx}. {sender['email']}")
            report_lines.append(f"- **Emails:** {sender['email_count']} ({sender['percentage']}%)")
            report_lines.append(f"- **Category:** {sender['category'].capitalize()}")
            
            metrics = sender.get('metrics', {})
            if metrics:
                freq = metrics.get('email_frequency', {})
                if freq:
                    report_lines.append(f"- **Frequency:** {freq.get('per_day', 0):.2f} emails/day")
                
                date_range = metrics.get('date_range', {})
                if date_range:
                    report_lines.append(f"- **Date Range:** {date_range.get('first_email', 'N/A')} to {date_range.get('last_email', 'N/A')}")
                
                cat_dist = metrics.get('category_distribution', {})
                if cat_dist:
                    top_category = max(cat_dist.items(), key=lambda x: x[1])[0] if cat_dist else None
                    if top_category:
                        report_lines.append(f"- **Primary Category:** {top_category}")
                
                trend = metrics.get('email_volume_trend', 0)
                if trend:
                    trend_arrow = "📈" if trend > 0 else "📉" if trend < 0 else "➡️"
                    report_lines.append(f"- **Trend:** {trend_arrow} {abs(trend):.1f}%")
            
            report_lines.append("")
        
        # Category Analysis
        report_lines.append("## Category Analysis")
        report_lines.append("\n### Senders by Category\n")
        
        categories = ['professor', 'service', 'company', 'newsletter', 'personal']
        for category in categories:
            senders = self.sender_analyzer.get_senders_by_category(category)
            if senders:
                report_lines.append(f"#### {category.capitalize()} ({len(senders)} senders)")
                # Show top 5 senders in this category
                category_sender_data = [
                    s for s in frequent_senders 
                    if s['category'] == category
                ][:5]
                
                for sender in category_sender_data:
                    report_lines.append(f"- {sender['email']} ({sender['email_count']} emails)")
                report_lines.append("")
        
        # Insights
        report_lines.append("## Insights")
        report_lines.append("\n### Key Findings\n")
        
        # Calculate insights
        if frequent_senders:
            top_sender = frequent_senders[0]
            report_lines.append(f"- **Most Active Sender:** {top_sender['email']} with {top_sender['email_count']} emails ({top_sender['percentage']}% of total)")
            
            # Category with most emails
            category_email_counts = {}
            for sender in frequent_senders:
                cat = sender['category']
                count = sender['email_count']
                category_email_counts[cat] = category_email_counts.get(cat, 0) + count
            
            if category_email_counts:
                top_category = max(category_email_counts.items(), key=lambda x: x[1])
                report_lines.append(f"- **Dominant Category:** {top_category[0].capitalize()} with {top_category[1]} emails")
        
        report_lines.append("\n---\n")
        report_lines.append(f"*Report generated by MailU Email Intelligence System*\n")
        
        # Join lines
        report_content = "\n".join(report_lines)
        
        # Save to file
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(report_content, encoding='utf-8')
        
        logger.info(f"Sender report saved to: {output_path}")
        return report_content