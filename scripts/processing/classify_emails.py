#!/usr/bin/env python3
"""
Script to classify emails in the database.

Usage:
    python scripts/classify_emails.py [--batch-size N] [--skip-classified]
"""

import argparse
import logging
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.services.classification_service import ClassificationService

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Main function to classify emails"""
    parser = argparse.ArgumentParser(description="Classify emails in database")
    parser.add_argument(
        "--batch-size",
        type=int,
        default=100,
        help="Batch size for classification (default: 100)"
    )
    parser.add_argument(
        "--skip-classified",
        action="store_true",
        help="Skip emails that already have a category"
    )
    parser.add_argument(
        "--database-url",
        type=str,
        default="sqlite:///./mailu.db",
        help="Database connection URL (default: sqlite:///./mailu.db)"
    )
    
    args = parser.parse_args()
    
    try:
        logger.info("Initializing classification service...")
        service = ClassificationService(database_url=args.database_url)
        
        logger.info("Starting email classification...")
        results = service.classify_all_emails(
            batch_size=args.batch_size,
            skip_classified=args.skip_classified,
            show_progress=True
        )
        
        # Print summary
        print("\n" + "="*60)
        print("Classification Complete")
        print("="*60)
        print(f"Total emails: {results['total']}")
        print(f"Successfully classified: {results['classified']}")
        print(f"Failed: {results['failed']}")
        print("\nCategory distribution:")
        for category, count in sorted(results['categories'].items()):
            print(f"  {category}: {count}")
        print("="*60)
        
        return 0
    
    except Exception as e:
        logger.error(f"Error during classification: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
