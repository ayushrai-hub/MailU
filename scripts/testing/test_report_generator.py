#!/usr/bin/env python3
"""
Test script for ReportGenerator new features.

Demonstrates:
- Weekly digest generation
- Monthly report generation
- Category deep dive reports
- AI summary generation
- HTML export
- Summary report generation (markdown-based)
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta, timezone

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.db.database import get_engine, get_session_local
from src.reports.report_generator import ReportGenerator
from src.reports.export_service import ExportService
from src.models.email_models import Email

def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")


def test_weekly_digest(engine, SessionLocal):
    """Test weekly digest generation."""
    print_section("📅 WEEKLY DIGEST GENERATION")
    
    session = SessionLocal()
    try:
        # Initialize report generator
        generator = ReportGenerator(session)
        
        print("Generating weekly digest (last 7 days)...")
        print("-" * 70)
        
        # Generate weekly digest
        report = generator.generate_weekly_digest()
        
        print(f"✅ Weekly digest generated!")
        print(f"   Length: {len(report):,} characters")
        print(f"   Lines: {report.count(chr(10)) + 1}")
        
        # Preview first 500 characters
        print("\n📄 Preview (first 500 characters):")
        print("-" * 70)
        print(report[:500] + "...")
        print("-" * 70)
        
        # Save to file
        output_path = Path("reports/weekly_digest.md")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"\n💾 Saved to: {output_path}")
        
        return report, output_path
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None, None
    finally:
        session.close()


def test_monthly_report(engine, SessionLocal):
    """Test monthly report generation."""
    print_section("📆 MONTHLY REPORT GENERATION")
    
    session = SessionLocal()
    try:
        # Initialize report generator
        generator = ReportGenerator(session)
        
        print("Generating monthly report (last 30 days)...")
        print("-" * 70)
        
        # Generate monthly report
        report = generator.generate_monthly_report()
        
        print(f"✅ Monthly report generated!")
        print(f"   Length: {len(report):,} characters")
        print(f"   Lines: {report.count(chr(10)) + 1}")
        
        # Preview first 500 characters
        print("\n📄 Preview (first 500 characters):")
        print("-" * 70)
        print(report[:500] + "...")
        print("-" * 70)
        
        # Save to file
        output_path = Path("reports/monthly_report.md")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"\n💾 Saved to: {output_path}")
        
        return report, output_path
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None, None
    finally:
        session.close()


def test_category_deep_dive(engine, SessionLocal):
    """Test category deep dive report."""
    print_section("🔍 CATEGORY DEEP DIVE REPORT")
    
    session = SessionLocal()
    try:
        # Get available categories
        categories = session.query(Email.category).distinct().filter(
            Email.category.isnot(None)
        ).limit(5).all()
        
        if not categories:
            print("⚠️  No categories found in database. Skipping category deep dive.")
            return None, None
        
        # Use first category
        category = categories[0][0]
        print(f"Generating deep dive report for category: '{category}'")
        print("-" * 70)
        
        # Initialize report generator
        generator = ReportGenerator(session)
        
        # Generate category deep dive
        report = generator.generate_category_deep_dive_report(category)
        
        print(f"✅ Category deep dive generated!")
        print(f"   Length: {len(report):,} characters")
        print(f"   Lines: {report.count(chr(10)) + 1}")
        
        # Preview first 500 characters
        print("\n📄 Preview (first 500 characters):")
        print("-" * 70)
        print(report[:500] + "...")
        print("-" * 70)
        
        # Save to file
        output_path = Path(f"reports/category_{category}_deep_dive.md")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"\n💾 Saved to: {output_path}")
        
        return report, output_path
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None, None
    finally:
        session.close()


def test_summary_report(engine, SessionLocal):
    """Test summary report generation (markdown-based)."""
    print_section("📊 SUMMARY REPORT GENERATION")
    
    session = SessionLocal()
    try:
        # Initialize report generator
        generator = ReportGenerator(session)
        
        # Generate for last 7 days
        end_date = datetime.now(timezone.utc)
        start_date = end_date - timedelta(days=7)
        
        print(f"Generating summary report from {start_date.date()} to {end_date.date()}...")
        print("-" * 70)
        
        # Generate summary report (with AI summary if available)
        report = generator.generate_summary_report(
            start_date=start_date,
            end_date=end_date,
            include_ai_summary=True
        )
        
        print(f"✅ Summary report generated!")
        print(f"   Length: {len(report):,} characters")
        print(f"   Lines: {report.count(chr(10)) + 1}")
        print(f"   Includes AI summary: {'Yes' if 'Executive Summary' in report else 'No (Ollama not available)'}")
        
        # Preview first 500 characters
        print("\n📄 Preview (first 500 characters):")
        print("-" * 70)
        print(report[:500] + "...")
        print("-" * 70)
        
        # Save to file
        output_path = Path("reports/summary_report.md")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"\n💾 Saved to: {output_path}")
        
        return report, output_path
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None, None
    finally:
        session.close()


def test_html_export(markdown_content: str, output_name: str):
    """Test HTML export functionality."""
    print_section(f"🌐 HTML EXPORT - {output_name}")
    
    try:
        export_service = ExportService()
        
        print(f"Converting markdown to HTML...")
        print("-" * 70)
        
        # Export to HTML
        output_path = Path(f"reports/{output_name}.html")
        html_content = export_service.export_html(
            markdown_content=markdown_content,
            output_path=str(output_path)
        )
        
        print(f"✅ HTML export successful!")
        print(f"   HTML length: {len(html_content):,} characters")
        print(f"   Saved to: {output_path}")
        
        # Check if markdown package was used
        if "markdown" in str(type(export_service.export_html)):
            print(f"   Using: markdown library")
        else:
            print(f"   Using: basic HTML wrapper")
        
        return html_content, output_path
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None, None


def main():
    """Main test function."""
    print("\n" + "="*70)
    print("  REPORT GENERATOR TEST SCRIPT")
    print("  Testing New Features: Weekly Digest, Monthly Report, etc.")
    print("="*70)
    
    # Check database
    print("\n🔍 Checking database connection...")
    try:
        engine = get_engine()
        SessionLocal = get_session_local(engine)
        
        session = SessionLocal()
        email_count = session.query(Email).count()
        session.close()
        
        print(f"✅ Database connected")
        print(f"   Total emails in database: {email_count:,}")
        
        if email_count == 0:
            print("\n⚠️  WARNING: No emails found in database!")
            print("   Please run email sync first to populate the database.")
            return
        
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return
    
    # Create reports directory
    Path("reports").mkdir(exist_ok=True)
    
    # Run tests
    results = {}
    
    # Test 1: Weekly Digest
    weekly_report, weekly_path = test_weekly_digest(engine, SessionLocal)
    if weekly_report:
        results["weekly"] = weekly_report
    
    # Test 2: Monthly Report
    monthly_report, monthly_path = test_monthly_report(engine, SessionLocal)
    if monthly_report:
        results["monthly"] = monthly_report
    
    # Test 3: Category Deep Dive
    category_report, category_path = test_category_deep_dive(engine, SessionLocal)
    if category_report:
        results["category"] = category_report
    
    # Test 4: Summary Report
    summary_report, summary_path = test_summary_report(engine, SessionLocal)
    if summary_report:
        results["summary"] = summary_report
    
    # Test 5: HTML Export (for weekly digest)
    if weekly_report:
        html_content, html_path = test_html_export(weekly_report, "weekly_digest")
        if html_content:
            results["html"] = html_content
    
    # Summary
    print_section("📋 TEST SUMMARY")
    
    print("Generated Reports:")
    for key, report in results.items():
        if key != "html":
            print(f"  ✅ {key.title()}: {len(report):,} characters")
    
    if "html" in results:
        print(f"  ✅ HTML Export: {len(results['html']):,} characters")
    
    print(f"\n📁 All reports saved to: reports/")
    print(f"\n✅ All tests completed!")


if __name__ == "__main__":
    main()