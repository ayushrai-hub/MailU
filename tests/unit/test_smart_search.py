"""
Test Module: SmartSearch

Tests against: Day 9 Phase 2 - Smart Search Features
Coverage Target: 100%
"""

import pytest
from datetime import datetime, timedelta, UTC
from unittest.mock import Mock, MagicMock, patch
from sqlalchemy.orm import Session

from src.models.email_models import Email, SearchHistory
from src.search.smart_search import SmartSearch, SmartSearchError
from src.search.semantic_search import SemanticSearch


class TestSmartSearch:
    """Test suite for SmartSearch"""
    
    def test_init(self, test_db_session):
        """Test SmartSearch initialization"""
        smart_search = SmartSearch(test_db_session)
        assert smart_search.db_session == test_db_session
        assert smart_search.semantic_search is None
    
    def test_init_with_semantic_search(self, test_db_session):
        """Test initialization with semantic search"""
        mock_semantic = Mock(spec=SemanticSearch)
        smart_search = SmartSearch(test_db_session, semantic_search=mock_semantic)
        assert smart_search.semantic_search == mock_semantic
    
    def test_init_with_none_session(self):
        """Test initialization fails with None session"""
        with pytest.raises(ValueError, match="db_session cannot be None"):
            SmartSearch(None)
    
    def test_autocomplete_senders_empty_query(self, test_db_session):
        """Test autocomplete with empty query returns empty list"""
        smart_search = SmartSearch(test_db_session)
        results = smart_search.autocomplete_senders("")
        assert results == []
    
    def test_autocomplete_senders_invalid_type(self, test_db_session):
        """Test autocomplete with invalid type raises error"""
        smart_search = SmartSearch(test_db_session)
        with pytest.raises(SmartSearchError, match="must be string"):
            smart_search.autocomplete_senders(None)
    
    def test_autocomplete_senders_invalid_limit(self, test_db_session):
        """Test autocomplete with invalid limit raises error"""
        smart_search = SmartSearch(test_db_session)
        with pytest.raises(SmartSearchError, match="must be positive"):
            smart_search.autocomplete_senders("test", limit=0)
    
    def test_autocomplete_senders_basic(self, test_db_session):
        """Test basic autocomplete functionality"""
        # Create test emails
        emails = [
            Email(gmail_id=f"email{i}", subject=f"Test {i}", 
                  from_email=f"sender{i}@example.com",
                  from_name=f"Sender {i}",
                  date=datetime.now(UTC), category="test")
            for i in range(3)
        ]
        # Add duplicate to test deduplication
        emails.append(
            Email(gmail_id="email3", subject="Test 3",
                  from_email="sender1@example.com",
                  from_name="Different Name",
                  date=datetime.now(UTC), category="test")
        )
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        smart_search = SmartSearch(test_db_session)
        results = smart_search.autocomplete_senders("sender", limit=10)
        
        assert len(results) == 3  # Should deduplicate by email
        assert results[0]["email"] in ["sender0@example.com", "sender1@example.com", "sender2@example.com"]
    
    def test_autocomplete_senders_partial_match(self, test_db_session):
        """Test autocomplete with partial email match"""
        emails = [
            Email(gmail_id="email1", subject="Test",
                  from_email="john.doe@example.com",
                  from_name="John Doe",
                  date=datetime.now(UTC), category="test"),
            Email(gmail_id="email2", subject="Test",
                  from_email="jane.smith@example.com",
                  from_name="Jane Smith",
                  date=datetime.now(UTC), category="test")
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        smart_search = SmartSearch(test_db_session)
        results = smart_search.autocomplete_senders("john", limit=10)
        
        assert len(results) == 1
        assert "john" in results[0]["email"].lower() or "john" in results[0]["name"].lower()
    
    def test_autocomplete_senders_name_match(self, test_db_session):
        """Test autocomplete matches by name"""
        emails = [
            Email(gmail_id="email1", subject="Test",
                  from_email="test@example.com",
                  from_name="John Doe",
                  date=datetime.now(UTC), category="test")
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        smart_search = SmartSearch(test_db_session)
        results = smart_search.autocomplete_senders("john", limit=10)
        
        assert len(results) == 1
        assert "john" in results[0]["name"].lower()
    
    def test_autocomplete_senders_limit(self, test_db_session):
        """Test autocomplete respects limit"""
        emails = [
            Email(gmail_id=f"email{i}", subject="Test",
                  from_email=f"sender{i}@example.com",
                  date=datetime.now(UTC), category="test")
            for i in range(25)
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        smart_search = SmartSearch(test_db_session)
        results = smart_search.autocomplete_senders("sender", limit=10)
        
        assert len(results) <= 10
    
    def test_suggest_categories_empty_query(self, test_db_session):
        """Test category suggestions with empty query"""
        smart_search = SmartSearch(test_db_session)
        results = smart_search.suggest_categories("")
        assert results == []
    
    def test_suggest_categories_invalid_type(self, test_db_session):
        """Test category suggestions with invalid type"""
        smart_search = SmartSearch(test_db_session)
        with pytest.raises(SmartSearchError, match="must be string"):
            smart_search.suggest_categories(None)
    
    def test_suggest_categories_invalid_limit(self, test_db_session):
        """Test category suggestions with invalid limit"""
        smart_search = SmartSearch(test_db_session)
        with pytest.raises(SmartSearchError, match="must be positive"):
            smart_search.suggest_categories("test", limit=0)
    
    def test_suggest_categories_basic(self, test_db_session):
        """Test basic category suggestions"""
        emails = [
            Email(gmail_id="email1", subject="Test", from_email="test@example.com",
                  category="academic", date=datetime.now(UTC)),
            Email(gmail_id="email2", subject="Test", from_email="test@example.com",
                  category="promotional", date=datetime.now(UTC)),
            Email(gmail_id="email3", subject="Test", from_email="test@example.com",
                  category="academic", date=datetime.now(UTC))
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        smart_search = SmartSearch(test_db_session)
        results = smart_search.suggest_categories("academic", limit=5)
        
        assert len(results) > 0
        assert any(r["name"] == "academic" for r in results)
    
    def test_suggest_categories_exact_match(self, test_db_session):
        """Test category suggestions with exact match"""
        emails = [
            Email(gmail_id="email1", subject="Test", from_email="test@example.com",
                  category="academic", date=datetime.now(UTC))
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        smart_search = SmartSearch(test_db_session)
        results = smart_search.suggest_categories("academic", limit=5)
        
        assert len(results) > 0
        academic_result = next((r for r in results if r["name"] == "academic"), None)
        assert academic_result is not None
        assert academic_result["match_score"] == 1.0  # Exact match
    
    def test_suggest_categories_with_semantic(self, test_db_session):
        """Test category suggestions with semantic search"""
        # Create emails
        emails = [
            Email(gmail_id="email1", subject="Test", from_email="test@example.com",
                  category="academic", date=datetime.now(UTC))
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        # Mock semantic search
        mock_semantic = Mock(spec=SemanticSearch)
        mock_semantic.search.return_value = [
            {
                "email": emails[0],
                "similarity_score": 0.9
            }
        ]
        
        smart_search = SmartSearch(test_db_session, semantic_search=mock_semantic)
        results = smart_search.suggest_categories("university", limit=5)
        
        assert len(results) > 0
        mock_semantic.search.assert_called_once()
    
    def test_get_related_emails_no_email(self, test_db_session):
        """Test get_related_emails with None email"""
        smart_search = SmartSearch(test_db_session)
        with pytest.raises(SmartSearchError, match="Email cannot be None"):
            smart_search.get_related_emails(None)
    
    def test_get_related_emails_invalid_type(self, test_db_session):
        """Test get_related_emails with invalid type"""
        smart_search = SmartSearch(test_db_session)
        with pytest.raises(SmartSearchError, match="must be Email object"):
            smart_search.get_related_emails("not an email")
    
    def test_get_related_emails_no_semantic_search(self, test_db_session):
        """Test get_related_emails without semantic search"""
        email = Email(gmail_id="email1", subject="Test", from_email="test@example.com",
                      date=datetime.now(UTC), category="test")
        test_db_session.add(email)
        test_db_session.commit()
        
        smart_search = SmartSearch(test_db_session)
        with pytest.raises(SmartSearchError, match="Semantic search is not available"):
            smart_search.get_related_emails(email)
    
    def test_get_related_emails_no_content(self, test_db_session):
        """Test get_related_emails with email having no content"""
        email = Email(gmail_id="email1", subject="", from_email="test@example.com",
                      body_text="", date=datetime.now(UTC), category="test")
        test_db_session.add(email)
        test_db_session.commit()
        
        mock_semantic = Mock(spec=SemanticSearch)
        mock_semantic.search.return_value = []
        
        smart_search = SmartSearch(test_db_session, semantic_search=mock_semantic)
        results = smart_search.get_related_emails(email, limit=5)
        
        assert results == []
    
    def test_get_related_emails_basic(self, test_db_session):
        """Test basic get_related_emails functionality"""
        email1 = Email(gmail_id="email1", subject="Test Email", 
                      from_email="test@example.com",
                      body_text="This is a test email about Python programming",
                      date=datetime.now(UTC), category="test")
        email2 = Email(gmail_id="email2", subject="Another Email",
                      from_email="test2@example.com",
                      body_text="Python is a programming language",
                      date=datetime.now(UTC), category="test")
        test_db_session.add_all([email1, email2])
        test_db_session.commit()
        
        mock_semantic = Mock(spec=SemanticSearch)
        mock_semantic.search.return_value = [
            {
                "email": email2,
                "similarity_score": 0.85
            }
        ]
        
        smart_search = SmartSearch(test_db_session, semantic_search=mock_semantic)
        results = smart_search.get_related_emails(email1, limit=5)
        
        assert len(results) == 1
        assert results[0]["email"].id == email2.id
        assert results[0]["similarity_score"] == 0.85
    
    def test_get_related_emails_excludes_self(self, test_db_session):
        """Test get_related_emails excludes the email itself"""
        email = Email(gmail_id="email1", subject="Test Email",
                     from_email="test@example.com",
                     body_text="Test content",
                     date=datetime.now(UTC), category="test")
        test_db_session.add(email)
        test_db_session.commit()
        
        mock_semantic = Mock(spec=SemanticSearch)
        mock_semantic.search.return_value = [
            {
                "email": email,  # Same email
                "similarity_score": 0.9
            }
        ]
        
        smart_search = SmartSearch(test_db_session, semantic_search=mock_semantic)
        results = smart_search.get_related_emails(email, limit=5)
        
        assert len(results) == 0  # Should exclude self
    
    def test_get_related_emails_same_thread(self, test_db_session):
        """Test get_related_emails identifies same thread"""
        email1 = Email(gmail_id="email1", subject="Test", from_email="test@example.com",
                      thread_id="thread1", date=datetime.now(UTC), category="test")
        email2 = Email(gmail_id="email2", subject="Test", from_email="test@example.com",
                      thread_id="thread1", date=datetime.now(UTC), category="test")
        test_db_session.add_all([email1, email2])
        test_db_session.commit()
        
        mock_semantic = Mock(spec=SemanticSearch)
        mock_semantic.search.return_value = [
            {
                "email": email2,
                "similarity_score": 0.8
            }
        ]
        
        smart_search = SmartSearch(test_db_session, semantic_search=mock_semantic)
        results = smart_search.get_related_emails(email1, limit=5)
        
        assert len(results) > 0
        assert results[0]["reason"] == "Same thread"
    
    def test_get_related_emails_invalid_limit(self, test_db_session):
        """Test get_related_emails with invalid limit"""
        email = Email(gmail_id="email1", subject="Test", from_email="test@example.com",
                     date=datetime.now(UTC), category="test")
        test_db_session.add(email)
        test_db_session.commit()
        
        mock_semantic = Mock(spec=SemanticSearch)
        smart_search = SmartSearch(test_db_session, semantic_search=mock_semantic)
        
        with pytest.raises(SmartSearchError, match="must be positive"):
            smart_search.get_related_emails(email, limit=0)
    
    def test_add_to_search_history(self, test_db_session):
        """Test adding to search history"""
        smart_search = SmartSearch(test_db_session)
        history = smart_search.add_to_search_history("test query", results_count=5)
        
        assert history is not None
        assert history.query == "test query"
        assert history.results_count == 5
    
    def test_add_to_search_history_empty_query(self, test_db_session):
        """Test adding empty query to history raises error"""
        smart_search = SmartSearch(test_db_session)
        with pytest.raises(SmartSearchError, match="cannot be empty"):
            smart_search.add_to_search_history("")
    
    def test_add_to_search_history_invalid_type(self, test_db_session):
        """Test adding invalid type to history raises error"""
        smart_search = SmartSearch(test_db_session)
        with pytest.raises(SmartSearchError, match="must be string"):
            smart_search.add_to_search_history(None)
    
    def test_get_search_history(self, test_db_session):
        """Test getting search history"""
        smart_search = SmartSearch(test_db_session)
        
        # Add some history
        smart_search.add_to_search_history("query1", results_count=5)
        smart_search.add_to_search_history("query2", results_count=10)
        
        history = smart_search.get_search_history(limit=10)
        
        assert len(history) == 2
        assert history[0].query == "query2"  # Most recent first
    
    def test_get_search_history_with_days(self, test_db_session):
        """Test getting search history filtered by days"""
        smart_search = SmartSearch(test_db_session)
        
        # Add old history
        old_history = SearchHistory(query="old query", results_count=5,
                                   timestamp=datetime.now(UTC) - timedelta(days=10))
        new_history = SearchHistory(query="new query", results_count=10,
                                   timestamp=datetime.now(UTC))
        test_db_session.add_all([old_history, new_history])
        test_db_session.commit()
        
        history = smart_search.get_search_history(limit=10, days=7)
        
        assert len(history) == 1
        assert history[0].query == "new query"
    
    def test_get_search_history_invalid_limit(self, test_db_session):
        """Test getting search history with invalid limit"""
        smart_search = SmartSearch(test_db_session)
        with pytest.raises(SmartSearchError, match="must be positive"):
            smart_search.get_search_history(limit=0)
    
    def test_clear_search_history(self, test_db_session):
        """Test clearing search history"""
        smart_search = SmartSearch(test_db_session)
        
        # Add some history
        smart_search.add_to_search_history("query1")
        smart_search.add_to_search_history("query2")
        
        count = smart_search.clear_search_history()
        
        assert count == 2
        history = smart_search.get_search_history(limit=10)
        assert len(history) == 0
    
    def test_clear_search_history_with_days(self, test_db_session):
        """Test clearing search history filtered by days"""
        smart_search = SmartSearch(test_db_session)
        
        # Add old and new history
        old_history = SearchHistory(query="old query", 
                                   timestamp=datetime.now(UTC) - timedelta(days=10))
        new_history = SearchHistory(query="new query",
                                   timestamp=datetime.now(UTC))
        test_db_session.add_all([old_history, new_history])
        test_db_session.commit()
        
        count = smart_search.clear_search_history(days=7)
        
        assert count == 1
        remaining = smart_search.get_search_history(limit=10)
        assert len(remaining) == 1
        assert remaining[0].query == "new query"
    
    def test_repr(self, test_db_session):
        """Test string representation"""
        smart_search = SmartSearch(test_db_session)
        repr_str = repr(smart_search)
        assert "SmartSearch" in repr_str
    
    def test_repr_with_semantic(self, test_db_session):
        """Test string representation with semantic search"""
        mock_semantic = Mock(spec=SemanticSearch)
        smart_search = SmartSearch(test_db_session, semantic_search=mock_semantic)
        repr_str = repr(smart_search)
        assert "SmartSearch" in repr_str
