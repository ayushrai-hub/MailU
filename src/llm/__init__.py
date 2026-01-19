"""LLM integration modules."""

from src.llm.ollama_service import OllamaService
from src.llm.system_prompts import (
    EMAIL_ASSISTANT_SYSTEM_PROMPT,
    CATEGORIZATION_SYSTEM_PROMPT,
    SUMMARIZATION_SYSTEM_PROMPT,
    RAG_SYSTEM_PROMPT,
    CHAT_SYSTEM_PROMPT
)
from src.llm.task_functions import (
    categorize_email,
    summarize_email,
    categorize_email_sync,
    summarize_email_sync
)
from src.llm.error_handling import (
    safe_llm_generate,
    safe_llm_generate_sync,
    safe_llm_chat
)

__all__ = [
    'OllamaService',
    'EMAIL_ASSISTANT_SYSTEM_PROMPT',
    'CATEGORIZATION_SYSTEM_PROMPT',
    'SUMMARIZATION_SYSTEM_PROMPT',
    'RAG_SYSTEM_PROMPT',
    'CHAT_SYSTEM_PROMPT',
    'categorize_email',
    'summarize_email',
    'categorize_email_sync',
    'summarize_email_sync',
    'safe_llm_generate',
    'safe_llm_generate_sync',
    'safe_llm_chat'
]
