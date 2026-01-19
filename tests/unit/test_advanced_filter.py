"""
Test Module: AdvancedFilter

Tests against: Day 9 Phase 1 - Advanced Filtering Requirements
Coverage Target: 100%
"""

import pytest
from datetime import datetime, timedelta, UTC
from sqlalchemy.orm import Session

from src.models.email_models import Email, SavedSearch
from src.search.advanced_filter import AdvancedFilter, FilterError


class TestAdvancedFilter:
    """Test suite for AdvancedFilter"""
    
    def test_init(self, test_db_session):
        """Test AdvancedFilter initialization"""
        filter_obj = AdvancedFilter(test_db_session)
        assert filter_obj.db_session == test_db_session
        assert filter_obj.base_query is not None
    
    def test_init_with_none_session(self):
        """Test initialization fails with None session"""
        with pytest.raises(ValueError, match="db_session cannot be None"):
            AdvancedFilter(None)
    
    def test_apply_filters_empty(self, test_db_session):
        """Test applying empty filters returns base query"""
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.apply_filters({})
        assert query is not None
    
    def test_apply_filters_invalid_type(self, test_db_session):
        """Test applying filters with invalid type raises error"""
        filter_obj = AdvancedFilter(test_db_session)
        with pytest.raises(FilterError, match="must be a dictionary"):
            filter_obj.apply_filters("invalid")
    
    def test_apply_filters_category_single(self, test_db_session):
        """Test filtering by single category"""
        # Create test emails
        email1 = Email(
            gmail_id="email1",
            subject="Test 1",
            from_email="test1@example.com",
            category="academic",
            date=datetime.now(UTC)
        )
        email2 = Email(
            gmail_id="email2",
            subject="Test 2",
            from_email="test2@example.com",
            category="promotional",
            date=datetime.now(UTC)
        )
        test_db_session.add_all([email1, email2])
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.apply_filters({"category": "academic"})
        results = query.all()
        
        assert len(results) == 1
        assert results[0].category == "academic"
    
    def test_apply_filters_category_multiple(self, test_db_session):
        """Test filtering by multiple categories (OR logic)"""
        emails = [
            Email(gmail_id=f"email{i}", subject=f"Test {i}", from_email=f"test{i}@example.com",
                  category=cat, date=datetime.now(UTC))
            for i, cat in enumerate(["academic", "promotional", "academic", "social"])
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.apply_filters({"category": ["academic", "promotional"]})
        results = query.all()
        
        assert len(results) == 3  # 2 academic + 1 promotional
    
    def test_apply_filters_date_range(self, test_db_session):
        """Test filtering by date range"""
        now = datetime.now(UTC)
        emails = [
            Email(gmail_id=f"email{i}", subject=f"Test {i}", from_email=f"test{i}@example.com",
                  date=now - timedelta(days=days), category="test")
            for i, days in enumerate([1, 5, 10, 15])
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.apply_filters({
            "date_range": {
                "start": now - timedelta(days=7),
                "end": now
            }
        })
        results = query.all()
        
        assert len(results) == 2  # Only emails from last 7 days
    
    def test_apply_filters_from_date(self, test_db_session):
        """Test filtering by from_date"""
        now = datetime.now(UTC)
        emails = [
            Email(gmail_id=f"email{i}", subject=f"Test {i}", from_email=f"test{i}@example.com",
                  date=now - timedelta(days=days), category="test")
            for i, days in enumerate([1, 5, 10])
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.apply_filters({"from_date": now - timedelta(days=7)})
        results = query.all()
        
        assert len(results) == 2  # Only emails from last 7 days
    
    def test_apply_filters_to_date(self, test_db_session):
        """Test filtering by to_date"""
        now = datetime.now(UTC)
        emails = [
            Email(gmail_id=f"email{i}", subject=f"Test {i}", from_email=f"test{i}@example.com",
                  date=now - timedelta(days=days), category="test")
            for i, days in enumerate([1, 5, 10])
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.apply_filters({"to_date": now - timedelta(days=7)})
        results = query.all()
        
        assert len(results) == 1  # Only email older than 7 days
    
    def test_apply_filters_sender_single(self, test_db_session):
        """Test filtering by single sender"""
        emails = [
            Email(gmail_id=f"email{i}", subject=f"Test {i}", from_email=sender,
                  date=datetime.now(UTC), category="test")
            for i, sender in enumerate(["sender1@example.com", "sender2@example.com", "sender1@example.com"])
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.apply_filters({"sender": "sender1@example.com"})
        results = query.all()
        
        assert len(results) == 2
    
    def test_apply_filters_sender_multiple(self, test_db_session):
        """Test filtering by multiple senders"""
        emails = [
            Email(gmail_id=f"email{i}", subject=f"Test {i}", from_email=sender,
                  date=datetime.now(UTC), category="test")
            for i, sender in enumerate(["sender1@example.com", "sender2@example.com", "sender3@example.com"])
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.apply_filters({"sender": ["sender1@example.com", "sender2@example.com"]})
        results = query.all()
        
        assert len(results) == 2
    
    def test_apply_filters_keyword(self, test_db_session):
        """Test filtering by keyword in subject/body"""
        emails = [
            Email(gmail_id="email1", subject="Important meeting", from_email="test@example.com",
                  body_text="Meeting about project", date=datetime.now(UTC), category="test"),
            Email(gmail_id="email2", subject="Random email", from_email="test@example.com",
                  body_text="Just checking in", date=datetime.now(UTC), category="test"),
            Email(gmail_id="email3", subject="Another email", from_email="test@example.com",
                  body_text="Important update", date=datetime.now(UTC), category="test")
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.apply_filters({"keyword": "important"})
        results = query.all()
        
        assert len(results) == 2  # Matches in subject and body
    
    def test_apply_filters_read(self, test_db_session):
        """Test filtering by read status"""
        emails = [
            Email(gmail_id=f"email{i}", subject=f"Test {i}", from_email=f"test{i}@example.com",
                  read=read, date=datetime.now(UTC), category="test")
            for i, read in enumerate([True, False, True])
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.apply_filters({"read": True})
        results = query.all()
        
        assert len(results) == 2
    
    def test_apply_filters_unread(self, test_db_session):
        """Test filtering by unread status"""
        emails = [
            Email(gmail_id=f"email{i}", subject=f"Test {i}", from_email=f"test{i}@example.com",
                  read=read, date=datetime.now(UTC), category="test")
            for i, read in enumerate([True, False, True])
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.apply_filters({"unread": True})
        results = query.all()
        
        assert len(results) == 1  # Only unread emails
    
    def test_apply_filters_starred(self, test_db_session):
        """Test filtering by starred status"""
        emails = [
            Email(gmail_id=f"email{i}", subject=f"Test {i}", from_email=f"test{i}@example.com",
                  starred=starred, date=datetime.now(UTC), category="test")
            for i, starred in enumerate([True, False, True])
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.apply_filters({"starred": True})
        results = query.all()
        
        assert len(results) == 2
    
    def test_apply_filters_labels(self, test_db_session):
        """Test filtering by Gmail labels"""
        emails = [
            Email(gmail_id="email1", subject="Test 1", from_email="test1@example.com",
                  labels=["INBOX", "IMPORTANT"], date=datetime.now(UTC), category="test"),
            Email(gmail_id="email2", subject="Test 2", from_email="test2@example.com",
                  labels=["INBOX"], date=datetime.now(UTC), category="test"),
            Email(gmail_id="email3", subject="Test 3", from_email="test3@example.com",
                  labels=["IMPORTANT"], date=datetime.now(UTC), category="test")
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.apply_filters({"labels": "IMPORTANT"})
        results = query.all()
        
        assert len(results) == 2  # Emails with IMPORTANT label
    
    def test_apply_filters_has_attachments(self, test_db_session):
        """Test filtering by attachment presence"""
        emails = [
            Email(gmail_id=f"email{i}", subject=f"Test {i}", from_email=f"test{i}@example.com",
                  has_attachments=has_att, date=datetime.now(UTC), category="test")
            for i, has_att in enumerate([True, False, True])
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.apply_filters({"has_attachments": True})
        results = query.all()
        
        assert len(results) == 2
    
    def test_apply_filters_thread_id(self, test_db_session):
        """Test filtering by thread ID"""
        emails = [
            Email(gmail_id=f"email{i}", subject=f"Test {i}", from_email=f"test{i}@example.com",
                  thread_id="thread1" if i < 2 else "thread2", date=datetime.now(UTC), category="test")
            for i in range(3)
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.apply_filters({"thread_id": "thread1"})
        results = query.all()
        
        assert len(results) == 2
    
    def test_apply_filters_multiple_combined(self, test_db_session):
        """Test combining multiple filters"""
        emails = [
            Email(gmail_id="email1", subject="Academic email", from_email="prof@university.edu",
                  category="academic", read=False, date=datetime.now(UTC) - timedelta(days=2)),
            Email(gmail_id="email2", subject="Promotional email", from_email="shop@store.com",
                  category="promotional", read=True, date=datetime.now(UTC) - timedelta(days=2)),
            Email(gmail_id="email3", subject="Another academic", from_email="prof@university.edu",
                  category="academic", read=False, date=datetime.now(UTC) - timedelta(days=10))
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.apply_filters({
            "category": "academic",
            "read": False,
            "date_range": {
                "start": datetime.now(UTC) - timedelta(days=7),
                "end": datetime.now(UTC)
            }
        })
        results = query.all()
        
        assert len(results) == 1  # Only unread academic email from last week
    
    def test_combine_filters_and(self, test_db_session):
        """Test combining filters with AND operator"""
        emails = [
            Email(gmail_id="email1", subject="Test 1", from_email="sender1@example.com",
                  category="academic", read=False, date=datetime.now(UTC)),
            Email(gmail_id="email2", subject="Test 2", from_email="sender1@example.com",
                  category="promotional", read=False, date=datetime.now(UTC)),
            Email(gmail_id="email3", subject="Test 3", from_email="sender2@example.com",
                  category="academic", read=False, date=datetime.now(UTC))
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.combine_filters(
            [
                {"category": "academic"},
                {"sender": "sender1@example.com"}
            ],
            operator="AND"
        )
        results = query.all()
        
        assert len(results) == 1  # Academic email from sender1
    
    def test_combine_filters_or(self, test_db_session):
        """Test combining filters with OR operator"""
        emails = [
            Email(gmail_id="email1", subject="Test 1", from_email="sender1@example.com",
                  category="academic", date=datetime.now(UTC)),
            Email(gmail_id="email2", subject="Test 2", from_email="sender2@example.com",
                  category="promotional", date=datetime.now(UTC)),
            Email(gmail_id="email3", subject="Test 3", from_email="sender3@example.com",
                  category="social", date=datetime.now(UTC))
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.combine_filters(
            [
                {"category": "academic"},
                {"sender": "sender2@example.com"}
            ],
            operator="OR"
        )
        results = query.all()
        
        assert len(results) == 2  # Academic email OR sender2 email
    
    def test_combine_filters_not(self, test_db_session):
        """Test combining filters with NOT operator"""
        emails = [
            Email(gmail_id="email1", subject="Test 1", from_email="sender1@example.com",
                  category="academic", date=datetime.now(UTC)),
            Email(gmail_id="email2", subject="Test 2", from_email="sender2@example.com",
                  category="promotional", date=datetime.now(UTC)),
            Email(gmail_id="email3", subject="Test 3", from_email="sender3@example.com",
                  category="social", date=datetime.now(UTC))
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.combine_filters(
            [
                {"category": "academic"}
            ],
            operator="NOT"
        )
        results = query.all()
        
        assert len(results) == 2  # All emails except academic
    
    def test_combine_filters_empty_list(self, test_db_session):
        """Test combining empty filter list"""
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.combine_filters([], operator="AND")
        assert query is not None
    
    def test_combine_filters_invalid_type(self, test_db_session):
        """Test combining filters with invalid type raises error"""
        filter_obj = AdvancedFilter(test_db_session)
        with pytest.raises(FilterError, match="must be a list"):
            filter_obj.combine_filters("invalid", operator="AND")
    
    def test_combine_filters_invalid_operator(self, test_db_session):
        """Test combining filters with invalid operator raises error"""
        filter_obj = AdvancedFilter(test_db_session)
        with pytest.raises(FilterError, match="Invalid operator"):
            filter_obj.combine_filters([{"category": "test"}], operator="INVALID")
    
    def test_apply_preset_unread(self, test_db_session):
        """Test applying unread preset"""
        emails = [
            Email(gmail_id=f"email{i}", subject=f"Test {i}", from_email=f"test{i}@example.com",
                  read=read, date=datetime.now(UTC), category="test")
            for i, read in enumerate([True, False, True])
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.apply_preset("unread")
        results = query.all()
        
        assert len(results) == 1
    
    def test_apply_preset_this_week(self, test_db_session):
        """Test applying this_week preset"""
        now = datetime.now(UTC)
        emails = [
            Email(gmail_id=f"email{i}", subject=f"Test {i}", from_email=f"test{i}@example.com",
                  date=now - timedelta(days=days), category="test")
            for i, days in enumerate([1, 5, 10])
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.apply_preset("this_week")
        results = query.all()
        
        assert len(results) == 2  # Last 7 days
    
    def test_apply_preset_academic_only(self, test_db_session):
        """Test applying academic_only preset"""
        emails = [
            Email(gmail_id=f"email{i}", subject=f"Test {i}", from_email=f"test{i}@example.com",
                  category=cat, date=datetime.now(UTC))
            for i, cat in enumerate(["academic", "promotional", "academic"])
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.apply_preset("academic_only")
        results = query.all()
        
        assert len(results) == 2
    
    def test_apply_preset_starred(self, test_db_session):
        """Test applying starred preset"""
        emails = [
            Email(gmail_id=f"email{i}", subject=f"Test {i}", from_email=f"test{i}@example.com",
                  starred=starred, date=datetime.now(UTC), category="test")
            for i, starred in enumerate([True, False, True])
        ]
        test_db_session.add_all(emails)
        test_db_session.commit()
        
        filter_obj = AdvancedFilter(test_db_session)
        query = filter_obj.apply_preset("starred")
        results = query.all()
        
        assert len(results) == 2
    
    def test_apply_preset_invalid(self, test_db_session):
        """Test applying invalid preset raises error"""
        filter_obj = AdvancedFilter(test_db_session)
        with pytest.raises(FilterError, match="Unknown preset"):
            filter_obj.apply_preset("invalid_preset")
    
    def test_apply_preset_empty_name(self, test_db_session):
        """Test applying preset with empty name raises error"""
        filter_obj = AdvancedFilter(test_db_session)
        with pytest.raises(FilterError, match="cannot be empty"):
            filter_obj.apply_preset("")
    
    def test_apply_preset_invalid_type(self, test_db_session):
        """Test applying preset with invalid type raises error"""
        filter_obj = AdvancedFilter(test_db_session)
        with pytest.raises(FilterError, match="must be string"):
            filter_obj.apply_preset(None)
    
    def test_get_available_presets(self, test_db_session):
        """Test getting available presets"""
        filter_obj = AdvancedFilter(test_db_session)
        presets = filter_obj.get_available_presets()
        
        assert isinstance(presets, list)
        assert "unread" in presets
        assert "this_week" in presets
        assert "academic_only" in presets
    
    def test_save_search(self, test_db_session):
        """Test saving a search"""
        filter_obj = AdvancedFilter(test_db_session)
        saved = filter_obj.save_search(
            name="Test Search",
            query_params={"category": "academic", "read": False},
            user_id="user1"
        )
        
        assert saved is not None
        assert saved.name == "Test Search"
        assert saved.query_params == {"category": "academic", "read": False}
        assert saved.user_id == "user1"
    
    def test_save_search_empty_name(self, test_db_session):
        """Test saving search with empty name raises error"""
        filter_obj = AdvancedFilter(test_db_session)
        with pytest.raises(FilterError, match="cannot be empty"):
            filter_obj.save_search("", {"category": "test"})
    
    def test_save_search_invalid_params(self, test_db_session):
        """Test saving search with invalid params raises error"""
        filter_obj = AdvancedFilter(test_db_session)
        with pytest.raises(FilterError, match="must be a non-empty dictionary"):
            filter_obj.save_search("Test", None)
    
    def test_save_search_update_existing(self, test_db_session):
        """Test updating existing saved search"""
        filter_obj = AdvancedFilter(test_db_session)
        saved1 = filter_obj.save_search("Test Search", {"category": "academic"})
        saved2 = filter_obj.save_search("Test Search", {"category": "promotional"})
        
        assert saved1.id == saved2.id
        assert saved2.query_params == {"category": "promotional"}
    
    def test_load_search_by_id(self, test_db_session):
        """Test loading saved search by ID"""
        filter_obj = AdvancedFilter(test_db_session)
        saved = filter_obj.save_search("Test Search", {"category": "academic"})
        
        loaded = filter_obj.load_search(search_id=saved.id)
        
        assert loaded is not None
        assert loaded.id == saved.id
        assert loaded.name == "Test Search"
    
    def test_load_search_by_name(self, test_db_session):
        """Test loading saved search by name"""
        filter_obj = AdvancedFilter(test_db_session)
        saved = filter_obj.save_search("Test Search", {"category": "academic"})
        
        loaded = filter_obj.load_search(name="Test Search")
        
        assert loaded is not None
        assert loaded.id == saved.id
    
    def test_load_search_nonexistent(self, test_db_session):
        """Test loading nonexistent search returns None"""
        filter_obj = AdvancedFilter(test_db_session)
        loaded = filter_obj.load_search(search_id=9999)
        
        assert loaded is None
    
    def test_load_search_without_id_or_name(self, test_db_session):
        """Test loading search without ID or name raises error"""
        filter_obj = AdvancedFilter(test_db_session)
        with pytest.raises(FilterError, match="Either search_id or name must be provided"):
            filter_obj.load_search()
    
    def test_list_saved_searches(self, test_db_session):
        """Test listing saved searches"""
        filter_obj = AdvancedFilter(test_db_session)
        filter_obj.save_search("Search 1", {"category": "academic"})
        filter_obj.save_search("Search 2", {"category": "promotional"})
        
        searches = filter_obj.list_saved_searches()
        
        assert len(searches) == 2
    
    def test_list_saved_searches_with_user_id(self, test_db_session):
        """Test listing saved searches filtered by user_id"""
        filter_obj = AdvancedFilter(test_db_session)
        filter_obj.save_search("Search 1", {"category": "academic"}, user_id="user1")
        filter_obj.save_search("Search 2", {"category": "promotional"}, user_id="user2")
        
        searches = filter_obj.list_saved_searches(user_id="user1")
        
        assert len(searches) == 1
        assert searches[0].name == "Search 1"
    
    def test_delete_saved_search(self, test_db_session):
        """Test deleting saved search"""
        filter_obj = AdvancedFilter(test_db_session)
        saved = filter_obj.save_search("Test Search", {"category": "academic"})
        
        result = filter_obj.delete_saved_search(saved.id)
        
        assert result is True
        assert filter_obj.load_search(search_id=saved.id) is None
    
    def test_delete_saved_search_nonexistent(self, test_db_session):
        """Test deleting nonexistent search returns False"""
        filter_obj = AdvancedFilter(test_db_session)
        result = filter_obj.delete_saved_search(9999)
        
        assert result is False
    
    def test_delete_saved_search_with_user_id(self, test_db_session):
        """Test deleting saved search with user_id verification"""
        filter_obj = AdvancedFilter(test_db_session)
        saved = filter_obj.save_search("Test Search", {"category": "academic"}, user_id="user1")
        
        # Should not delete with wrong user_id
        result = filter_obj.delete_saved_search(saved.id, user_id="user2")
        assert result is False
        
        # Should delete with correct user_id
        result = filter_obj.delete_saved_search(saved.id, user_id="user1")
        assert result is True
    
    def test_repr(self, test_db_session):
        """Test string representation"""
        filter_obj = AdvancedFilter(test_db_session)
        repr_str = repr(filter_obj)
        assert "AdvancedFilter" in repr_str
