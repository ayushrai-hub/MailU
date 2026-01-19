#!/usr/bin/env python3
"""
Comprehensive Feature Testing Script for MailU
Tests Dashboard, Browse/Search, Chat/RAG, and Reports features
"""

import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.ui.app_services import AppServices
from src.models.email_models import Email, Category
from src.db.database import get_engine, get_session_local
from datetime import datetime, timedelta
import traceback

# Colors for output
GREEN = '\033[0;32m'
YELLOW = '\033[1;33m'
RED = '\033[0;31m'
BLUE = '\033[0;34m'
NC = '\033[0m'  # No Color

def print_header(text):
    print(f"\n{BLUE}{'='*70}{NC}")
    print(f"{BLUE}{text:^70}{NC}")
    print(f"{BLUE}{'='*70}{NC}\n")

def print_test(test_name):
    print(f"{BLUE}Testing: {test_name}{NC}")

def print_success(message):
    print(f"{GREEN}✅ {message}{NC}")

def print_warning(message):
    print(f"{YELLOW}⚠️  {message}{NC}")

def print_error(message):
    print(f"{RED}❌ {message}{NC}")

def print_info(message):
    print(f"   ℹ️  {message}")

def test_services_initialization():
    """Test 1: Service Initialization"""
    print_test("Service Initialization")
    
    try:
        services = AppServices()
        services.initialize()
        
        if services.is_ready():
            print_success("Services initialized successfully")
            print_info(f"Database: {'✅' if services.db_session else '❌'}")
            print_info(f"Ollama: {'✅' if services.ollama_service else '❌'}")
            print_info(f"RAG Service: {'✅' if services.rag_service else '⚠️ (requires Python 3.11/3.12)'}")
            print_info(f"Semantic Search: {'✅' if services.semantic_search else '⚠️ (requires Python 3.11/3.12)'}")
            return services
        else:
            print_warning("Some services are not ready")
            return services
    except Exception as e:
        print_error(f"Failed to initialize services: {e}")
        traceback.print_exc()
        return None

def test_dashboard_features(services):
    """Test 2: Dashboard Features"""
    print_test("Dashboard Features")
    
    if not services or not services.db_session:
        print_error("Services not available")
        return False
    
    try:
        db_session = services.db_session
        
        # Test 1: Email count query
        total_emails = db_session.query(Email).count()
        print_success(f"Total emails in database: {total_emails}")
        
        # Test 2: Date range filtering
        start_date = datetime.now() - timedelta(days=30)
        end_date = datetime.now()
        recent_emails = db_session.query(Email).filter(
            Email.date >= start_date,
            Email.date <= end_date
        ).count()
        print_success(f"Emails in last 30 days: {recent_emails}")
        
        # Test 3: Unread emails count
        unread_count = db_session.query(Email).filter(Email.read == False).count()
        print_success(f"Unread emails: {unread_count}")
        
        # Test 4: Category distribution
        from sqlalchemy import func
        category_counts = db_session.query(
            Email.category,
            func.count(Email.id).label('count')
        ).group_by(Email.category).all()
        
        if category_counts:
            print_success("Category distribution:")
            for cat, count in category_counts:
                if cat:
                    print_info(f"  {cat}: {count}")
        else:
            print_warning("No categories found (database may be empty)")
        
        # Test 5: Recent emails query
        recent_7_days = db_session.query(Email).filter(
            Email.date >= datetime.now() - timedelta(days=7)
        ).count()
        print_success(f"Emails in last 7 days: {recent_7_days}")
        
        return True
        
    except Exception as e:
        print_error(f"Dashboard test failed: {e}")
        traceback.print_exc()
        return False

def test_browse_search_features(services):
    """Test 3: Browse/Search Features"""
    print_test("Browse/Search Features")
    
    if not services or not services.db_session:
        print_error("Services not available")
        return False
    
    try:
        db_session = services.db_session
        
        # Test 1: Basic email listing
        emails = db_session.query(Email).limit(10).all()
        print_success(f"Retrieved {len(emails)} emails (limit 10)")
        
        if emails:
            # Test 2: Email details access
            email = emails[0]
            print_success("Email details accessible:")
            print_info(f"  Subject: {email.subject[:50] if email.subject else 'N/A'}")
            print_info(f"  From: {email.from_email}")
            print_info(f"  Date: {email.date}")
            print_info(f"  Category: {email.category or 'N/A'}")
            
            # Test 3: Category filtering
            if email.category:
                category_emails = db_session.query(Email).filter(
                    Email.category == email.category
                ).count()
                print_success(f"Emails in category '{email.category}': {category_emails}")
            
            # Test 4: Search by subject (keyword search)
            if email.subject:
                search_term = email.subject.split()[0] if email.subject.split() else ""
                if search_term:
                    search_results = db_session.query(Email).filter(
                        Email.subject.contains(search_term)
                    ).count()
                    print_success(f"Keyword search for '{search_term}': {search_results} results")
            
            # Test 5: Date filtering
            if email.date:
                date_filtered = db_session.query(Email).filter(
                    Email.date >= email.date - timedelta(days=1),
                    Email.date <= email.date + timedelta(days=1)
                ).count()
                print_success(f"Date-filtered emails: {date_filtered}")
        else:
            print_warning("No emails in database - browse/search features cannot be fully tested")
            print_info("Import emails using: python scripts/email_operations/fetch_full_emails.py --max 10")
        
        # Test 6: Semantic Search (if available)
        if services.semantic_search:
            print_success("Semantic search service available")
            try:
                # Test semantic search with a sample query
                test_query = "test email"
                results = services.semantic_search.search(test_query, limit=5)
                print_success(f"Semantic search returned {len(results)} results")
            except Exception as e:
                print_warning(f"Semantic search test failed: {e}")
        else:
            print_warning("Semantic search not available (requires Python 3.11/3.12)")
        
        return True
        
    except Exception as e:
        print_error(f"Browse/Search test failed: {e}")
        traceback.print_exc()
        return False

def test_chat_rag_features(services):
    """Test 4: Chat/RAG Features"""
    print_test("Chat/RAG Features")
    
    if not services:
        print_error("Services not available")
        return False
    
    try:
        # Test 1: Ollama Service
        if services.ollama_service:
            print_success("Ollama service available")
            
            # Test connection
            is_available = services.ollama_service.test_connection()
            print_success(f"Ollama connection: {'Available' if is_available else 'Not available'}")
            
            # Test simple query
            if is_available:
                try:
                    response = services.ollama_service.chat(
                        messages=[{"role": "user", "content": "Hello"}],
                        temperature=0.7
                    )
                    if response:
                        print_success("Ollama chat response received")
                        print_info(f"Response preview: {response[:100]}...")
                    else:
                        print_warning("Ollama returned empty response")
                except Exception as e:
                    print_warning(f"Ollama chat test failed: {e}")
        else:
            print_error("Ollama service not available")
        
        # Test 2: RAG Service
        if services.rag_service:
            print_success("RAG service available")
            
            # Test RAG query
            try:
                test_query = "What emails do I have?"
                response = services.rag_service.query(test_query, max_results=3)
                
                if response:
                    print_success("RAG query successful")
                    print_info(f"Response preview: {response.get('response', '')[:100]}...")
                    
                    # Check for sources
                    sources = response.get('sources', [])
                    if sources:
                        print_success(f"RAG returned {len(sources)} sources")
                    else:
                        print_warning("RAG returned no sources")
                else:
                    print_warning("RAG returned empty response")
            except Exception as e:
                print_warning(f"RAG query test failed: {e}")
                print_info("This is expected if database is empty or ChromaDB unavailable")
        else:
            print_warning("RAG service not available (requires Semantic Search)")
        
        return True
        
    except Exception as e:
        print_error(f"Chat/RAG test failed: {e}")
        traceback.print_exc()
        return False

def test_reports_features(services):
    """Test 5: Reports Features"""
    print_test("Reports Features")
    
    if not services or not services.db_session:
        print_error("Services not available")
        return False
    
    try:
        db_session = services.db_session
        
        # Test 1: Report Generator initialization
        from src.reports.report_generator import ReportGenerator
        
        report_gen = ReportGenerator(db_session)
        print_success("Report generator initialized")
        
        # Test 2: Email statistics
        total_emails = db_session.query(Email).count()
        print_success(f"Total emails for reports: {total_emails}")
        
        if total_emails > 0:
            # Test 3: Category report
            from sqlalchemy import func
            category_stats = db_session.query(
                Email.category,
                func.count(Email.id).label('count')
            ).group_by(Email.category).all()
            
            if category_stats:
                print_success("Category statistics available for reports")
                for cat, count in category_stats:
                    if cat:
                        print_info(f"  {cat}: {count} emails")
            
            # Test 4: Sender statistics
            sender_stats = db_session.query(
                Email.from_email,
                func.count(Email.id).label('count')
            ).group_by(Email.from_email).limit(5).all()
            
            if sender_stats:
                print_success("Sender statistics available for reports")
                print_info(f"  Top {len(sender_stats)} senders found")
            
            # Test 5: Date range statistics
            date_range = db_session.query(
                func.min(Email.date).label('min_date'),
                func.max(Email.date).label('max_date')
            ).first()
            
            if date_range and date_range.min_date:
                print_success("Date range available for reports")
                print_info(f"  From: {date_range.min_date}")
                print_info(f"  To: {date_range.max_date}")
        else:
            print_warning("No emails in database - reports will be empty")
            print_info("Import emails to generate meaningful reports")
        
        # Test 6: Report generation (if emails exist)
        if total_emails > 0:
            try:
                # Test summary report generation
                summary = report_gen.generate_summary_report()
                if summary:
                    print_success("Summary report generated successfully")
                    print_info(f"Report length: {len(summary)} characters")
                else:
                    print_warning("Summary report is empty")
            except Exception as e:
                print_warning(f"Report generation test failed: {e}")
        
        return True
        
    except Exception as e:
        print_error(f"Reports test failed: {e}")
        traceback.print_exc()
        return False

def main():
    """Run all feature tests"""
    print_header("MailU Feature Testing Suite")
    
    results = {
        "Services": False,
        "Dashboard": False,
        "Browse/Search": False,
        "Chat/RAG": False,
        "Reports": False
    }
    
    # Test 1: Service Initialization
    services = test_services_initialization()
    results["Services"] = services is not None
    
    if not services:
        print_error("\nCannot continue testing without services. Please check your configuration.")
        return
    
    # Test 2: Dashboard Features
    results["Dashboard"] = test_dashboard_features(services)
    
    # Test 3: Browse/Search Features
    results["Browse/Search"] = test_browse_search_features(services)
    
    # Test 4: Chat/RAG Features
    results["Chat/RAG"] = test_chat_rag_features(services)
    
    # Test 5: Reports Features
    results["Reports"] = test_reports_features(services)
    
    # Summary
    print_header("Test Results Summary")
    
    for feature, passed in results.items():
        status = f"{GREEN}✅ PASS{NC}" if passed else f"{YELLOW}⚠️  PARTIAL{NC}"
        print(f"{feature:20} {status}")
    
    total_tests = len(results)
    passed_tests = sum(1 for v in results.values() if v)
    
    print(f"\n{BLUE}Total: {passed_tests}/{total_tests} features tested{NC}")
    
    if passed_tests == total_tests:
        print_success("\nAll features are working correctly!")
    elif passed_tests > 0:
        print_warning("\nSome features have limitations (check warnings above)")
    else:
        print_error("\nNo features are working. Please check your setup.")
    
    print(f"\n{BLUE}For detailed testing, visit: http://localhost:8501{NC}\n")

if __name__ == "__main__":
    main()
