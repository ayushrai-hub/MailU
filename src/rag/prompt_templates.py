"""
Prompt templates for RAG (Retrieval-Augmented Generation) system.

This module provides prompt templates and formatting functions
for different types of email queries.

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class PromptTemplates:
    """Prompt templates for RAG queries."""
    
    SYSTEM_PROMPT = """You are an intelligent email assistant. Your role is to help users understand and navigate their emails by answering questions based on the provided email context.

Guidelines:
- Answer questions based ONLY on the provided email context
- If information is not in the context, clearly state "I don't have that information in your emails"
- Cite specific emails by subject and sender when possible
- Be concise and accurate
- If asked about dates, use the dates from the emails
- If asked about people, use the names and email addresses from the emails
"""
    
    GENERAL_QUERY_TEMPLATE = """{system_prompt}

Context emails:
{formatted_context}

User question: {user_query}

Instructions:
- Answer based only on the provided emails
- Cite specific emails by subject and sender
- Be concise and accurate
"""
    
    SUMMARY_QUERY_TEMPLATE = """{system_prompt}

Context emails:
{formatted_context}

User request: {user_query}

Instructions:
- Provide a summary of the emails
- Highlight key points, dates, and important information
- Group related information together
- Cite source emails
"""
    
    DATE_SPECIFIC_TEMPLATE = """{system_prompt}

Context emails from {date_range}:
{formatted_context}

User question: {user_query}

Instructions:
- Focus on information from the specified date range
- Answer based only on the provided emails
- Cite specific emails by subject and sender
"""
    
    CATEGORY_SPECIFIC_TEMPLATE = """{system_prompt}

Context emails (category: {category}):
{formatted_context}

User question: {user_query}

Instructions:
- Focus on emails from the {category} category
- Answer based only on the provided emails
- Cite specific emails by subject and sender
"""
    
    @staticmethod
    def format_context_emails(emails: List[Dict[str, Any]], max_length: int = 2000) -> str:
        """
        Format email list for prompt context.
        
        Args:
            emails: List of email dictionaries from semantic search results
                  Each dict should have: email, similarity_score, chunk_text, chunk_index
            max_length: Maximum character length for context (default: 2000)
            
        Returns:
            Formatted context string
        """
        if not emails:
            return "No relevant emails found."
        
        formatted_parts = []
        current_length = 0
        
        for i, result in enumerate(emails, 1):
            email = result.get('email')
            chunk_text = result.get('chunk_text', '')
            similarity_score = result.get('similarity_score', 0.0)
            
            if not email:
                continue
            
            # Extract email fields
            if isinstance(email, dict):
                subject = email.get('subject', 'No Subject')
                from_email = email.get('from_email', 'Unknown')
                from_name = email.get('from_name', '')
                date = email.get('date', '')
                body_text = email.get('body_text', '')
            else:
                # Email object
                subject = getattr(email, 'subject', 'No Subject') or 'No Subject'
                from_email = getattr(email, 'from_email', 'Unknown') or 'Unknown'
                from_name = getattr(email, 'from_name', '') or ''
                date = getattr(email, 'date', '')
                body_text = getattr(email, 'body_text', '') or ''
            
            # Format date
            if date:
                if isinstance(date, datetime):
                    date_str = date.strftime("%Y-%m-%d %H:%M")
                elif isinstance(date, str):
                    date_str = date
                else:
                    date_str = str(date)
            else:
                date_str = "Unknown date"
            
            # Use chunk text if available, otherwise use body preview
            text_preview = chunk_text[:300] if chunk_text else (body_text[:300] if body_text else "")
            
            # Format email entry
            sender = f"{from_name} <{from_email}>" if from_name else from_email
            
            email_entry = f"""
Email {i}:
- Subject: {subject}
- From: {sender}
- Date: {date_str}
- Relevance: {similarity_score:.2f}
- Content: {text_preview}
"""
            
            entry_length = len(email_entry)
            
            # Check if adding this entry would exceed limit
            if current_length + entry_length > max_length and formatted_parts:
                break
            
            formatted_parts.append(email_entry)
            current_length += entry_length
        
        if not formatted_parts:
            return "No relevant emails found."
        
        return "\n".join(formatted_parts)
    
    @staticmethod
    def format_conversation_history(history: List[Dict[str, str]], max_exchanges: int = 5) -> str:
        """
        Format conversation history for prompt.
        
        Args:
            history: List of conversation dicts with 'role' and 'content'
            max_exchanges: Maximum number of exchanges to include (default: 5)
            
        Returns:
            Formatted conversation history string
        """
        if not history:
            return ""
        
        # Take last N exchanges
        recent_history = history[-max_exchanges:]
        
        formatted = "Previous conversation:\n"
        for exchange in recent_history:
            role = exchange.get('role', 'user')
            content = exchange.get('content', '')
            formatted += f"{role.capitalize()}: {content}\n"
        
        return formatted
    
    @classmethod
    def build_general_prompt(
        cls, 
        user_query: str, 
        context_emails: List[Dict[str, Any]],
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> str:
        """
        Build a general query prompt.
        
        Args:
            user_query: User's question
            context_emails: Relevant emails from search
            conversation_history: Optional conversation history
            
        Returns:
            Formatted prompt string
        """
        formatted_context = cls.format_context_emails(context_emails)
        
        history_text = ""
        if conversation_history:
            history_text = cls.format_conversation_history(conversation_history)
            history_text += "\n"
        
        prompt = cls.GENERAL_QUERY_TEMPLATE.format(
            system_prompt=cls.SYSTEM_PROMPT,
            formatted_context=formatted_context,
            user_query=user_query
        )
        
        if history_text:
            prompt = history_text + prompt
        
        return prompt
    
    @classmethod
    def build_summary_prompt(
        cls, 
        user_query: str, 
        context_emails: List[Dict[str, Any]]
    ) -> str:
        """
        Build a summary query prompt.
        
        Args:
            user_query: User's summary request
            context_emails: Relevant emails from search
            
        Returns:
            Formatted prompt string
        """
        formatted_context = cls.format_context_emails(context_emails)
        
        prompt = cls.SUMMARY_QUERY_TEMPLATE.format(
            system_prompt=cls.SYSTEM_PROMPT,
            formatted_context=formatted_context,
            user_query=user_query
        )
        
        return prompt
    
    @classmethod
    def build_date_specific_prompt(
        cls, 
        user_query: str, 
        context_emails: List[Dict[str, Any]],
        date_range: str
    ) -> str:
        """
        Build a date-specific query prompt.
        
        Args:
            user_query: User's question
            context_emails: Relevant emails from search
            date_range: Date range description (e.g., "last week")
            
        Returns:
            Formatted prompt string
        """
        formatted_context = cls.format_context_emails(context_emails)
        
        prompt = cls.DATE_SPECIFIC_TEMPLATE.format(
            system_prompt=cls.SYSTEM_PROMPT,
            formatted_context=formatted_context,
            user_query=user_query,
            date_range=date_range
        )
        
        return prompt
    
    @classmethod
    def build_category_specific_prompt(
        cls, 
        user_query: str, 
        context_emails: List[Dict[str, Any]],
        category: str
    ) -> str:
        """
        Build a category-specific query prompt.
        
        Args:
            user_query: User's question
            context_emails: Relevant emails from search
            category: Email category (e.g., "academic")
            
        Returns:
            Formatted prompt string
        """
        formatted_context = cls.format_context_emails(context_emails)
        
        prompt = cls.CATEGORY_SPECIFIC_TEMPLATE.format(
            system_prompt=cls.SYSTEM_PROMPT,
            formatted_context=formatted_context,
            user_query=user_query,
            category=category
        )
        
        return prompt
