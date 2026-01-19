#!/usr/bin/env python3
"""
Data Validation Test Script
Tests data validation and generates quality reports
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.utils.data_validator import DataValidator
from src.utils.data_quality_report import DataQualityReport

def main():
    """Run data validation tests"""
    print("="*70)
    print("DATA VALIDATION TEST")
    print("="*70)
    
    # Test validator
    print("\n📊 Running Data Validation...")
    validator = DataValidator()
    stats = validator.validate_all_emails()
    
    print(f"\n📊 Data Quality Report:")
    print(f"  Total emails: {stats['total_emails']}")
    print(f"  Valid: {stats['valid_count']} ({stats.get('success_rate', 0):.1f}%)")
    print(f"  Invalid: {stats['invalid_count']}")
    
    if stats['invalid_count'] > 0:
        print(f"\n  Error breakdown:")
        for error_type, count in list(stats['error_breakdown'].items())[:5]:
            print(f"    - {error_type}: {count}")
        
        if stats['missing_fields']:
            print(f"\n  Missing fields:")
            for field, count in stats['missing_fields'].items():
                print(f"    - {field}: {count} missing")
    
    # Generate report
    print("\n📄 Generating quality report...")
    report_gen = DataQualityReport()
    report = report_gen.generate_report('data_quality_report.md')
    print("✅ Quality report saved to data_quality_report.md")
    
    # Option to fix issues
    if stats['invalid_count'] > 0:
        print("\n🔧 Would you like to auto-fix common issues?")
        print("   Run: validator.fix_common_issues()")
        response = input("   Auto-fix now? (y/n): ").strip().lower()
        if response == 'y':
            print("\n🔧 Fixing common issues...")
            fix_stats = validator.fix_common_issues()
            print(f"   ✅ Fixed {fix_stats['emails_fixed']} emails")
            print(f"   - Body text extracted: {fix_stats['body_text_extracted']}")
            print(f"   - HTML cleaned: {fix_stats['html_cleaned']}")
            print(f"   - Whitespace normalized: {fix_stats['whitespace_normalized']}")
            
            # Re-validate after fixes
            print("\n📊 Re-validating after fixes...")
            new_stats = validator.validate_all_emails()
            print(f"   Valid: {new_stats['valid_count']} ({new_stats.get('success_rate', 0):.1f}%)")
    
    print("\n" + "="*70)
    print("✅ Validation complete!")
    print("="*70)

if __name__ == "__main__":
    main()
