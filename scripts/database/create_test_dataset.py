#!/usr/bin/env python3
"""
Script to create a test dataset from database emails for manual labeling.

Usage:
    python scripts/create_test_dataset.py [--sample-size N] [--output PATH]
"""

import argparse
import json
import logging
import random
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.db.database import get_engine, get_session_local
from src.models.email_models import Email

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Main function to create test dataset"""
    parser = argparse.ArgumentParser(
        description="Create test dataset from database emails"
    )
    parser.add_argument(
        "--sample-size",
        type=int,
        default=100,
        help="Number of emails to sample (default: 100)"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="test_data/labeled_emails.json",
        help="Output file path (default: test_data/labeled_emails.json)"
    )
    parser.add_argument(
        "--database-url",
        type=str,
        default="sqlite:///./mailu.db",
        help="Database connection URL (default: sqlite:///./mailu.db)"
    )
    
    args = parser.parse_args()
    
    try:
        logger.info("Connecting to database...")
        engine = get_engine(args.database_url)
        SessionLocal = get_session_local(engine)
        session = SessionLocal()
        
        try:
            # Get all emails
            all_emails = session.query(Email).all()
            
            if not all_emails:
                logger.error("No emails found in database")
                return 1
            
            # Sample emails
            sample_size = min(args.sample_size, len(all_emails))
            sample_emails = random.sample(all_emails, sample_size)
            
            logger.info(f"Sampling {sample_size} emails from {len(all_emails)} total")
            
            # Create dataset structure
            dataset = []
            for email in sample_emails:
                dataset.append({
                    "email_id": email.gmail_id,
                    "true_category": None,  # To be filled manually
                    "email_data": {
                        "subject": email.subject or "",
                        "body_text": email.body_text or "",
                        "from_email": email.from_email or ""
                    }
                })
            
            # Save to file
            output_path = Path(args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w') as f:
                json.dump(dataset, f, indent=2)
            
            logger.info(f"Created dataset with {len(dataset)} emails at {output_path}")
            logger.info("Please manually label the 'true_category' field for each email")
            logger.info("Categories: authentication, academic, promotional, newsletter, meeting, certification, transactional, spam, general")
            
            return 0
        
        finally:
            session.close()
    
    except Exception as e:
        logger.error(f"Error creating test dataset: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
