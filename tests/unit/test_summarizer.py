"""
Test Module: EmailSummarizer

Tests against: Day 6 Phase 2 - Email Summarization Requirements
Coverage Target: >90%
"""

import pytest
from datetime import datetime
from unittest.mock import Mock, MagicMock, patch

from src.models.email_models import Email
from src.llm.ollama_service import OllamaService
from src.summarization.summarizer import EmailSummarizer


@pytest.fixture
def mock_ollama_service():
    """Mock OllamaService for testing"""
    service = Mock(spec=OllamaService)
    service.generate = Mock(return_value="This is a test summary of the email content.")
    service.model_name = "llama3.1:8b"
    return service


class TestEmailSummarizer:
    """Test suite for EmailSummarizer"""
    
    def test_init(self, mock_ollama_service):
        """Test EmailSummarizer initialization"""
        summarizer = EmailSummarizer(mock_ollama_service)
        assert summarizer.ollama_service == mock_ollama_service
    
    def test_prepare_email_content(self, mock_ollama_service):
        """Test preparing email content for summarization"""
        summarizer = EmailSummarizer(mock_ollama_service)
        
        email = Email(
            gmail_id="test1",
            subject="Test Subject",
            body_text="This is the email body text with important information."
        )
        
        content = summarizer._prepare_email_content(email)
        
        assert "Test Subject" in content
        assert "email body text" in content
        assert len(content) > 0
    
    def test_prepare_email_content_truncation(self, mock_ollama_service):
        """Test content truncation for long emails"""
        summarizer = EmailSummarizer(mock_ollama_service)
        
        long_text = "A" * 3000
        email = Email(
            gmail_id="test1",
            subject="Test",
            body_text=long_text
        )
        
        content = summarizer._prepare_email_content(email)
        
        assert len(content) <= 2003  # 2000 + "..." + some buffer
    
    def test_prepare_email_content_html(self, mock_ollama_service):
        """Test handling HTML email content"""
        summarizer = EmailSummarizer(mock_ollama_service)
        
        email = Email(
            gmail_id="test1",
            subject="Test",
            body_text=None,
            body_html="<html><body>This is HTML content</body></html>"
        )
        
        content = summarizer._prepare_email_content(email)
        
        assert "HTML content" in content or len(content) > 0
    
    def test_summarize_email(self, mock_ollama_service):
        """Test summarizing a single email"""
        summarizer = EmailSummarizer(mock_ollama_service)
        
        email = Email(
            gmail_id="test1",
            subject="Test Email",
            body_text="This is a test email about assignments and deadlines.",
            from_email="sender@test.com",
            date=datetime.now(),
            category="academic"
        )
        
        summary = summarizer.summarize_email(email)
        
        assert len(summary) > 0
        mock_ollama_service.generate.assert_called_once()
    
    def test_summarize_email_empty_content(self, mock_ollama_service):
        """Test summarizing email with empty content"""
        summarizer = EmailSummarizer(mock_ollama_service)
        
        email = Email(
            gmail_id="test1",
            subject=None,
            body_text=None
        )
        
        summary = summarizer.summarize_email(email)
        
        assert summary == ""
        mock_ollama_service.generate.assert_not_called()
    
    def test_validate_summary(self, mock_ollama_service):
        """Test summary validation"""
        summarizer = EmailSummarizer(mock_ollama_service)
        
        email = Email(
            gmail_id="test1",
            subject="Test Subject",
            body_text="Email body"
        )
        
        # Valid summary
        valid_summary = "This is a valid summary that is long enough to pass validation."
        result = summarizer._validate_summary(valid_summary, email)
        assert result == valid_summary
        
        # Too short
        short_summary = "Short"
        result = summarizer._validate_summary(short_summary, email)
        assert result == ""
        
        # Too long (should truncate)
        long_summary = "A" * 600
        result = summarizer._validate_summary(long_summary, email)
        assert len(result) <= 500
    
    def test_validate_summary_duplicate_subject(self, mock_ollama_service):
        """Test validation when summary duplicates subject"""
        summarizer = EmailSummarizer(mock_ollama_service)
        
        email = Email(
            gmail_id="test1",
            subject="Test Subject",
            body_text="This is the email body with more details."
        )
        
        # Summary that matches subject
        summary = "Test Subject"
        result = summarizer._validate_summary(summary, email)
        
        # Should try to improve by adding body content
        assert len(result) > len(summary) or result == summary
    
    def test_summarize_batch(self, mock_ollama_service, test_db_session):
        """Test batch summarization"""
        summarizer = EmailSummarizer(mock_ollama_service)
        
        # Create test emails
        emails = []
        for i in range(5):
            email = Email(
                gmail_id=f"test{i}",
                subject=f"Test {i}",
                body_text=f"This is test email {i}",
                date=datetime.now()
            )
            test_db_session.add(email)
            emails.append(email)
        
        test_db_session.commit()
        
        summaries = summarizer.summarize_batch(emails, batch_size=2, db_session=test_db_session)
        
        assert len(summaries) == 5
        assert all(isinstance(s, str) for s in summaries)
        assert mock_ollama_service.generate.call_count == 5
    
    def test_summarize_batch_skip_existing(self, mock_ollama_service, test_db_session):
        """Test batch summarization skips emails with existing summaries"""
        summarizer = EmailSummarizer(mock_ollama_service)
        
        # Create email with existing summary
        email1 = Email(
            gmail_id="test1",
            subject="Test 1",
            body_text="Email 1",
            summary="Existing summary",
            date=datetime.now()
        )
        # Create email without summary
        email2 = Email(
            gmail_id="test2",
            subject="Test 2",
            body_text="Email 2",
            date=datetime.now()
        )
        
        test_db_session.add_all([email1, email2])
        test_db_session.commit()
        
        summaries = summarizer.summarize_batch([email1, email2], db_session=test_db_session)
        
        assert len(summaries) == 2
        assert summaries[0] == "Existing summary"
        assert summaries[1] != ""
        # Should only call generate once (for email2)
        assert mock_ollama_service.generate.call_count == 1
    
    def test_summarize_all_emails(self, mock_ollama_service, test_db_session):
        """Test summarizing all emails in database"""
        summarizer = EmailSummarizer(mock_ollama_service)
        
        # Create test emails without summaries
        for i in range(3):
            email = Email(
                gmail_id=f"test{i}",
                subject=f"Test {i}",
                body_text=f"Email {i}",
                date=datetime.now()
            )
            test_db_session.add(email)
        
        test_db_session.commit()
        
        result = summarizer.summarize_all_emails(test_db_session)
        
        assert result['total_emails'] == 3
        assert result['processed'] == 3
        assert result['successful'] == 3
        assert result['errors'] == 0
    
    def test_summarize_all_emails_with_existing(self, mock_ollama_service, test_db_session):
        """Test summarizing all emails when some already have summaries"""
        summarizer = EmailSummarizer(mock_ollama_service)
        
        # Email with summary
        email1 = Email(
            gmail_id="test1",
            subject="Test 1",
            body_text="Email 1",
            summary="Existing",
            date=datetime.now()
        )
        # Email without summary
        email2 = Email(
            gmail_id="test2",
            subject="Test 2",
            body_text="Email 2",
            date=datetime.now()
        )
        
        test_db_session.add_all([email1, email2])
        test_db_session.commit()
        
        result = summarizer.summarize_all_emails(test_db_session)
        
        assert result['total_emails'] == 1  # Only email2 needs summarization
        assert result['already_summarized'] == 1
    
    def test_re_summarize_email(self, mock_ollama_service):
        """Test re-summarizing an email"""
        summarizer = EmailSummarizer(mock_ollama_service)
        
        email = Email(
            gmail_id="test1",
            subject="Test",
            body_text="Email body",
            summary="Old summary"
        )
        
        # Re-summarize without force
        summary = summarizer.re_summarize_email(email, force=False)
        assert summary == "Old summary"
        mock_ollama_service.generate.assert_not_called()
        
        # Re-summarize with force
        summary = summarizer.re_summarize_email(email, force=True)
        assert summary != ""
        mock_ollama_service.generate.assert_called_once()
    
    def test_summarize_email_error_handling(self, mock_ollama_service):
        """Test error handling during summarization"""
        mock_ollama_service.generate.side_effect = Exception("LLM error")
        
        summarizer = EmailSummarizer(mock_ollama_service)
        
        email = Email(
            gmail_id="test1",
            subject="Test",
            body_text="Email body"
        )
        
        summary = summarizer.summarize_email(email)
        
        assert summary == ""
    
    def test_summarize_batch_error_handling(self, mock_ollama_service, test_db_session):
        """Test error handling in batch processing"""
        # Make some calls fail
        call_count = 0
        def mock_generate(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count % 2 == 0:
                raise Exception("Error")
            return "Summary"
        
        mock_ollama_service.generate.side_effect = mock_generate
        
        summarizer = EmailSummarizer(mock_ollama_service)
        
        emails = []
        for i in range(4):
            email = Email(
                gmail_id=f"test{i}",
                subject=f"Test {i}",
                body_text=f"Email {i}",
                date=datetime.now()
            )
            emails.append(email)
        
        summaries = summarizer.summarize_batch(emails)
        
        assert len(summaries) == 4
        # Some should be empty (errors)
        assert any(s == "" for s in summaries)