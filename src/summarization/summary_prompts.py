"""
Prompt templates for email summarization.

This module provides category-specific prompt templates for generating
high-quality email summaries using LLM.

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding
"""

from typing import Optional


def get_summary_prompt(
    email_content: str,
    subject: Optional[str] = None,
    sender: Optional[str] = None,
    date: Optional[str] = None,
    category: Optional[str] = None
) -> str:
    """
    Get summary prompt based on email category.
    
    Args:
        email_content: Email body text
        subject: Email subject
        sender: Sender email address
        date: Email date
        category: Email category (academic, meeting, transactional, etc.)
        
    Returns:
        Formatted prompt string for LLM
    """
    if category:
        category_lower = category.lower()
        
        if 'academic' in category_lower:
            return get_academic_summary_prompt(email_content, subject, sender, date)
        elif 'meeting' in category_lower:
            return get_meeting_summary_prompt(email_content, subject, sender, date)
        elif 'transactional' in category_lower:
            return get_transactional_summary_prompt(email_content, subject, sender, date)
    
    # Default general summary prompt
    return get_general_summary_prompt(email_content, subject, sender, date)


def get_general_summary_prompt(
    email_content: str,
    subject: Optional[str] = None,
    sender: Optional[str] = None,
    date: Optional[str] = None
) -> str:
    """
    Get general email summary prompt.
    
    Args:
        email_content: Email body text
        subject: Email subject
        sender: Sender email address
        date: Email date
        
    Returns:
        Formatted prompt string
    """
    context_parts = []
    if subject:
        context_parts.append(f"Subject: {subject}")
    if sender:
        context_parts.append(f"From: {sender}")
    if date:
        context_parts.append(f"Date: {date}")
    
    context = "\n".join(context_parts) if context_parts else "No context available"
    
    # Ensure email_content is truncated to 2000 chars (should already be done, but double-check)
    if len(email_content) > 2000:
        email_content = email_content[:1997] + "..."
    
    prompt = f"""Summarize this email in 2-3 sentences, focusing on key information and action items.

{context}

Email Content:
{email_content}

Provide a concise summary that captures the main points and any important details or action items:"""
    
    return prompt


def get_academic_summary_prompt(
    email_content: str,
    subject: Optional[str] = None,
    sender: Optional[str] = None,
    date: Optional[str] = None
) -> str:
    """
    Get academic email summary prompt (focus on assignments, deadlines).
    
    Args:
        email_content: Email body text
        subject: Email subject
        sender: Sender email address
        date: Email date
        
    Returns:
        Formatted prompt string
    """
    context_parts = []
    if subject:
        context_parts.append(f"Subject: {subject}")
    if sender:
        context_parts.append(f"From: {sender}")
    if date:
        context_parts.append(f"Date: {date}")
    
    context = "\n".join(context_parts) if context_parts else "No context available"
    
    prompt = f"""Summarize this academic email in 2-3 sentences. Focus on:
- Assignments or homework mentioned
- Deadlines or due dates
- Important dates (exams, meetings, office hours)
- Action items or requirements

{context}

Email Content:
{email_content[:2000]}

Provide a concise summary highlighting academic requirements and deadlines:"""
    
    return prompt


def get_meeting_summary_prompt(
    email_content: str,
    subject: Optional[str] = None,
    sender: Optional[str] = None,
    date: Optional[str] = None
) -> str:
    """
    Get meeting email summary prompt (focus on time, participants, agenda).
    
    Args:
        email_content: Email body text
        subject: Email subject
        sender: Sender email address
        date: Email date
        
    Returns:
        Formatted prompt string
    """
    context_parts = []
    if subject:
        context_parts.append(f"Subject: {subject}")
    if sender:
        context_parts.append(f"From: {sender}")
    if date:
        context_parts.append(f"Date: {date}")
    
    context = "\n".join(context_parts) if context_parts else "No context available"
    
    prompt = f"""Summarize this meeting email in 2-3 sentences. Focus on:
- Meeting date and time
- Participants or attendees
- Meeting agenda or topics
- Location or meeting link

{context}

Email Content:
{email_content[:2000]}

Provide a concise summary highlighting meeting details:"""
    
    return prompt


def get_transactional_summary_prompt(
    email_content: str,
    subject: Optional[str] = None,
    sender: Optional[str] = None,
    date: Optional[str] = None
) -> str:
    """
    Get transactional email summary prompt (focus on key details, confirmations).
    
    Args:
        email_content: Email body text
        subject: Email subject
        sender: Sender email address
        date: Email date
        
    Returns:
        Formatted prompt string
    """
    context_parts = []
    if subject:
        context_parts.append(f"Subject: {subject}")
    if sender:
        context_parts.append(f"From: {sender}")
    if date:
        context_parts.append(f"Date: {date}")
    
    context = "\n".join(context_parts) if context_parts else "No context available"
    
    prompt = f"""Summarize this transactional email in 2-3 sentences. Focus on:
- Transaction or order details
- Confirmation numbers or references
- Important dates or deadlines
- Action required or status

{context}

Email Content:
{email_content[:2000]}

Provide a concise summary highlighting key transaction details:"""
    
    return prompt