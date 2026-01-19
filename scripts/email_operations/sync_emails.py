#!/usr/bin/env python3
"""
Email Sync Script
Syncs emails from Gmail to local database
"""

import sys
import argparse
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.services.email_sync_service import EmailSyncService
from dotenv import load_dotenv
import os

load_dotenv()


def main():
    parser = argparse.ArgumentParser(description='Sync emails from Gmail to database')
    parser.add_argument('--max', type=int, default=None, help='Maximum number of emails to sync (default: all)')
    parser.add_argument('--batch-size', type=int, default=100, help='Batch size for progress reporting (default: 100)')
    parser.add_argument('--query', type=str, default=None, help='Gmail search query (e.g., "from:example@gmail.com")')
    parser.add_argument('--no-skip', action='store_true', help='Do not skip existing emails (re-sync all)')
    
    args = parser.parse_args()
    
    print("="*60)
    print("Email Sync Service")
    print("="*60)
    print(f"\nConfiguration:")
    print(f"  Max emails: {args.max or 'All'}")
    print(f"  Batch size: {args.batch_size}")
    print(f"  Query: {args.query or 'None'}")
    print(f"  Skip existing: {not args.no_skip}")
    print()
    
    # Get database URL from environment
    database_url = os.getenv("DATABASE_URL", "sqlite:///./mailu.db")
    
    # Initialize sync service
    sync_service = EmailSyncService(database_url=database_url)
    
    # Get current stats
    print("Current database stats:")
    stats = sync_service.get_sync_stats()
    print(f"  Total emails: {stats['total_emails']}")
    print(f"  Total attachments: {stats['total_attachments']}")
    print()
    
    # Run sync
    try:
        result = sync_service.sync_emails(
            max_emails=args.max,
            batch_size=args.batch_size,
            query=args.query,
            skip_existing=not args.no_skip
        )
        
        print("\n" + "="*60)
        print("Sync Results")
        print("="*60)
        print(f"  Total fetched: {result['total_fetched']}")
        print(f"  Stored: {result['stored']}")
        print(f"  Skipped: {result['skipped']}")
        print(f"  Errors: {result['errors']}")
        print()
        
        # Get updated stats
        new_stats = sync_service.get_sync_stats()
        print("Updated database stats:")
        print(f"  Total emails: {new_stats['total_emails']}")
        print(f"  Total attachments: {new_stats['total_attachments']}")
        print("="*60)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Sync interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error during sync: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
