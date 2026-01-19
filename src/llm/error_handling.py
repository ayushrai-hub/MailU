"""
Error Handling Utilities for LLM Operations.

This module provides safe wrapper functions for LLM operations with
graceful error handling and fallback responses.

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding
"""

import logging
from typing import Optional, Any, Callable, Awaitable
from src.llm.ollama_service import OllamaService

logger = logging.getLogger(__name__)


async def safe_llm_generate(
    llm_service: OllamaService,
    prompt: str,
    system_prompt: Optional[str] = None,
    fallback: str = "Unable to generate response",
    temperature: Optional[float] = None,
    max_tokens: int = 1000
) -> str:
    """
    Safely generate LLM response with fallback on error.
    
    Args:
        llm_service: OllamaService instance
        prompt: User prompt
        system_prompt: System prompt (optional)
        fallback: Fallback response if generation fails
        temperature: Sampling temperature (optional)
        max_tokens: Maximum tokens to generate
        
    Returns:
        Generated response or fallback string
    """
    try:
        response = await llm_service.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=temperature,
            max_tokens=max_tokens
        )
        return response if response and response.strip() else fallback
    except Exception as e:
        logger.error(f"LLM generation failed: {e}", exc_info=True)
        return fallback


def safe_llm_generate_sync(
    llm_service: OllamaService,
    prompt: str,
    system_prompt: Optional[str] = None,
    fallback: str = "Unable to generate response",
    temperature: Optional[float] = None,
    max_tokens: int = 1000
) -> str:
    """
    Synchronous wrapper for safe_llm_generate.
    
    Args:
        llm_service: OllamaService instance
        prompt: User prompt
        system_prompt: System prompt (optional)
        fallback: Fallback response if generation fails
        temperature: Sampling temperature (optional)
        max_tokens: Maximum tokens to generate
        
    Returns:
        Generated response or fallback string
    """
    import asyncio
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(
        safe_llm_generate(
            llm_service, prompt, system_prompt, fallback, temperature, max_tokens
        )
    )


async def safe_llm_chat(
    llm_service: OllamaService,
    messages: list,
    fallback: str = "I'm sorry, I'm having trouble processing your request right now.",
    temperature: Optional[float] = None,
    max_tokens: int = 1000
) -> str:
    """
    Safely perform chat completion with fallback on error.
    
    Args:
        llm_service: OllamaService instance
        messages: List of message dicts with 'role' and 'content'
        fallback: Fallback response if chat fails
        temperature: Sampling temperature (optional)
        max_tokens: Maximum tokens to generate
        
    Returns:
        Generated response or fallback string
    """
    try:
        temp = temperature if temperature is not None else llm_service.temperature
        response = llm_service.chat(messages, temperature=temp, max_tokens=max_tokens)
        return response if response and response.strip() else fallback
    except Exception as e:
        logger.error(f"LLM chat failed: {e}", exc_info=True)
        return fallback
