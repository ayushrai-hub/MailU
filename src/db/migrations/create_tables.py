#!/usr/bin/env python3
"""
Database migration script
Creates all database tables and initializes default data
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from src.models.email_models import (
    Base, Email, Attachment, Thread, Category, SearchHistory
)
from src.db.database import get_engine, get_session_local, init_database
from dotenv import load_dotenv
import os
import logging

load_dotenv()

logger = logging.getLogger(__name__)


def create_default_categories(session):
    """Create default email categories"""
    default_categories = [
        {"name": "academic", "color": "#4CAF50", "icon": "📚", "keywords": ["assignment", "homework", "exam", "course", "university", "college"]},
        {"name": "promotional", "color": "#FF9800", "icon": "🎯", "keywords": ["sale", "discount", "offer", "deal", "promotion"]},
        {"name": "authentication", "color": "#2196F3", "icon": "🔐", "keywords": ["verification", "code", "otp", "password", "login", "security"]},
        {"name": "newsletter", "color": "#9C27B0", "icon": "📰", "keywords": ["newsletter", "subscribe", "unsubscribe", "weekly", "monthly"]},
        {"name": "meeting", "color": "#F44336", "icon": "📅", "keywords": ["meeting", "calendar", "appointment", "schedule", "zoom", "teams"]},
        {"name": "certification", "color": "#00BCD4", "icon": "🏆", "keywords": ["certificate", "certification", "certified", "diploma", "credential"]},
        {"name": "transactional", "color": "#8BC34A", "icon": "💳", "keywords": ["receipt", "invoice", "order", "payment", "transaction", "purchase"]},
        {"name": "payments", "color": "#9C27B0", "icon": "💰", "keywords": ["payment", "paid", "invoice", "billing", "charge", "transaction", "purchase", "receipt", "refund", "subscription", "renewal", "autopay"]},
        {"name": "social", "color": "#E91E63", "icon": "👥", "keywords": ["social", "friend", "connection", "follow", "like", "share"]},
    ]
    
    for cat_data in default_categories:
        existing = session.query(Category).filter_by(name=cat_data["name"]).first()
        if not existing:
            category = Category(**cat_data)
            session.add(category)
            logger.info(f"Created category: {cat_data['name']}")
        else:
            logger.debug(f"Category already exists: {cat_data['name']}")
    
    session.commit()


def main():
    """Main migration function"""
    logger.info("="*60)
    logger.info("Database Migration Script")
    logger.info("="*60)
    
    # Get database URL from environment or use default
    database_url = os.getenv("DATABASE_URL", "sqlite:///./mailu.db")
    logger.info(f"Database URL: {database_url}")
    
    # Create engine
    logger.info("1. Creating database engine...")
    engine = get_engine(database_url)
    logger.info("   Engine created")
    
    # Create tables
    logger.info("2. Creating database tables...")
    init_database(engine)
    logger.info("   Tables created")
    
    # Verify indexes
    logger.info("2a. Verifying indexes...")
    from sqlalchemy import inspect
    inspector = inspect(engine)
    
    # Check Email table indexes
    email_indexes = inspector.get_indexes('emails')
    logger.info(f"   Email table indexes: {len(email_indexes)}")
    
    # Check Attachment table indexes
    attachment_indexes = inspector.get_indexes('attachments')
    logger.info(f"   Attachment table indexes: {len(attachment_indexes)}")
    
    # Check Thread table indexes
    thread_indexes = inspector.get_indexes('threads')
    logger.info(f"   Thread table indexes: {len(thread_indexes)}")
    
    logger.info("   Indexes verified")
    
    # Create session and add default data
    logger.info("3. Initializing default data...")
    SessionLocal = get_session_local(engine)
    session = SessionLocal()
    
    try:
        create_default_categories(session)
        logger.info("   Default categories initialized")
    except Exception as e:
        logger.error(f"   Error creating default categories: {e}")
        session.rollback()
    finally:
        session.close()
    
    logger.info("="*60)
    logger.info("Migration complete!")
    logger.info("="*60)
    logger.info(f"Database file: {Path(database_url.replace('sqlite:///', '')).absolute()}")


if __name__ == "__main__":
    main()
