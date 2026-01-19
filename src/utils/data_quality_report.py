"""
Data Quality Report Generator
Generates markdown reports on data quality metrics
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

from src.utils.data_validator import DataValidator

logger = logging.getLogger(__name__)


class DataQualityReport:
    """Generator for data quality reports"""
    
    def __init__(self, database_url: str = "sqlite:///./mailu.db"):
        """
        Initialize data quality report generator.
        
        Args:
            database_url: Database connection URL
        """
        self.validator = DataValidator(database_url)
        self.database_url = database_url
    
    def generate_report(self, output_file: Optional[str] = None) -> str:
        """
        Generate markdown data quality report.
        
        Args:
            output_file: Optional path to save report (default: data_quality_report.md)
            
        Returns:
            Report content as string
        """
        # Get validation statistics
        stats = self.validator.validate_all_emails()
        
        # Generate report
        report_lines = []
        report_lines.append("# Data Quality Report")
        report_lines.append("")
        report_lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append(f"**Database:** {self.database_url}")
        report_lines.append("")
        report_lines.append("---")
        report_lines.append("")
        
        # Summary
        report_lines.append("## Summary")
        report_lines.append("")
        report_lines.append(f"- **Total Emails:** {stats['total_emails']}")
        report_lines.append(f"- **Valid Emails:** {stats['valid_count']} ({stats.get('success_rate', 0):.1f}%)")
        report_lines.append(f"- **Invalid Emails:** {stats['invalid_count']}")
        report_lines.append("")
        
        # Success Rate
        report_lines.append("### Success Rate")
        report_lines.append("")
        success_rate = stats.get('success_rate', 0)
        if success_rate >= 99:
            report_lines.append(f"✅ **{success_rate:.2f}%** - Excellent")
        elif success_rate >= 95:
            report_lines.append(f"⚠️  **{success_rate:.2f}%** - Good")
        elif success_rate >= 90:
            report_lines.append(f"⚠️  **{success_rate:.2f}%** - Acceptable")
        else:
            report_lines.append(f"❌ **{success_rate:.2f}%** - Needs Improvement")
        report_lines.append("")
        
        # Error Breakdown
        if stats['error_breakdown']:
            report_lines.append("## Error Breakdown")
            report_lines.append("")
            report_lines.append("| Error Type | Count |")
            report_lines.append("|------------|-------|")
            
            # Sort by count descending
            sorted_errors = sorted(
                stats['error_breakdown'].items(),
                key=lambda x: x[1],
                reverse=True
            )
            
            for error_type, count in sorted_errors:
                report_lines.append(f"| {error_type} | {count} |")
            
            report_lines.append("")
        
        # Missing Fields
        if stats['missing_fields']:
            report_lines.append("## Missing Fields")
            report_lines.append("")
            report_lines.append("| Field | Missing Count |")
            report_lines.append("|-------|---------------|")
            
            for field, count in sorted(stats['missing_fields'].items(), key=lambda x: x[1], reverse=True):
                report_lines.append(f"| {field} | {count} |")
            
            report_lines.append("")
        
        # Recommendations
        report_lines.append("## Recommendations")
        report_lines.append("")
        
        if stats['invalid_count'] > 0:
            report_lines.append("### Issues Found")
            report_lines.append("")
            
            if 'Missing body_text' in stats['error_breakdown']:
                report_lines.append("- **Action:** Run `fix_common_issues()` to extract body_text from body_html")
                report_lines.append("")
            
            if 'Invalid from_email' in stats['error_breakdown']:
                report_lines.append("- **Action:** Review and fix invalid email addresses")
                report_lines.append("")
            
            if stats['missing_fields']:
                report_lines.append("- **Action:** Review emails with missing required fields")
                report_lines.append("")
            
            report_lines.append("### Auto-Fix")
            report_lines.append("")
            report_lines.append("Run the following to auto-fix common issues:")
            report_lines.append("")
            report_lines.append("```python")
            report_lines.append("from src.utils.data_validator import DataValidator")
            report_lines.append("")
            report_lines.append("validator = DataValidator()")
            report_lines.append("stats = validator.fix_common_issues()")
            report_lines.append("print(stats)")
            report_lines.append("```")
            report_lines.append("")
        else:
            report_lines.append("✅ No issues found! Data quality is excellent.")
            report_lines.append("")
        
        # Invalid Emails Sample
        if stats['invalid_emails']:
            report_lines.append("## Invalid Emails Sample")
            report_lines.append("")
            report_lines.append("(Showing first 20 invalid emails)")
            report_lines.append("")
            
            sample_count = 0
            for gmail_id, errors in list(stats['invalid_emails'].items())[:20]:
                report_lines.append(f"### Email: {gmail_id}")
                report_lines.append("")
                report_lines.append("**Errors:**")
                for error in errors:
                    report_lines.append(f"- {error}")
                report_lines.append("")
                
                sample_count += 1
                if sample_count >= 20:
                    break
            
            if len(stats['invalid_emails']) > 20:
                report_lines.append(f"*... and {len(stats['invalid_emails']) - 20} more*")
                report_lines.append("")
        
        # Footer
        report_lines.append("---")
        report_lines.append("")
        report_lines.append(f"*Report generated by MailU Data Quality Report Generator*")
        
        report_content = "\n".join(report_lines)
        
        # Save to file if specified
        if output_file:
            output_path = Path(output_file)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(report_content, encoding='utf-8')
            logger.info(f"Report saved to {output_path}")
        
        return report_content
