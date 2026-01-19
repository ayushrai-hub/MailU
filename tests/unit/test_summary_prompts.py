"""

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

Test Module: Summary Prompts

Tests against: Day 6 Phase 2 - Summary Prompt Templates
Coverage Target: >90%
"""

import pytest
from datetime import datetime

from src.summarization.summary_prompts import (
    get_summary_prompt,
    get_general_summary_prompt,
    get_academic_summary_prompt,
    get_meeting_summary_prompt,
    get_transactional_summary_prompt
)


class TestSummaryPrompts:
    """Test suite for summary prompt templates"""
    
    def test_get_summary_prompt_general(self):
        """Test general summary prompt selection"""
        prompt = get_summary_prompt(
            email_content="Test email content",
            subject="Test Subject",
            sender="sender@test.com",
            date="2026-01-17",
            category=None
        )
        
        assert "Summarize this email" in prompt
        assert "Test email content" in prompt
        assert "Test Subject" in prompt
    
    def test_get_summary_prompt_academic(self):
        """Test academic summary prompt selection"""
        prompt = get_summary_prompt(
            email_content="Test email about assignments and deadlines",
            subject="Assignment Due",
            sender="professor@university.edu",
            date="2026-01-17",
            category="academic"
        )
        
        assert "academic" in prompt.lower() or "assignment" in prompt.lower()
        assert "deadline" in prompt.lower() or "due" in prompt.lower()
    
    def test_get_summary_prompt_meeting(self):
        """Test meeting summary prompt selection"""
        prompt = get_summary_prompt(
            email_content="Meeting scheduled for next week",
            subject="Team Meeting",
            sender="organizer@company.com",
            date="2026-01-17",
            category="meeting"
        )
        
        assert "meeting" in prompt.lower()
        assert "time" in prompt.lower() or "date" in prompt.lower()
    
    def test_get_summary_prompt_transactional(self):
        """Test transactional summary prompt selection"""
        prompt = get_summary_prompt(
            email_content="Order confirmation #12345",
            subject="Order Confirmation",
            sender="store@shop.com",
            date="2026-01-17",
            category="transactional"
        )
        
        assert "transactional" in prompt.lower() or "transaction" in prompt.lower()
        assert "confirmation" in prompt.lower() or "order" in prompt.lower()
    
    def test_get_general_summary_prompt(self):
        """Test general summary prompt format"""
        prompt = get_general_summary_prompt(
            email_content="This is the email body text.",
            subject="Test Subject",
            sender="sender@test.com",
            date="2026-01-17"
        )
        
        assert "Summarize this email" in prompt
        assert "2-3 sentences" in prompt
        assert "Test Subject" in prompt
        assert "sender@test.com" in prompt
        assert "email body text" in prompt
    
    def test_get_general_summary_prompt_minimal(self):
        """Test general prompt with minimal information"""
        prompt = get_general_summary_prompt(
            email_content="Email content",
            subject=None,
            sender=None,
            date=None
        )
        
        assert "Summarize this email" in prompt
        assert "Email content" in prompt
    
    def test_get_academic_summary_prompt(self):
        """Test academic summary prompt format"""
        prompt = get_academic_summary_prompt(
            email_content="Assignment due next week. Please submit by Friday.",
            subject="Homework Assignment",
            sender="professor@university.edu",
            date="2026-01-17"
        )
        
        assert "academic" in prompt.lower()
        assert "assignment" in prompt.lower() or "homework" in prompt.lower()
        assert "deadline" in prompt.lower() or "due" in prompt.lower()
    
    def test_get_meeting_summary_prompt(self):
        """Test meeting summary prompt format"""
        prompt = get_meeting_summary_prompt(
            email_content="Meeting on Monday at 3pm in room 101",
            subject="Team Meeting",
            sender="organizer@company.com",
            date="2026-01-17"
        )
        
        assert "meeting" in prompt.lower()
        assert "date" in prompt.lower() or "time" in prompt.lower()
        assert "participant" in prompt.lower() or "attendee" in prompt.lower()
    
    def test_get_transactional_summary_prompt(self):
        """Test transactional summary prompt format"""
        prompt = get_transactional_summary_prompt(
            email_content="Your order #12345 has been confirmed and will ship soon.",
            subject="Order Confirmation",
            sender="store@shop.com",
            date="2026-01-17"
        )
        
        assert "transactional" in prompt.lower() or "transaction" in prompt.lower()
        assert "confirmation" in prompt.lower()
        assert "order" in prompt.lower()
    
    def test_prompt_truncation(self):
        """Test that prompts truncate long content"""
        long_content = "A" * 3000
        prompt = get_general_summary_prompt(
            email_content=long_content,
            subject="Test"
        )
        
        # Content should be truncated to 2000 chars
        # Extract just the email content part (between "Email Content:\n" and "\n\nProvide")
        if "Email Content:" in prompt and "Provide a concise summary" in prompt:
            content_start = prompt.find("Email Content:") + len("Email Content:\n")
            content_end = prompt.find("\n\nProvide a concise summary")
            content_part = prompt[content_start:content_end]
            # The content part itself should be <= 2003 (2000 + "...")
            assert len(content_part) <= 2003, f"Content part length {len(content_part)} exceeds 2003"
        else:
            # Fallback: check that prompt doesn't contain all 3000 chars
            assert prompt.count("A") <= 2003, f"Too many 'A' characters in prompt: {prompt.count('A')}"
    
    def test_prompt_with_special_characters(self):
        """Test prompt handling of special characters"""
        content = "Email with special chars: @#$%^&*()"
        prompt = get_general_summary_prompt(
            email_content=content,
            subject="Test @#$"
        )
        
        assert content[:50] in prompt  # Should include content
    
    def test_prompt_context_ordering(self):
        """Test that context appears before email content"""
        prompt = get_general_summary_prompt(
            email_content="Email body",
            subject="Subject",
            sender="sender@test.com",
            date="2026-01-17"
        )
        
        subject_pos = prompt.find("Subject")
        content_pos = prompt.find("Email Content:")
        
        assert subject_pos < content_pos