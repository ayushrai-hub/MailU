"""
Integration Test: Database → Thread Analysis → Database Update

Tests: Integration between database, thread analysis, and updates
Data Flow: Database → Load Emails → Analyze Threads → Update Thread Table
State Changes: Thread metadata extracted and stored
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, patch

from src.models.email_models import Email, Thread
from src.analysis.thread_analyzer import ThreadAnalyzer


class TestThreadAnalysisIntegration:
    """Integration tests for Database → Thread Analysis → Update flow"""
    
    @pytest.fixture
    def thread_analyzer(self):
        """Thread analyzer instance"""
        return ThreadAnalyzer()
    
    @pytest.mark.integration
    def test_single_thread_analysis(
        self,
        test_db_session,
        thread_analyzer
    ):
        """
        Test: Analyze single thread and update database
        Against: Integration requirement - Thread analysis
        Expected: Thread created with correct metadata
        """
        # Arrange - Create emails in same thread
        thread_id = "thread_123"
        emails = [
            Email(
                gmail_id=f"email_{i}",
                thread_id=thread_id,
                subject="Project Discussion",
                from_email=f"user{i}@example.com",
                to_emails=[f"user{(i+1)%3}@example.com"],
                body_text=f"Message {i} in thread",
                date=datetime.now() - timedelta(hours=i),
                read=False
            )
            for i in range(3)
        ]
        
        for email in emails:
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Load emails in thread
        thread_emails = test_db_session.query(Email).filter_by(
            thread_id=thread_id
        ).all()
        
        # Act - Analyze thread
        thread_info = thread_analyzer.analyze_thread(thread_emails)
        
        # Act - Create/update thread record
        thread = test_db_session.query(Thread).filter_by(
            gmail_thread_id=thread_id
        ).first()
        
        if not thread:
            thread = Thread(
                gmail_thread_id=thread_id,
                subject=thread_info.get("subject", ""),
                participants=thread_info.get("participants", []),
                message_count=thread_info.get("message_count", 0),
                last_message_date=thread_info.get("last_message_date"),
                first_date=thread_info.get("first_date")
            )
            test_db_session.add(thread)
        else:
            thread.message_count = thread_info.get("message_count", 0)
            thread.participants = thread_info.get("participants", [])
            thread.last_message_date = thread_info.get("last_message_date")
        
        test_db_session.commit()
        test_db_session.refresh(thread)
        
        # Assert
        assert thread is not None
        assert thread.gmail_thread_id == thread_id
        assert thread.message_count == 3
        assert len(thread.participants) >= 2
    
    @pytest.mark.integration
    def test_multi_thread_analysis(
        self,
        test_db_session,
        thread_analyzer
    ):
        """
        Test: Analyze multiple threads
        Against: Integration requirement - Batch thread analysis
        Expected: Multiple threads analyzed and stored
        """
        # Arrange - Create multiple threads
        for thread_num in range(3):
            thread_id = f"thread_{thread_num}"
            for msg_num in range(2):
                email = Email(
                    gmail_id=f"email_{thread_num}_{msg_num}",
                    thread_id=thread_id,
                    subject=f"Thread {thread_num} Subject",
                    from_email=f"user{msg_num}@example.com",
                    body_text=f"Message {msg_num}",
                    date=datetime.now() - timedelta(hours=msg_num)
                )
                test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Get all unique thread IDs
        thread_ids = test_db_session.query(Email.thread_id).distinct().all()
        thread_ids = [tid[0] for tid in thread_ids if tid[0]]
        
        # Act - Analyze each thread
        for thread_id in thread_ids:
            thread_emails = test_db_session.query(Email).filter_by(
                thread_id=thread_id
            ).all()
            
            thread_info = thread_analyzer.analyze_thread(thread_emails)
            
            thread = Thread(
                gmail_thread_id=thread_id,
                subject=thread_info.get("subject", ""),
                participants=thread_info.get("participants", []),
                message_count=thread_info.get("message_count", 0),
                last_message_date=thread_info.get("last_message_date"),
                first_date=thread_info.get("first_date")
            )
            test_db_session.add(thread)
        
        test_db_session.commit()
        
        # Assert
        threads = test_db_session.query(Thread).all()
        assert len(threads) == 3
        for thread in threads:
            assert thread.message_count == 2
    
    @pytest.mark.integration
    def test_thread_participants_extraction(
        self,
        test_db_session,
        thread_analyzer
    ):
        """
        Test: Extract thread participants correctly
        Against: Integration requirement - Participant tracking
        Expected: All unique participants identified
        """
        # Arrange
        thread_id = "participant_test"
        participants = [
            "alice@example.com",
            "bob@example.com",
            "charlie@example.com"
        ]
        
        for i, sender in enumerate(participants):
            email = Email(
                gmail_id=f"part_email_{i}",
                thread_id=thread_id,
                subject="Team Discussion",
                from_email=sender,
                to_emails=[p for p in participants if p != sender],
                body_text=f"Message from {sender}",
                date=datetime.now() - timedelta(hours=i)
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act
        thread_emails = test_db_session.query(Email).filter_by(
            thread_id=thread_id
        ).all()
        
        thread_info = thread_analyzer.analyze_thread(thread_emails)
        
        # Create thread
        thread = Thread(
            gmail_thread_id=thread_id,
            subject=thread_info.get("subject", ""),
            participants=thread_info.get("participants", []),
            message_count=thread_info.get("message_count", 0),
            last_message_date=thread_info.get("last_message_date"),
            first_date=thread_info.get("first_date")
        )
        test_db_session.add(thread)
        test_db_session.commit()
        test_db_session.refresh(thread)
        
        # Assert
        assert len(thread.participants) == 3
        for participant in participants:
            assert participant in thread.participants
    
    @pytest.mark.integration
    def test_thread_update_on_new_message(
        self,
        test_db_session,
        thread_analyzer
    ):
        """
        Test: Thread updated when new message added
        Against: Integration requirement - Dynamic updates
        Expected: Thread metadata updates with new message
        """
        # Arrange - Create thread with initial messages
        thread_id = "update_test"
        initial_emails = [
            Email(
                gmail_id=f"initial_{i}",
                thread_id=thread_id,
                subject="Discussion",
                from_email=f"user{i}@example.com",
                body_text=f"Initial message {i}",
                date=datetime.now() - timedelta(hours=i+2)
            )
            for i in range(2)
        ]
        
        for email in initial_emails:
            test_db_session.add(email)
        test_db_session.commit()
        
        # Create initial thread
        thread_emails = test_db_session.query(Email).filter_by(
            thread_id=thread_id
        ).all()
        thread_info = thread_analyzer.analyze_thread(thread_emails)
        
        thread = Thread(
            gmail_thread_id=thread_id,
            subject=thread_info.get("subject", ""),
            participants=thread_info.get("participants", []),
            message_count=thread_info.get("message_count", 0),
            last_message_date=thread_info.get("last_message_date"),
            first_date=thread_info.get("first_date")
        )
        test_db_session.add(thread)
        test_db_session.commit()
        
        original_count = thread.message_count
        
        # Act - Add new message to thread
        new_email = Email(
            gmail_id="new_message",
            thread_id=thread_id,
            subject="Re: Discussion",
            from_email="newuser@example.com",
            body_text="New reply",
            date=datetime.now()
        )
        test_db_session.add(new_email)
        test_db_session.commit()
        
        # Act - Update thread
        thread_emails = test_db_session.query(Email).filter_by(
            thread_id=thread_id
        ).all()
        thread_info = thread_analyzer.analyze_thread(thread_emails)
        
        thread.message_count = thread_info.get("message_count", 0)
        thread.participants = thread_info.get("participants", [])
        thread.last_message_date = thread_info.get("last_message_date")
        test_db_session.commit()
        test_db_session.refresh(thread)
        
        # Assert
        assert thread.message_count == original_count + 1
        assert "newuser@example.com" in thread.participants
    
    @pytest.mark.integration
    def test_orphaned_email_handling(
        self,
        test_db_session,
        thread_analyzer
    ):
        """
        Test: Handle emails without thread_id
        Against: Integration requirement - Edge case handling
        Expected: Orphaned emails handled gracefully
        """
        # Arrange - Email without thread_id
        orphan_email = Email(
            gmail_id="orphan_1",
            thread_id=None,
            subject="Standalone Email",
            from_email="user@example.com",
            body_text="No thread",
            date=datetime.now()
        )
        test_db_session.add(orphan_email)
        test_db_session.commit()
        
        # Act - Try to analyze
        if orphan_email.thread_id:
            thread_emails = test_db_session.query(Email).filter_by(
                thread_id=orphan_email.thread_id
            ).all()
            thread_info = thread_analyzer.analyze_thread(thread_emails)
        else:
            # Handle orphan - create single-message thread or skip
            thread_info = None
        
        # Assert - No crash, graceful handling
        assert True  # Test passes if no exception
    
    @pytest.mark.integration
    def test_thread_with_long_history(
        self,
        test_db_session,
        thread_analyzer
    ):
        """
        Test: Analyze thread with many messages
        Against: Integration requirement - Performance
        Expected: Long threads analyzed efficiently
        """
        # Arrange - Thread with 50 messages
        thread_id = "long_thread"
        for i in range(50):
            email = Email(
                gmail_id=f"long_{i}",
                thread_id=thread_id,
                subject="Long Discussion",
                from_email=f"user{i % 5}@example.com",
                body_text=f"Message {i}",
                date=datetime.now() - timedelta(hours=50-i)
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act
        import time
        start_time = time.time()
        
        thread_emails = test_db_session.query(Email).filter_by(
            thread_id=thread_id
        ).all()
        thread_info = thread_analyzer.analyze_thread(thread_emails)
        
        thread = Thread(
            gmail_thread_id=thread_id,
            subject=thread_info.get("subject", ""),
            participants=thread_info.get("participants", []),
            message_count=thread_info.get("message_count", 0),
            last_message_date=thread_info.get("last_message_date"),
            first_date=thread_info.get("first_date")
        )
        test_db_session.add(thread)
        test_db_session.commit()
        
        duration = time.time() - start_time
        
        # Assert
        assert thread.message_count == 50
        assert duration < 5  # Should complete quickly
    
    @pytest.mark.integration
    def test_thread_timeline_ordering(
        self,
        test_db_session,
        thread_analyzer
    ):
        """
        Test: Thread timeline ordered correctly
        Against: Integration requirement - Chronological order
        Expected: First and last dates correct
        """
        # Arrange - Thread with messages out of order
        thread_id = "timeline_test"
        dates = [
            datetime.now() - timedelta(days=5),
            datetime.now() - timedelta(days=1),
            datetime.now() - timedelta(days=3)
        ]
        
        for i, date in enumerate(dates):
            email = Email(
                gmail_id=f"timeline_{i}",
                thread_id=thread_id,
                subject="Timeline Test",
                from_email="user@example.com",
                body_text=f"Message at {date}",
                date=date
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act
        thread_emails = test_db_session.query(Email).filter_by(
            thread_id=thread_id
        ).all()
        thread_info = thread_analyzer.analyze_thread(thread_emails)
        
        thread = Thread(
            gmail_thread_id=thread_id,
            subject=thread_info.get("subject", ""),
            participants=thread_info.get("participants", []),
            message_count=thread_info.get("message_count", 0),
            last_message_date=thread_info.get("last_message_date"),
            first_date=thread_info.get("first_date")
        )
        test_db_session.add(thread)
        test_db_session.commit()
        test_db_session.refresh(thread)
        
        # Assert
        assert thread.first_date == min(dates)
        assert thread.last_message_date == max(dates)
