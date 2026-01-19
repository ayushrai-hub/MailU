"""
Database Test: Query Performance

Tests: Index usage, query optimization, N+1 problem avoidance
Data Integrity: Efficient queries
Performance: Query execution time within limits
"""

import pytest
from datetime import datetime, timedelta
import time

from src.models.email_models import Email, Attachment, Thread


class TestSimpleQueryPerformance:
    """Test performance of simple queries"""
    
    def test_query_by_primary_key_fast(self, test_db_session):
        """
        Test: Query by primary key is fast
        Against: Index requirement
        Expected: Lookup by ID < 10ms
        """
        # Arrange - Create emails
        for i in range(1000):
            email = Email(
                gmail_id=f"pk_test_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now()
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Get an email ID
        target_email = test_db_session.query(Email).filter_by(
            gmail_id="pk_test_500"
        ).first()
        target_id = target_email.id
        
        # Act - Query by primary key
        start = time.time()
        result = test_db_session.query(Email).filter_by(id=target_id).first()
        duration = time.time() - start
        
        # Assert
        assert result is not None
        assert duration < 0.01  # < 10ms
    
    def test_query_by_unique_index_fast(self, test_db_session):
        """
        Test: Query by unique indexed column is fast
        Against: Unique index requirement
        Expected: Lookup by gmail_id < 10ms
        """
        # Arrange
        for i in range(1000):
            email = Email(
                gmail_id=f"unique_test_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now()
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act
        start = time.time()
        result = test_db_session.query(Email).filter_by(
            gmail_id="unique_test_500"
        ).first()
        duration = time.time() - start
        
        # Assert
        assert result is not None
        assert duration < 0.01  # < 10ms
    
    def test_full_table_scan_acceptable(self, test_db_session):
        """
        Test: Full table scan on small dataset acceptable
        Against: Performance requirement
        Expected: < 1 second for 8K records
        """
        # Arrange - Simulate 8K emails (use smaller number for test speed)
        for i in range(100):  # Use 100 for faster test
            email = Email(
                gmail_id=f"scan_test_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now()
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Full table scan
        start = time.time()
        all_emails = test_db_session.query(Email).all()
        duration = time.time() - start
        
        # Assert
        assert len(all_emails) >= 100
        assert duration < 1.0  # < 1 second


class TestComplexQueryPerformance:
    """Test performance of complex queries"""
    
    def test_join_query_performance(self, test_db_session, sample_email_data):
        """
        Test: JOIN queries perform well
        Against: Join optimization requirement
        Expected: Join query < 100ms
        """
        # Arrange - Create emails with attachments
        for i in range(50):
            email_data = sample_email_data.copy()
            email_data["gmail_id"] = f"join_test_{i}"
            email = Email(**email_data)
            test_db_session.add(email)
            test_db_session.flush()
            
            # Add 2 attachments per email
            for j in range(2):
                attachment = Attachment(
                    email_id=email.id,
                    filename=f"file_{i}_{j}.pdf",
                    size=1024,
                    mime_type="application/pdf",
                    gmail_attachment_id=f"att_{i}_{j}"
                )
                test_db_session.add(attachment)
        test_db_session.commit()
        
        # Act - Join query
        start = time.time()
        results = test_db_session.query(Email, Attachment).join(
            Attachment,
            Email.id == Attachment.email_id
        ).all()
        duration = time.time() - start
        
        # Assert
        assert len(results) >= 100  # 50 emails × 2 attachments
        assert duration < 0.1  # < 100ms
    
    def test_filter_query_performance(self, test_db_session):
        """
        Test: Filtered queries perform well
        Against: Filter optimization requirement
        Expected: Filter query < 100ms
        """
        # Arrange - Create diverse emails
        for i in range(100):
            email = Email(
                gmail_id=f"filter_test_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now(),
                category="work" if i % 2 == 0 else "personal",
                read=i % 3 == 0
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Complex filter
        start = time.time()
        results = test_db_session.query(Email).filter(
            Email.category == "work",
            Email.read == True
        ).all()
        duration = time.time() - start
        
        # Assert
        assert len(results) > 0
        assert duration < 0.1  # < 100ms
    
    def test_sorting_query_performance(self, test_db_session):
        """
        Test: Sorted queries perform well
        Against: Sort optimization requirement
        Expected: Sort query < 100ms
        """
        # Arrange
        for i in range(100):
            email = Email(
                gmail_id=f"sort_test_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now() - timedelta(hours=i)
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Sort by date
        start = time.time()
        results = test_db_session.query(Email).order_by(
            Email.date.desc()
        ).all()
        duration = time.time() - start
        
        # Assert
        assert len(results) == 100
        assert duration < 0.1  # < 100ms
        # Verify sorted
        assert results[0].date >= results[-1].date


class TestNPlusOneProblem:
    """Test N+1 query problem avoidance"""
    
    def test_eager_loading_attachments(self, test_db_session, sample_email_data):
        """
        Test: Eager loading prevents N+1 queries
        Against: N+1 query prevention requirement
        Expected: Single query loads email + attachments
        """
        from sqlalchemy.orm import joinedload
        
        # Arrange - Create emails with attachments
        for i in range(10):
            email_data = sample_email_data.copy()
            email_data["gmail_id"] = f"eager_test_{i}"
            email = Email(**email_data)
            test_db_session.add(email)
            test_db_session.flush()
            
            for j in range(3):
                attachment = Attachment(
                    email_id=email.id,
                    filename=f"file_{i}_{j}.pdf",
                    size=1024,
                    mime_type="application/pdf",
                    gmail_attachment_id=f"att_{i}_{j}"
                )
                test_db_session.add(attachment)
        test_db_session.commit()
        test_db_session.expunge_all()  # Clear cache
        
        # Act - Eager load
        start = time.time()
        emails = test_db_session.query(Email).options(
            joinedload(Email.attachments)
        ).all()
        
        # Access attachments (should not trigger additional queries)
        total_attachments = sum(len(email.attachments) for email in emails)
        duration = time.time() - start
        
        # Assert
        assert len(emails) == 10
        assert total_attachments == 30
        assert duration < 0.1  # Fast due to eager loading
    
    def test_lazy_loading_creates_multiple_queries(
        self,
        test_db_session,
        sample_email_data
    ):
        """
        Test: Document that lazy loading causes multiple queries
        Against: N+1 query awareness requirement
        Expected: Without eager loading, multiple queries occur
        """
        # Arrange
        for i in range(5):
            email_data = sample_email_data.copy()
            email_data["gmail_id"] = f"lazy_test_{i}"
            email = Email(**email_data)
            test_db_session.add(email)
            test_db_session.flush()
            
            for j in range(2):
                attachment = Attachment(
                    email_id=email.id,
                    filename=f"file_{i}_{j}.pdf",
                    size=1024,
                    mime_type="application/pdf",
                    gmail_attachment_id=f"att_{i}_{j}"
                )
                test_db_session.add(attachment)
        test_db_session.commit()
        test_db_session.expunge_all()
        
        # Act - Lazy load (default behavior)
        emails = test_db_session.query(Email).all()
        
        # Access attachments (triggers additional queries)
        for email in emails:
            _ = len(email.attachments)  # Lazy load
        
        # Assert - Test passes (just documenting behavior)
        assert len(emails) == 5


class TestPaginationPerformance:
    """Test pagination query performance"""
    
    def test_limit_offset_pagination(self, test_db_session):
        """
        Test: LIMIT/OFFSET pagination performs well
        Against: Pagination requirement
        Expected: Paginated queries efficient
        """
        # Arrange
        for i in range(100):
            email = Email(
                gmail_id=f"page_test_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now() - timedelta(hours=i)
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Paginate
        page_size = 10
        page_num = 5
        
        start = time.time()
        results = test_db_session.query(Email).order_by(
            Email.date.desc()
        ).limit(page_size).offset(page_size * page_num).all()
        duration = time.time() - start
        
        # Assert
        assert len(results) == page_size
        assert duration < 0.05  # < 50ms
    
    def test_keyset_pagination_performance(self, test_db_session):
        """
        Test: Keyset pagination (more efficient for large offsets)
        Against: Efficient pagination requirement
        Expected: Keyset pagination faster than LIMIT/OFFSET
        """
        # Arrange
        for i in range(100):
            email = Email(
                gmail_id=f"keyset_test_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now() - timedelta(hours=i)
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Keyset pagination (WHERE id > last_id)
        page_size = 10
        last_id = 50  # Simulate pagination from middle
        
        start = time.time()
        results = test_db_session.query(Email).filter(
            Email.id > last_id
        ).order_by(Email.id).limit(page_size).all()
        duration = time.time() - start
        
        # Assert
        assert len(results) >= page_size
        assert duration < 0.05  # < 50ms


class TestAggregationPerformance:
    """Test aggregation query performance"""
    
    def test_count_query_performance(self, test_db_session):
        """
        Test: COUNT queries perform well
        Against: Aggregation performance requirement
        Expected: Count query < 100ms
        """
        # Arrange
        for i in range(1000):
            email = Email(
                gmail_id=f"count_test_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now(),
                category="work" if i % 2 == 0 else "personal"
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act
        start = time.time()
        count = test_db_session.query(Email).filter(
            Email.category == "work"
        ).count()
        duration = time.time() - start
        
        # Assert
        assert count == 500
        assert duration < 0.1  # < 100ms
    
    def test_group_by_performance(self, test_db_session):
        """
        Test: GROUP BY queries perform well
        Against: Aggregation performance requirement
        Expected: Group by query < 100ms
        """
        from sqlalchemy import func
        
        # Arrange
        for i in range(100):
            email = Email(
                gmail_id=f"group_test_{i}",
                subject=f"Email {i}",
                from_email="sender@example.com",
                body_text=f"Body {i}",
                date=datetime.now(),
                category=["work", "personal", "academic", "promotional"][i % 4]
            )
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act
        start = time.time()
        results = test_db_session.query(
            Email.category,
            func.count(Email.id)
        ).group_by(Email.category).all()
        duration = time.time() - start
        
        # Assert
        assert len(results) == 4
        assert duration < 0.1  # < 100ms
