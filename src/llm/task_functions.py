"""
Task-Specific LLM Functions.

This module provides high-level functions for common LLM tasks:
- Email categorization
- Email summarization
- Other task-specific operations

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding
"""

import logging
from typing import List, Optional
from src.llm.ollama_service import OllamaService
from src.llm.system_prompts import (
    CATEGORIZATION_SYSTEM_PROMPT,
    SUMMARIZATION_SYSTEM_PROMPT
)

logger = logging.getLogger(__name__)


async def categorize_email(
    email_content: str,
    categories: List[str],
    llm_service: OllamaService
) -> str:
    """
    Categorize email using LLM.
    
    Args:
        email_content: Full email content (subject + body)
        categories: List of available category names
        llm_service: OllamaService instance
        
    Returns:
        Category name (or "other" if no match found)
    """
    if not email_content or not categories:
        logger.warning("Empty email content or categories list")
        return "other"
    
    # Build prompt
    categories_str = ', '.join(categories)
    prompt = f"""Categorize this email into one of these categories: {categories_str}

Email:
{email_content}

Return only the category name:"""
    
    try:
        # Use lower temperature for classification (more deterministic)
        response = await llm_service.generate(
            prompt=prompt,
            system_prompt=CATEGORIZATION_SYSTEM_PROMPT,
            temperature=0.3,  # Lower temperature for classification
            max_tokens=50  # Category names are short
        )
        
        # Extract category from response
        response_lower = response.lower().strip()
        for category in categories:
            if category.lower() in response_lower:
                logger.debug(f"Categorized email as: {category}")
                return category
        
        # If no exact match, check for partial matches
        for category in categories:
            category_words = category.lower().split()
            if any(word in response_lower for word in category_words if len(word) > 3):
                logger.debug(f"Categorized email as: {category} (partial match)")
                return category
        
        logger.warning(f"Could not match category from response: '{response}'")
        return "other"  # Default category
        
    except Exception as e:
        logger.error(f"Error categorizing email: {e}")
        return "other"


async def summarize_email(
    email_content: str,
    llm_service: OllamaService,
    max_length: int = 200
) -> str:
    """
    Generate email summary using LLM.
    
    Args:
        email_content: Full email content (subject + body)
        llm_service: OllamaService instance
        max_length: Maximum summary length in characters (approximate)
        
    Returns:
        Generated summary string
    """
    if not email_content:
        logger.warning("Empty email content for summarization")
        return ""
    
    # Truncate email content if too long (keep within token limits)
    # Rough estimate: 1 token ≈ 4 characters
    max_content_chars = 3000  # Leave room for prompt + summary
    
    if len(email_content) > max_content_chars:
        email_content = email_content[:max_content_chars] + "..."
        logger.debug(f"Truncated email content to {max_content_chars} characters")
    
    # Build prompt
    prompt = f"""Summarize this email in {max_length} characters or less:

{email_content}

Summary:"""
    
    try:
        # Estimate max_tokens based on max_length (roughly 1 token per 4 characters)
        max_tokens = (max_length // 4) + 20  # Add buffer
        
        response = await llm_service.generate(
            prompt=prompt,
            system_prompt=SUMMARIZATION_SYSTEM_PROMPT,
            temperature=0.7,
            max_tokens=max_tokens
        )
        
        summary = response.strip()
        
        # Truncate if longer than max_length
        if len(summary) > max_length:
            summary = summary[:max_length - 3] + "..."
        
        return summary
        
    except Exception as e:
        logger.error(f"Error summarizing email: {e}")
        return ""


def categorize_email_sync(
    email_content: str,
    categories: List[str],
    llm_service: OllamaService
) -> str:
    """
    Synchronous wrapper for categorize_email.
    
    Args:
        email_content: Full email content (subject + body)
        categories: List of available category names
        llm_service: OllamaService instance
        
    Returns:
        Category name (or "other" if no match found)
    """
    import asyncio
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(
        categorize_email(email_content, categories, llm_service)
    )


def summarize_email_sync(
    email_content: str,
    llm_service: OllamaService,
    max_length: int = 200
) -> str:
    """
    Synchronous wrapper for summarize_email.
    
    Args:
        email_content: Full email content (subject + body)
        llm_service: OllamaService instance
        max_length: Maximum summary length in characters
        
    Returns:
        Generated summary string
    """
    import asyncio
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(
        summarize_email(email_content, llm_service, max_length)
    )
