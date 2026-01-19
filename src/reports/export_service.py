"""
Export Service - Export reports in various formats (Markdown, CSV, PDF).

This module provides functionality to export generated reports and email data
in multiple formats for external use.
"""

import logging
import io
from typing import List, Dict, Optional, Any
from pathlib import Path
from datetime import datetime
import csv

import pandas as pd

from src.models.email_models import Email

logger = logging.getLogger(__name__)


class ExportService:
    """Service for exporting reports and email data in various formats."""
    
    def __init__(self):
        """Initialize export service."""
        pass
    
    def export_markdown(
        self,
        report_content: str,
        output_path: Optional[str] = None
    ) -> bytes:
        """
        Export report as Markdown file.
        
        Args:
            report_content: Markdown report content
            output_path: Optional file path to save (if None, returns bytes)
            
        Returns:
            Bytes content of markdown file
        """
        try:
            markdown_bytes = report_content.encode('utf-8')
            
            if output_path:
                path = Path(output_path)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(markdown_bytes)
                logger.info(f"Markdown report exported to: {output_path}")
            
            return markdown_bytes
            
        except Exception as e:
            logger.error(f"Failed to export markdown: {e}", exc_info=True)
            raise RuntimeError(f"Markdown export failed: {e}") from e
    
    def export_csv(
        self,
        emails: List[Email],
        output_path: Optional[str] = None,
        include_body: bool = False
    ) -> bytes:
        """
        Export email list as CSV file.
        
        Args:
            emails: List of Email objects to export
            output_path: Optional file path to save (if None, returns bytes)
            include_body: Whether to include email body text (may make file large)
            
        Returns:
            Bytes content of CSV file
        """
        try:
            if not emails:
                logger.warning("No emails provided for CSV export")
                return b""  # Return empty CSV
            
            # Prepare data for DataFrame
            rows = []
            for email in emails:
                row = {
                    "id": email.id,
                    "gmail_id": email.gmail_id,
                    "thread_id": email.thread_id or "",
                    "subject": email.subject or "",
                    "from_name": email.from_name or "",
                    "from_email": email.from_email or "",
                    "to_emails": str(email.to_emails) if email.to_emails else "",
                    "cc_emails": str(email.cc_emails) if email.cc_emails else "",
                    "date": email.date.isoformat() if email.date else "",
                    "category": email.category or "",
                    "category_confidence": email.category_confidence or 0,
                    "read": email.read,
                    "starred": email.starred,
                    "has_attachments": email.has_attachments,
                    "gmail_link": email.gmail_link or "",
                    "created_at": email.created_at.isoformat() if email.created_at else "",
                }
                
                if include_body:
                    row["body_text"] = email.body_text or ""
                    row["summary"] = email.summary or ""
                
                rows.append(row)
            
            # Create DataFrame
            df = pd.DataFrame(rows)
            
            # Export to CSV
            csv_buffer = io.StringIO()
            df.to_csv(csv_buffer, index=False, encoding='utf-8')
            csv_bytes = csv_buffer.getvalue().encode('utf-8')
            
            if output_path:
                path = Path(output_path)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(csv_bytes)
                logger.info(f"CSV report exported to: {output_path}")
            
            return csv_bytes
            
        except Exception as e:
            logger.error(f"Failed to export CSV: {e}", exc_info=True)
            raise RuntimeError(f"CSV export failed: {e}") from e
    
    def export_pdf(
        self,
        markdown_content: str,
        output_path: Optional[str] = None
    ) -> Optional[bytes]:
        """
        Export markdown report as PDF file.
        
        Args:
            markdown_content: Markdown content to convert
            output_path: Optional file path to save (if None, returns bytes)
            
        Returns:
            Bytes content of PDF file, or None if PDF generation fails
            
        Note:
            PDF export requires markdown-pdf or weasyprint.
            This is an optional feature and may not be available.
        """
        try:
            # Try markdown-pdf first (if available)
            try:
                import markdown
                import markdown_pdf
                
                # Convert markdown to HTML
                md = markdown.Markdown(extensions=['extra', 'codehilite'])
                html_content = md.convert(markdown_content)
                
                # Generate PDF
                pdf_bytes = markdown_pdf.MarkdownPdf().generate(html_content)
                
                if output_path:
                    path = Path(output_path)
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(pdf_bytes)
                    logger.info(f"PDF report exported to: {output_path}")
                
                return pdf_bytes
                
            except ImportError:
                # Try weasyprint as alternative
                try:
                    from weasyprint import HTML
                    import markdown
                    
                    # Convert markdown to HTML
                    md = markdown.Markdown(extensions=['extra', 'codehilite'])
                    html_content = md.convert(markdown_content)
                    
                    # Generate PDF
                    pdf_bytes = HTML(string=html_content).write_pdf()
                    
                    if output_path:
                        path = Path(output_path)
                        path.parent.mkdir(parents=True, exist_ok=True)
                        path.write_bytes(pdf_bytes)
                        logger.info(f"PDF report exported to: {output_path}")
                    
                    return pdf_bytes
                    
                except ImportError:
                    logger.warning(
                        "PDF export not available. Install markdown-pdf or weasyprint: "
                        "uv pip install markdown-pdf  or  uv pip install weasyprint"
                    )
                    return None
        
        except Exception as e:
            logger.warning(f"PDF export failed: {e}")
            return None
    
    def export_action_items_csv(
        self,
        action_items: List[Any],  # List[ActionItem] but avoid circular import
        output_path: Optional[str] = None
    ) -> bytes:
        """
        Export action items as CSV.
        
        Args:
            action_items: List of ActionItem objects
            output_path: Optional file path to save
            
        Returns:
            Bytes content of CSV file
        """
        try:
            rows = []
            for item in action_items:
                rows.append({
                    "title": item.title,
                    "description": item.description,
                    "priority": item.priority,
                    "due_date": item.due_date or "",
                    "source_email": item.source_email.subject if item.source_email else "",
                    "source_from": item.source_email.from_email if item.source_email else ""
                })
            
            df = pd.DataFrame(rows)
            
            csv_buffer = io.StringIO()
            df.to_csv(csv_buffer, index=False, encoding='utf-8')
            csv_bytes = csv_buffer.getvalue().encode('utf-8')
            
            if output_path:
                path = Path(output_path)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(csv_bytes)
                logger.info(f"Action items CSV exported to: {output_path}")
            
            return csv_bytes
            
        except Exception as e:
            logger.error(f"Failed to export action items CSV: {e}", exc_info=True)
            raise RuntimeError(f"Action items CSV export failed: {e}") from e
    
    def export_html(
        self,
        markdown_content: str,
        output_path: Optional[str] = None
    ) -> str:
        """
        Convert markdown report to HTML.
        
        Args:
            markdown_content: Markdown content to convert
            output_path: Optional file path to save (if None, returns HTML string)
            
        Returns:
            HTML content as string
        """
        try:
            import markdown
            html = markdown.markdown(markdown_content, extensions=['tables', 'fenced_code'])
            
            # Wrap in HTML template
            html_template = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Email Intelligence Report</title>
    <style>
        body {{ 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif; 
            max-width: 900px; 
            margin: 40px auto; 
            padding: 0 20px; 
            line-height: 1.6; 
            color: #333;
            background-color: #f5f5f5;
        }}
        .container {{
            background-color: white;
            padding: 40px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h1 {{ 
            color: #1f77b4; 
            border-bottom: 2px solid #1f77b4; 
            padding-bottom: 10px;
            margin-top: 0;
        }}
        h2 {{ 
            color: #333; 
            margin-top: 30px;
            border-bottom: 1px solid #eee;
            padding-bottom: 8px;
        }}
        h3 {{
            color: #555;
            margin-top: 20px;
        }}
        table {{ 
            border-collapse: collapse; 
            width: 100%; 
            margin: 20px 0;
            font-size: 14px;
        }}
        th, td {{ 
            border: 1px solid #ddd; 
            padding: 12px; 
            text-align: left; 
        }}
        th {{ 
            background-color: #f2f2f2; 
            font-weight: bold;
        }}
        tr:nth-child(even) {{
            background-color: #f9f9f9;
        }}
        code {{ 
            background-color: #f4f4f4; 
            padding: 2px 6px; 
            border-radius: 3px;
            font-family: 'Monaco', 'Courier New', monospace;
        }}
        a {{ 
            color: #1f77b4; 
            text-decoration: none; 
        }}
        a:hover {{ 
            text-decoration: underline; 
        }}
        hr {{ 
            border: none; 
            border-top: 1px solid #eee; 
            margin: 30px 0; 
        }}
        ul, ol {{
            margin: 10px 0;
            padding-left: 30px;
        }}
        li {{
            margin: 5px 0;
        }}
    </style>
</head>
<body>
    <div class="container">
{html}
    </div>
</body>
</html>"""
            
            html_content = html_template
            
            if output_path:
                path = Path(output_path)
                path.parent.mkdir(parents=True, exist_ok=True)
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(html_content)
                logger.info(f"HTML report exported to: {output_path}")
            
            return html_content
        
        except ImportError:
            logger.warning("markdown package not installed, returning plain markdown")
            # Return basic HTML wrapper if markdown is not available
            basic_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Email Intelligence Report</title>
</head>
<body>
<pre>{markdown_content}</pre>
</body>
</html>"""
            
            if output_path:
                path = Path(output_path)
                path.parent.mkdir(parents=True, exist_ok=True)
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(basic_html)
            
            return basic_html
        except Exception as e:
            logger.error(f"Failed to export HTML: {e}", exc_info=True)
            raise RuntimeError(f"HTML export failed: {e}") from e