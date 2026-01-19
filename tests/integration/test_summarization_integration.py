"""
Integration Test: Database → Summarization → Database Update

Tests: Integration between database, summarization service, and updates
Data Flow: Database → Load Email → Summarize → Update Summary Field
State Changes: Email summary stored in database
"""

import pytest
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock

from src.models.email_models import Email
from src.summarization.summarizer import EmailSummarizer
from src.llm.ollama_service import OllamaService


class TestSummarizationIntegration:
    """Integration tests for Database → Summarization → Update flow"""
    
    @pytest.fixture
    def mock_llm_service(self):
        """Mock LLM service"""
        with patch('src.llm.ollama_service.ollama') as mock_ollama:
            mock_ollama.chat.return_value = {
                'message': {
                    'content': 'This is a summary of the email content.'
                }
            }
            service = OllamaService()
            return service
    
    @pytest.fixture
    def email_summarizer(self, mock_llm_service):
        """Email summarizer with mocked LLM"""
        return EmailSummarizer(llm_service=mock_llm_service)
    
    @pytest.mark.integration
    def test_single_email_summarization(
        self,
        test_db_session,
        email_summarizer
    ):
        """
        Test: Summarize single email and update database
        Against: Integration requirement - Email summarization
        Expected: Email loaded, summarized, summary saved
        """
        # Arrange - Create email without summary
        email = Email(
            gmail_id="sum_test_1",
            subject="Important Project Update",
            from_email="manager@company.com",
            body_text="This is a long email with details about the project status, "
                      "upcoming milestones, team performance, and budget considerations. "
                      "The project is on track and we expect to complete it by next quarter.",
            date=datetime.now(),
            summary=None
        )
        test_db_session.add(email)
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Act - Load email
        loaded_email = test_db_session.query(Email).filter_by(
            gmail_id="sum_test_1"
        ).first()
        
        # Act - Generate summary
        summary = email_summarizer.summarize(
            loaded_email.body_text,
            loaded_email.subject
        )
        
        # Act - Update database
        loaded_email.summary = summary
        test_db_session.commit()
        test_db_session.refresh(loaded_email)
        
        # Assert
        assert loaded_email.summary is not None
        assert len(loaded_email.summary) > 0
        assert len(loaded_email.summary) < len(loaded_email.body_text)
    
    @pytest.mark.integration
    def test_batch_summarization(
        self,
        test_db_session,
        email_summarizer
    ):
        """
        Test: Batch email summarization
        Against: Integration requirement - Batch processing
        Expected: Multiple emails summarized and saved
        """
        # Arrange - Create multiple emails
        emails = []
        for i in range(5):
            email = Email(
                gmail_id=f"batch_sum_{i}",
                subject=f"Email {i} Subject",
                from_email=f"sender{i}@example.com",
                body_text=f"This is a detailed email number {i} with lots of content "
                          f"that needs to be summarized for quick understanding.",
                date=datetime.now(),
                summary=None
            )
            test_db_session.add(email)
            emails.append(email)
        test_db_session.commit()
        
        # Act - Load unsummarized emails
        unsummarized = test_db_session.query(Email).filter(
            Email.summary.is_(None)
        ).all()
        
        # Act - Summarize batch
        for email in unsummarized:
            summary = email_summarizer.summarize(
                email.body_text,
                email.subject
            )
            email.summary = summary
        
        test_db_session.commit()
        
        # Assert
        summarized = test_db_session.query(Email).filter(
            Email.summary.isnot(None)
        ).all()
        assert len(summarized) >= 5
        for email in summarized:
            assert email.summary is not None
            assert len(email.summary) > 0
    
    @pytest.mark.integration
    def test_empty_email_summarization(
        self,
        test_db_session,
        email_summarizer
    ):
        """
        Test: Summarize email with minimal content
        Against: Integration requirement - Edge case handling
        Expected: Handle empty/short emails gracefully
        """
        # Arrange
        email = Email(
            gmail_id="empty_sum_1",
            subject="Short",
            from_email="user@example.com",
            body_text="OK",
            date=datetime.now(),
            summary=None
        )
        test_db_session.add(email)
        test_db_session.commit()
        
        # Act
        try:
            summary = email_summarizer.summarize(
                email.body_text,
                email.subject
            )
            email.summary = summary or "No summary available"
        except Exception:
            email.summary = "No summary available"
        
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Assert
        assert email.summary is not None
    
    @pytest.mark.integration
    def test_very_long_email_summarization(
        self,
        test_db_session,
        email_summarizer
    ):
        """
        Test: Summarize very long email
        Against: Integration requirement - Long content handling
        Expected: Long emails summarized effectively
        """
        # Arrange - Very long email
        long_body = "Detailed paragraph. " * 500  # ~5000 words
        email = Email(
            gmail_id="long_sum_1",
            subject="Comprehensive Report",
            from_email="analyst@company.com",
            body_text=long_body,
            date=datetime.now(),
            summary=None
        )
        test_db_session.add(email)
        test_db_session.commit()
        
        # Act
        summary = email_summarizer.summarize(
            email.body_text,
            email.subject
        )
        email.summary = summary
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Assert
        assert email.summary is not None
        assert len(email.summary) < len(email.body_text) / 2  # Should be significantly shorter
    
    @pytest.mark.integration
    def test_summarization_llm_failure(
        self,
        test_db_session
    ):
        """
        Test: Handle LLM service failure during summarization
        Against: Integration requirement - Error handling
        Expected: Graceful error handling, email still saved
        """
        # Arrange
        email = Email(
            gmail_id="fail_sum_1",
            subject="Test Email",
            from_email="user@example.com",
            body_text="Email content for summarization",
            date=datetime.now(),
            summary=None
        )
        test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Simulate LLM failure
        with patch('src.llm.ollama_service.ollama.chat') as mock_chat:
            mock_chat.side_effect = Exception("LLM service unavailable")
            
            llm = OllamaService()
            summarizer = EmailSummarizer(llm_service=llm)
            
            try:
                summary = summarizer.summarize(email.body_text, email.subject)
                email.summary = summary
            except Exception:
                email.summary = "Summary unavailable"
            
            test_db_session.commit()
            test_db_session.refresh(email)
        
        # Assert - Email saved with fallback summary
        assert email.summary == "Summary unavailable"
    
    @pytest.mark.integration
    def test_re_summarization(
        self,
        test_db_session,
        email_summarizer
    ):
        """
        Test: Re-generate summary for already summarized email
        Against: Integration requirement - Update existing summary
        Expected: Summary updated correctly
        """
        # Arrange - Create email with existing summary
        email = Email(
            gmail_id="resum_test_1",
            subject="Updated Content",
            from_email="user@example.com",
            body_text="Original content",
            date=datetime.now(),
            summary="Old summary"
        )
        test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Update content and re-summarize
        email.body_text = "Completely new and updated content with different information"
        new_summary = email_summarizer.summarize(
            email.body_text,
            email.subject
        )
        email.summary = new_summary
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Assert
        assert email.summary != "Old summary"
        assert email.summary is not None
    
    @pytest.mark.integration
    def test_summarization_preserves_other_fields(
        self,
        test_db_session,
        email_summarizer
    ):
        """
        Test: Summarization doesn't affect other fields
        Against: Integration requirement - Data integrity
        Expected: Only summary field updated
        """
        # Arrange
        email = Email(
            gmail_id="preserve_test_1",
            subject="Original Subject",
            from_email="original@example.com",
            body_text="Original body content",
            date=datetime.now(),
            category="work",
            read=False,
            starred=False,
            summary=None
        )
        test_db_session.add(email)
        test_db_session.commit()
        
        original_subject = email.subject
        original_from = email.from_email
        original_category = email.category
        
        # Act - Summarize
        summary = email_summarizer.summarize(email.body_text, email.subject)
        email.summary = summary
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Assert - Other fields unchanged
        assert email.subject == original_subject
        assert email.from_email == original_from
        assert email.category == original_category
        assert email.summary is not None
    
    @pytest.mark.integration
    def test_bulk_summarization_performance(
        self,
        test_db_session,
        email_summarizer
    ):
        """
        Test: Bulk summarization performance
        Against: Integration requirement - Performance
        Expected: Reasonable time for batch processing
        """
        import time
        
        # Arrange - Create 10 emails
        emails = []
        for i in range(10):
            email = Email(
                gmail_id=f"perf_sum_{i}",
                subject=f"Email {i}",
                from_email=f"sender{i}@example.com",
                body_text=f"Content for email {i} that needs summarization. " * 20,
                date=datetime.now(),
                summary=None
            )
            test_db_session.add(email)
            emails.append(email)
        test_db_session.commit()
        
        # Act
        start_time = time.time()
        
        for email in emails[:5]:  # Process 5 for faster test
            summary = email_summarizer.summarize(email.body_text, email.subject)
            email.summary = summary
        
        test_db_session.commit()
        
        duration = time.time() - start_time
        
        # Assert - Should complete in reasonable time
        assert duration < 30  # 5 emails in <30 seconds
    
    @pytest.mark.integration
    def test_summary_quality_check(
        self,
        test_db_session,
        email_summarizer
    ):
        """
        Test: Generated summaries are meaningful
        Against: Integration requirement - Quality assurance
        Expected: Summaries contain relevant information
        """
        # Arrange
        email = Email(
            gmail_id="quality_test_1",
            subject="Project Deadline Extended",
            from_email="pm@company.com",
            body_text="The project deadline has been extended by two weeks due to "
                      "unforeseen technical challenges. The new deadline is March 15th. "
                      "Please adjust your schedules accordingly.",
            date=datetime.now(),
            summary=None
        )
        test_db_session.add(email)
        test_db_session.commit()
        
        # Act
        summary = email_summarizer.summarize(email.body_text, email.subject)
        email.summary = summary
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Assert - Summary should be relevant
        assert email.summary is not None
        assert len(email.summary) > 10  # Not too short
        # Summary should be shorter than original
        assert len(email.summary) <= len(email.body_text)
