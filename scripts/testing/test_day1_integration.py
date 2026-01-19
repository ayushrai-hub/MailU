#!/usr/bin/env python3
"""
Day 1 Integration Test
Tests the full flow: Gmail API → Fetch Emails → Parse → Verify Structure

This script:
1. Authenticates with Gmail API
2. Fetches 10 emails
3. Parses all emails
4. Verifies parsed output structure
5. Compares with expected schema
"""

import sys
import json
import logging
from pathlib import Path
from typing import Dict, List

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.services.gmail_service import GmailService
from src.parsers.email_parser import EmailParser

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def verify_email_structure(email_data: Dict) -> tuple[bool, List[str]]:
    """
    Verify that parsed email matches expected schema
    
    Returns:
        (is_valid, list_of_issues)
    """
    required_fields = [
        'gmail_id',
        'thread_id',
        'subject',
        'from_email',
        'from_name',
        'to_email',
        'to_emails',
        'date',
        'date_parsed',
        'body_text',
        'body_html',
        'snippet',
        'labels',
        'attachments',
        'headers',
        'thread_info'
    ]
    
    issues = []
    is_valid = True
    
    # Check required fields
    for field in required_fields:
        if field not in email_data:
            issues.append(f"Missing required field: {field}")
            is_valid = False
    
    # Verify field types
    if 'gmail_id' in email_data and not isinstance(email_data['gmail_id'], str):
        issues.append(f"gmail_id should be str, got {type(email_data['gmail_id'])}")
        is_valid = False
    
    if 'attachments' in email_data and not isinstance(email_data['attachments'], list):
        issues.append(f"attachments should be list, got {type(email_data['attachments'])}")
        is_valid = False
    
    if 'labels' in email_data and not isinstance(email_data['labels'], list):
        issues.append(f"labels should be list, got {type(email_data['labels'])}")
        is_valid = False
    
    if 'headers' in email_data and not isinstance(email_data['headers'], dict):
        issues.append(f"headers should be dict, got {type(email_data['headers'])}")
        is_valid = False
    
    if 'thread_info' in email_data and not isinstance(email_data['thread_info'], dict):
        issues.append(f"thread_info should be dict, got {type(email_data['thread_info'])}")
        is_valid = False
    
    # Check thread_info structure
    if 'thread_info' in email_data:
        thread_info = email_data['thread_info']
        required_thread_fields = ['thread_id', 'message_id', 'in_reply_to', 'references']
        for field in required_thread_fields:
            if field not in thread_info:
                issues.append(f"thread_info missing field: {field}")
                is_valid = False
    
    return is_valid, issues


def main():
    """Run Day 1 integration test"""
    logger.info("=" * 60)
    logger.info("Day 1 Integration Test: Gmail API → Parse → Verify")
    logger.info("=" * 60)
    
    # Step 1: Initialize Gmail Service
    logger.info("\n[Step 1] Initializing Gmail Service...")
    try:
        gmail_service = GmailService(token_path="token.json")
        logger.info("✓ Gmail Service initialized successfully")
    except Exception as e:
        logger.error(f"✗ Failed to initialize Gmail Service: {e}")
        return 1
    
    # Step 2: Fetch 10 emails
    logger.info("\n[Step 2] Fetching 10 emails from Gmail...")
    try:
        parsed_emails = gmail_service.fetch_and_parse_emails(
            max_emails=10,
            batch_size=10
        )
        logger.info(f"✓ Successfully fetched and parsed {len(parsed_emails)} emails")
    except Exception as e:
        logger.error(f"✗ Failed to fetch emails: {e}")
        logger.exception(e)
        return 1
    
    if not parsed_emails:
        logger.warning("⚠ No emails found to parse")
        return 1
    
    # Step 3: Verify parsed email structures
    logger.info("\n[Step 3] Verifying parsed email structures...")
    verification_results = []
    
    for i, email in enumerate(parsed_emails, 1):
        is_valid, issues = verify_email_structure(email)
        verification_results.append({
            'email_id': email.get('gmail_id', 'unknown'),
            'subject': email.get('subject', 'N/A')[:50],
            'is_valid': is_valid,
            'issues': issues
        })
        
        status = "✓" if is_valid else "✗"
        logger.info(f"{status} Email {i}/{len(parsed_emails)}: {email.get('gmail_id', 'unknown')[:20]}... "
                   f"Subject: {email.get('subject', 'N/A')[:50]}")
        
        if issues:
            for issue in issues:
                logger.warning(f"  └─ Issue: {issue}")
    
    # Step 4: Summary
    logger.info("\n[Step 4] Integration Test Summary")
    logger.info("=" * 60)
    
    valid_count = sum(1 for r in verification_results if r['is_valid'])
    total_count = len(verification_results)
    
    logger.info(f"Total emails processed: {total_count}")
    logger.info(f"Valid structures: {valid_count}")
    logger.info(f"Invalid structures: {total_count - valid_count}")
    
    # Step 5: Show sample parsed email structure
    if parsed_emails:
        logger.info("\n[Step 5] Sample Parsed Email Structure:")
        logger.info("=" * 60)
        sample = parsed_emails[0]
        sample_display = {
            'gmail_id': sample.get('gmail_id', 'N/A'),
            'thread_id': sample.get('thread_id', 'N/A'),
            'subject': sample.get('subject', 'N/A')[:50],
            'from_email': sample.get('from_email', 'N/A')[:30],
            'from_name': sample.get('from_name', 'N/A')[:30],
            'to_emails_count': len(sample.get('to_emails', [])),
            'date': sample.get('date', 'N/A')[:30],
            'body_text_length': len(sample.get('body_text', '')),
            'body_html_length': len(sample.get('body_html', '')),
            'attachments_count': len(sample.get('attachments', [])),
            'labels_count': len(sample.get('labels', [])),
            'has_headers': bool(sample.get('headers')),
            'has_thread_info': bool(sample.get('thread_info'))
        }
        
        for key, value in sample_display.items():
            logger.info(f"  {key}: {value}")
        
        # Show thread_info structure
        if sample.get('thread_info'):
            logger.info("\n  Thread Info:")
            for key, value in sample['thread_info'].items():
                display_value = str(value)[:50] if value else 'None'
                logger.info(f"    {key}: {display_value}")
    
    # Final result
    logger.info("\n" + "=" * 60)
    if valid_count == total_count and total_count > 0:
        logger.info("✅ INTEGRATION TEST PASSED")
        logger.info(f"All {total_count} emails parsed correctly with valid structure")
        return 0
    else:
        logger.error("❌ INTEGRATION TEST FAILED")
        logger.error(f"{total_count - valid_count} out of {total_count} emails have structural issues")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
