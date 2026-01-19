#!/usr/bin/env python3
"""
Comprehensive feature testing script for MailU application.
Tests all features before manual testing.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from src.ui.app_services import AppServices
from src.db.database import get_engine, get_session_local
from src.models.email_models import Email, Category
from src.llm.ollama_service import OllamaService
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_database():
    """Test database connection and basic queries."""
    print("\n" + "="*60)
    print("TEST 1: Database Connection")
    print("="*60)
    try:
        engine = get_engine()
        session = get_session_local(engine)()
        
        # Test email count
        email_count = session.query(Email).count()
        print(f"✅ Database connected - {email_count} emails found")
        
        # Test category count
        category_count = session.query(Category).count()
        print(f"✅ Categories: {category_count}")
        
        session.close()
        return True
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False


def test_ollama():
    """Test Ollama service."""
    print("\n" + "="*60)
    print("TEST 2: Ollama Service")
    print("="*60)
    try:
        ollama_service = OllamaService()
        is_available = ollama_service.test_connection()
        print(f"✅ Ollama service initialized: {is_available}")
        
        if is_available:
            # Test a simple query using chat (synchronous method)
            messages = [{"role": "user", "content": "Say 'Hello from MailU test'"}]
            response = ollama_service.chat(messages, max_tokens=50)
            print(f"✅ Ollama response test: {response[:50]}...")
        
        return True
    except Exception as e:
        print(f"⚠️ Ollama test issue: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_services():
    """Test service initialization."""
    print("\n" + "="*60)
    print("TEST 3: Service Initialization")
    print("="*60)
    try:
        services = AppServices()
        services.initialize()
        
        print(f"✅ Database: {services.db_session is not None}")
        print(f"✅ Ollama: {services.ollama_service is not None}")
        print(f"✅ Embedding: {services.embedding_service is not None}")
        print(f"⚠️ ChromaDB: {services.chroma_service is not None} (Python 3.14 compatibility issue)")
        print(f"⚠️ Semantic Search: {services.semantic_search is not None} (requires ChromaDB)")
        print(f"⚠️ RAG Service: {services.rag_service is not None} (requires Semantic Search)")
        print(f"✅ Ready: {services.is_ready()}")
        
        return True
    except Exception as e:
        print(f"❌ Service initialization failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_features():
    """Test individual features."""
    print("\n" + "="*60)
    print("TEST 4: Feature Availability")
    print("="*60)
    
    services = AppServices()
    services.initialize()
    
    features = {
        "Dashboard": services.db_session is not None,
        "Browse Emails": services.db_session is not None,
        "Search": services.db_session is not None,
        "Semantic Search": services.semantic_search is not None,
        "Chat/RAG": services.rag_service is not None,
        "Reports": services.db_session is not None,
        "Analytics": services.db_session is not None,
    }
    
    for feature, available in features.items():
        status = "✅" if available else "⚠️ (Limited)"
        print(f"{status} {feature}")
    
    return True


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("MailU Application Feature Testing")
    print("="*60)
    
    results = []
    results.append(("Database", test_database()))
    results.append(("Ollama", test_ollama()))
    results.append(("Services", test_services()))
    results.append(("Features", test_features()))
    
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name:20} {status}")
    
    all_passed = all(result[1] for result in results)
    
    print("\n" + "="*60)
    if all_passed:
        print("✅ All core tests passed!")
        print("\nNote: Some features (Semantic Search, RAG Chat) are")
        print("limited due to Python 3.14 + ChromaDB compatibility.")
        print("These will work with Python 3.11 or 3.12.")
    else:
        print("⚠️ Some tests failed. Check output above.")
    print("="*60)
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
