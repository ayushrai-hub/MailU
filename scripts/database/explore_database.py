#!/usr/bin/env python3
"""
Database Explorer Script
Shows database structure, tables, relationships, and data
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.db.database import get_engine, get_session_local
from src.models.email_models import Email, Attachment, Thread, Category, SearchHistory
from sqlalchemy import inspect
from sqlalchemy.schema import CreateTable

def show_database_info():
    """Show database connection and location info"""
    print("="*70)
    print("DATABASE INFORMATION")
    print("="*70)
    
    engine = get_engine()
    database_url = str(engine.url)
    
    print(f"\n📍 Database Type: SQLite")
    print(f"📍 Database URL: {database_url}")
    print(f"📍 Database File: mailu.db (in project root)")
    
    # Get file size
    db_file = Path("mailu.db")
    if db_file.exists():
        size = db_file.stat().st_size
        print(f"📍 File Size: {size:,} bytes ({size/1024:.1f} KB)")
    else:
        print(f"⚠️  Database file not found!")
    
    print("\n" + "="*70)
    print("HOW TO CONNECT")
    print("="*70)
    print("\n1. Using Python (recommended):")
    print("   from src.db.database import get_engine, get_session_local")
    print("   from src.models.email_models import Email")
    print("   engine = get_engine()")
    print("   SessionLocal = get_session_local(engine)")
    print("   session = SessionLocal()")
    print("   emails = session.query(Email).all()")
    print("   session.close()")
    
    print("\n2. Using SQLite command line:")
    print("   sqlite3 mailu.db")
    print("   .tables              # List all tables")
    print("   .schema emails       # Show table schema")
    print("   SELECT * FROM emails LIMIT 5;")
    print("   .quit")
    
    print("\n3. Using context manager (recommended):")
    print("   from src.db.database import get_db_session")
    print("   with get_db_session() as session:")
    print("       emails = session.query(Email).all()")

def show_tables():
    """Show all tables with row counts"""
    print("\n" + "="*70)
    print("TABLES AND DATA")
    print("="*70)
    
    engine = get_engine()
    SessionLocal = get_session_local(engine)
    session = SessionLocal()
    
    try:
        # Get all table names
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        print(f"\n📊 Total Tables: {len(tables)}\n")
        
        # Show each table with count
        table_models = {
            'emails': Email,
            'attachments': Attachment,
            'threads': Thread,
            'categories': Category,
            'search_history': SearchHistory
        }
        
        for table_name in sorted(tables):
            if table_name in table_models:
                count = session.query(table_models[table_name]).count()
                print(f"  📋 {table_name:20s} → {count:,} rows")
            else:
                print(f"  📋 {table_name:20s} → (unknown model)")
        
        # Show sample data
        email_count = session.query(Email).count()
        if email_count > 0:
            print(f"\n📧 Sample Emails (first 3):")
            emails = session.query(Email).limit(3).all()
            for i, email in enumerate(emails, 1):
                print(f"   {i}. Subject: {email.subject[:50] if email.subject else 'N/A'}")
                print(f"      From: {email.from_email}")
                print(f"      Date: {email.date}")
                print()
    finally:
        session.close()

def show_schema():
    """Show database schema"""
    print("\n" + "="*70)
    print("TABLE SCHEMAS")
    print("="*70)
    
    engine = get_engine()
    
    # Show schema for each model
    models = [
        ("Email", Email),
        ("Attachment", Attachment),
        ("Thread", Thread),
        ("Category", Category),
    ]
    
    for model_name, model in models:
        print(f"\n📋 {model_name} Table:")
        print("-" * 70)
        schema = CreateTable(model.__table__).compile(engine)
        print(str(schema))
        
        # Show indexes
        indexes = [idx for idx in model.__table__.indexes]
        if indexes:
            print("\n  Indexes:")
            for idx in indexes:
                cols = ", ".join([col.name for col in idx.columns])
                unique = "UNIQUE " if idx.unique else ""
                print(f"    - {unique}{idx.name}: ({cols})")

def show_relationships():
    """Show table relationships"""
    print("\n" + "="*70)
    print("TABLE RELATIONSHIPS")
    print("="*70)
    
    print("\n📊 Entity Relationship Diagram:\n")
    print("""
    ┌─────────────┐         ┌──────────────┐
    │   Email     │────────▶│  Attachment  │
    │             │ 1:N     │              │
    │ - id (PK)   │         │ - email_id   │
    │ - gmail_id  │         │   (FK)       │
    │ - thread_id │         │              │
    │ - from_email│         └──────────────┘
    │ - subject   │
    │ - body_text │         ┌──────────────┐
    │ - read      │         │    Thread    │
    │ - starred   │         │              │
    └─────────────┘         │ - id (PK)    │
           │                │ - gmail_     │
           │                │   thread_id  │
           │                │ - subject    │
           │ N:1            │ - participants│
           │                │ - message_   │
           └────────────────▶│   count     │
                            └──────────────┘
    
    Relationships:
    • Email → Attachment: One-to-Many (1 email has many attachments)
      - Foreign Key: Attachment.email_id → Email.id
      - Cascade: DELETE (if email deleted, attachments deleted)
    
    • Email → Thread: Many-to-One (many emails belong to 1 thread)
      - Relationship: Email.thread_id → Thread.gmail_thread_id
      - No foreign key constraint (soft relationship)
    """)
    
    print("\n📝 Relationship Details:\n")
    print("1. Email → Attachment (One-to-Many)")
    print("   - One email can have multiple attachments")
    print("   - Foreign Key: attachments.email_id references emails.id")
    print("   - Cascade Delete: If email is deleted, attachments are deleted")
    print()
    print("2. Email → Thread (Many-to-One)")
    print("   - Multiple emails can belong to the same thread")
    print("   - Relationship: emails.thread_id matches threads.gmail_thread_id")
    print("   - Thread tracks: participants, message_count, dates")
    print()
    print("3. Email → Category (Many-to-One, via category field)")
    print("   - Emails can be categorized")
    print("   - Category stored as string in emails.category")
    print("   - Categories table stores category definitions")

def show_indexes():
    """Show all indexes"""
    print("\n" + "="*70)
    print("INDEXES")
    print("="*70)
    
    engine = get_engine()
    SessionLocal = get_session_local(engine)
    session = SessionLocal()
    
    try:
        from sqlalchemy import text
        result = session.execute(text("SELECT name, tbl_name, sql FROM sqlite_master WHERE type='index' AND name NOT LIKE 'sqlite_%';"))
        
        indexes = result.fetchall()
        print(f"\n📑 Total Indexes: {len(indexes)}\n")
        
        for idx_name, tbl_name, sql in indexes:
            unique = "UNIQUE" if "UNIQUE" in (sql or "") else "     "
            print(f"  {unique} {idx_name:30s} on {tbl_name}")
    finally:
        session.close()

def main():
    """Main function"""
    print("\n" + "="*70)
    print("MAILU DATABASE EXPLORER")
    print("="*70)
    
    show_database_info()
    show_tables()
    show_schema()
    show_relationships()
    show_indexes()
    
    print("\n" + "="*70)
    print("QUICK QUERIES")
    print("="*70)
    print("""
    # Get all emails
    session.query(Email).all()
    
    # Get emails with attachments
    session.query(Email).filter(Email.has_attachments == True).all()
    
    # Get emails by category
    session.query(Email).filter(Email.category == 'academic').all()
    
    # Get emails by sender
    session.query(Email).filter(Email.from_email == 'user@example.com').all()
    
    # Get thread with emails
    thread = session.query(Thread).first()
    emails = session.query(Email).filter(Email.thread_id == thread.gmail_thread_id).all()
    
    # Get email with attachments
    email = session.query(Email).first()
    attachments = session.query(Attachment).filter(Attachment.email_id == email.id).all()
    """)
    
    print("\n" + "="*70)

if __name__ == "__main__":
    main()
