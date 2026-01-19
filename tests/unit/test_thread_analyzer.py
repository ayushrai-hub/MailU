"""
Test Module: ThreadAnalyzer

Tests against: Day 6 Phase 1 - Thread Analysis Requirements
Coverage Target: >90%
"""

import pytest
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from src.models.email_models import Email, Thread
from src.analysis.thread_analyzer import ThreadAnalyzer


class TestThreadAnalyzer:
    """Test suite for ThreadAnalyzer"""
    
    def test_init(self, test_db_session):
        """Test ThreadAnalyzer initialization"""
        analyzer = ThreadAnalyzer(test_db_session)
        assert analyzer.db_session == test_db_session
    
    def test_group_emails_by_thread(self, test_db_session):
        """Test grouping emails by thread_id"""
        # Create test emails
        email1 = Email(
            gmail_id="email1", thread_id="thread1", subject="Test 1",
            from_email="sender1@test.com", date=datetime.now()
        )
        email2 = Email(
            gmail_id="email2", thread_id="thread1", subject="Test 2",
            from_email="sender2@test.com", date=datetime.now() + timedelta(hours=1)
        )
        email3 = Email(
            gmail_id="email3", thread_id="thread2", subject="Test 3",
            from_email="sender3@test.com", date=datetime.now()
        )
        email4 = Email(
            gmail_id="email4", thread_id=None, subject="Standalone",
            from_email="sender4@test.com", date=datetime.now()
        )
        
        test_db_session.add_all([email1, email2, email3, email4])
        test_db_session.commit()
        
        # Test grouping
        analyzer = ThreadAnalyzer(test_db_session)
        grouped = analyzer.group_emails_by_thread()
        
        assert "thread1" in grouped
        assert "thread2" in grouped
        assert None in grouped  # Standalone emails
        assert len(grouped["thread1"]) == 2
        assert len(grouped["thread2"]) == 1
        assert len(grouped[None]) == 1
    
    def test_extract_thread_metadata(self, test_db_session):
        """Test thread metadata extraction"""
        # Create test emails
        email1 = Email(
            gmail_id="email1", thread_id="thread1", subject="Test Thread",
            from_email="sender1@test.com",
            to_emails=[{"email": "recipient@test.com"}],
            body_text="This is about assignments and deadlines",
            date=datetime.now() - timedelta(days=2)
        )
        email2 = Email(
            gmail_id="email2", thread_id="thread1", subject="Re: Test Thread",
            from_email="sender2@test.com",
            to_emails=[{"email": "sender1@test.com"}],
            body_text="Meeting scheduled for next week",
            date=datetime.now()
        )
        
        test_db_session.add_all([email1, email2])
        test_db_session.commit()
        
        analyzer = ThreadAnalyzer(test_db_session)
        emails = test_db_session.query(Email).filter(Email.thread_id == "thread1").all()
        
        metadata = analyzer.extract_thread_metadata(emails)
        
        assert metadata['message_count'] == 2
        assert "sender1@test.com" in metadata['participants']
        assert "sender2@test.com" in metadata['participants']
        assert metadata['subject'] == "Test Thread" or metadata['subject'] == "Re: Test Thread"
        assert metadata['date_range'][0] is not None
        assert metadata['date_range'][1] is not None
        assert metadata['last_activity'] is not None
    
    def test_analyze_thread(self, test_db_session):
        """Test analyzing a single thread"""
        # Create test emails
        email1 = Email(
            gmail_id="email1", thread_id="thread1", subject="Test Thread",
            from_email="sender1@test.com", date=datetime.now()
        )
        email2 = Email(
            gmail_id="email2", thread_id="thread1", subject="Re: Test Thread",
            from_email="sender2@test.com", date=datetime.now() + timedelta(hours=1)
        )
        
        test_db_session.add_all([email1, email2])
        test_db_session.commit()
        
        analyzer = ThreadAnalyzer(test_db_session)
        metadata = analyzer.analyze_thread("thread1")
        
        assert metadata['message_count'] == 2
        assert len(metadata['participants']) >= 2
        
        # Verify thread stored in database
        thread = test_db_session.query(Thread).filter(
            Thread.gmail_thread_id == "thread1"
        ).first()
        assert thread is not None
        assert thread.message_count == 2
    
    def test_analyze_all_threads(self, test_db_session):
        """Test analyzing all threads"""
        # Create test emails with multiple threads
        for i in range(3):
            email = Email(
                gmail_id=f"email{i+1}", thread_id=f"thread{(i%2)+1}",
                subject=f"Test {i+1}",
                from_email=f"sender{i+1}@test.com",
                date=datetime.now() - timedelta(hours=i)
            )
            test_db_session.add(email)
        
        test_db_session.commit()
        
        analyzer = ThreadAnalyzer(test_db_session)
        result = analyzer.analyze_all_threads()
        
        assert result['total_threads'] >= 2
        assert result['total_emails'] == 3
        assert 'threads_by_size' in result
        assert 'longest_thread' in result or result['total_threads'] == 0
    
    def test_store_thread(self, test_db_session):
        """Test storing thread in database"""
        # Create test email
        email = Email(
            gmail_id="email1", thread_id="thread1", subject="Test",
            from_email="sender@test.com", date=datetime.now()
        )
        test_db_session.add(email)
        test_db_session.commit()
        
        analyzer = ThreadAnalyzer(test_db_session)
        metadata = {
            'subject': 'Test Thread',
            'participants': ['sender@test.com', 'recipient@test.com'],
            'message_count': 1,
            'date_range': (datetime.now(), datetime.now()),
            'topics': ['test', 'assignment'],
            'last_activity': datetime.now()
        }
        
        analyzer._store_thread("thread1", metadata)
        
        # Verify thread stored
        thread = test_db_session.query(Thread).filter(
            Thread.gmail_thread_id == "thread1"
        ).first()
        assert thread is not None
        assert thread.subject == "Test Thread"
        assert thread.message_count == 1
        assert len(thread.participants) == 2
    
    def test_get_longest_threads(self, test_db_session):
        """Test getting longest threads"""
        # Create threads with different message counts
        for thread_id in ["thread1", "thread2", "thread3"]:
            thread = Thread(
                gmail_thread_id=thread_id,
                subject=f"Thread {thread_id}",
                message_count=int(thread_id[-1]) * 2,
                participants=[],
                last_message_date=datetime.now()
            )
            test_db_session.add(thread)
        
        test_db_session.commit()
        
        analyzer = ThreadAnalyzer(test_db_session)
        longest = analyzer.get_longest_threads(limit=2)
        
        assert len(longest) == 2
        assert longest[0]['message_count'] >= longest[1]['message_count']
    
    def test_get_most_active_threads(self, test_db_session):
        """Test getting most active threads"""
        # Create threads with different dates
        for i, thread_id in enumerate(["thread1", "thread2", "thread3"]):
            thread = Thread(
                gmail_thread_id=thread_id,
                subject=f"Thread {thread_id}",
                message_count=5,
                participants=[],
                last_message_date=datetime.now() - timedelta(days=i)
            )
            test_db_session.add(thread)
        
        test_db_session.commit()
        
        analyzer = ThreadAnalyzer(test_db_session)
        active = analyzer.get_most_active_threads(limit=2)
        
        assert len(active) == 2
        # Most recent should be first
        assert active[0]['last_message_date'] >= active[1]['last_message_date']
    
    def test_get_threads_with_most_participants(self, test_db_session):
        """Test getting threads with most participants"""
        # Create threads with different participant counts
        thread1 = Thread(
            gmail_thread_id="thread1",
            subject="Thread 1",
            message_count=5,
            participants=["a@test.com", "b@test.com", "c@test.com"],
            last_message_date=datetime.now()
        )
        thread2 = Thread(
            gmail_thread_id="thread2",
            subject="Thread 2",
            message_count=5,
            participants=["d@test.com"],
            last_message_date=datetime.now()
        )
        
        test_db_session.add_all([thread1, thread2])
        test_db_session.commit()
        
        analyzer = ThreadAnalyzer(test_db_session)
        result = analyzer.get_threads_with_most_participants(limit=2)
        
        assert len(result) == 2
        assert len(result[0]['participants']) >= len(result[1]['participants'])
    
    def test_extract_topics(self, test_db_session):
        """Test topic extraction"""
        analyzer = ThreadAnalyzer(test_db_session)
        
        # Test with academic keywords
        topics = analyzer._extract_topics(
            "Assignment due next week",
            "Please submit your homework assignment by the deadline."
        )
        
        assert len(topics) > 0
        assert 'assignment' in [t.lower() for t in topics] or any('assignment' in str(t).lower() for t in topics)
    
    def test_standalone_emails(self, test_db_session):
        """Test handling of emails without thread_id"""
        # Create standalone email
        email = Email(
            gmail_id="email1", thread_id=None, subject="Standalone",
            from_email="sender@test.com", date=datetime.now()
        )
        test_db_session.add(email)
        test_db_session.commit()
        
        analyzer = ThreadAnalyzer(test_db_session)
        grouped = analyzer.group_emails_by_thread()
        
        assert None in grouped
        assert len(grouped[None]) == 1
        
        # Analyze should handle standalone emails gracefully
        result = analyzer.analyze_all_threads()
        assert result['standalone_emails'] == 1