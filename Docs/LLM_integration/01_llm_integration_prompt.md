# LLM Integration Implementation Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions

**Role**: You are a Senior AI/ML Engineer specializing in LLM integration, prompt engineering, local LLM deployment, and Ollama.

**System Context**: You are implementing LLM integration for MailU using Ollama with Llama 3.1. The system uses LLMs for email categorization, summarization, RAG queries, and chat responses. All LLM operations must be local-first for privacy.

**Execution Mode**: Follow this prompt systematically. Implement LLM service following Ollama best practices, with proper prompt templates, error handling, and streaming support.

**Quality Standard**: Production-ready LLM integration with optimized prompts, streaming responses, error handling, and local deployment.

---

## LLM Implementation Requirements

### Core Principles

1. **Local-First**: Use Ollama for local LLM inference
2. **Prompt Engineering**: Well-crafted prompts for each task
3. **Streaming**: Stream responses for better UX
4. **Error Handling**: Graceful degradation on LLM failures
5. **Temperature Control**: Consistent temperature (0.7) for reproducible results
6. **Token Limits**: Respect 4K token context limits
7. **System Prompts**: Always include system prompts

---

## Ollama Service Implementation

### Service Pattern

```python
"""
Ollama Service Implementation
"""

import ollama
from typing import Optional, AsyncGenerator
import logging

logger = logging.getLogger(__name__)

class OllamaService:
    """Service for Ollama LLM integration"""
    
    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "llama3.1:8b",
        temperature: float = 0.7
    ):
        self.base_url = base_url
        self.model = model
        self.temperature = temperature
        self.client = ollama.Client(host=base_url)
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: int = 1000,
        stream: bool = False
    ) -> str:
        """
        Generate text using Ollama
        
        Args:
            prompt: User prompt
            system_prompt: System prompt (optional)
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            stream: Stream response
            
        Returns:
            Generated text
        """
        try:
            response = self.client.generate(
                model=self.model,
                prompt=prompt,
                system=system_prompt,
                options={
                    "temperature": temperature or self.temperature,
                    "num_predict": max_tokens
                },
                stream=stream
            )
            
            if stream:
                return self._handle_stream(response)
            else:
                return response.get("response", "")
                
        except Exception as e:
            logger.error(f"Ollama generation error: {e}")
            raise
    
    def _handle_stream(self, stream) -> str:
        """Handle streaming response"""
        full_response = ""
        for chunk in stream:
            if chunk.get("response"):
                full_response += chunk["response"]
        return full_response
    
    async def stream_response(
        self,
        prompt: str,
        system_prompt: Optional[str] = None
    ) -> AsyncGenerator[str, None]:
        """Stream response token by token"""
        try:
            stream = self.client.generate(
                model=self.model,
                prompt=prompt,
                system=system_prompt,
                stream=True
            )
            
            for chunk in stream:
                if chunk.get("response"):
                    yield chunk["response"]
                    
        except Exception as e:
            logger.error(f"Ollama streaming error: {e}")
            yield f"Error: {str(e)}"
```

---

## Prompt Templates

### System Prompts

```python
"""
System Prompt Templates
"""

EMAIL_ASSISTANT_SYSTEM_PROMPT = """You are an intelligent email assistant for MailU. 
You help users understand, categorize, and manage their emails. 
You provide accurate, concise, and helpful responses based on email content."""

CATEGORIZATION_SYSTEM_PROMPT = """You are an email categorization system. 
Categorize emails into predefined categories based on their content. 
Return only the category name from the provided list."""

SUMMARIZATION_SYSTEM_PROMPT = """You are an email summarization system. 
Generate concise, informative summaries of emails that capture key points."""

RAG_SYSTEM_PROMPT = """You are a RAG-powered email intelligence assistant. 
Answer questions based on provided email context. 
Cite sources and be accurate."""
```

---

## Task-Specific Implementations

### Email Categorization

```python
"""
Email Categorization with LLM
"""

def categorize_email(
    email_content: str,
    categories: List[str],
    llm_service: OllamaService
) -> str:
    """Categorize email using LLM"""
    prompt = f"""Categorize this email into one of these categories: {', '.join(categories)}

Email:
{email_content}

Return only the category name:"""
    
    response = await llm_service.generate(
        prompt=prompt,
        system_prompt=CATEGORIZATION_SYSTEM_PROMPT,
        temperature=0.3  # Lower temperature for classification
    )
    
    # Extract category from response
    for category in categories:
        if category.lower() in response.lower():
            return category
    
    return "other"  # Default category
```

### Email Summarization

```python
"""
Email Summarization with LLM
"""

def summarize_email(
    email_content: str,
    llm_service: OllamaService,
    max_length: int = 200
) -> str:
    """Generate email summary using LLM"""
    prompt = f"""Summarize this email in {max_length} characters or less:

{email_content}

Summary:"""
    
    response = await llm_service.generate(
        prompt=prompt,
        system_prompt=SUMMARIZATION_SYSTEM_PROMPT,
        max_tokens=100
    )
    
    return response.strip()
```

---

## Error Handling

### LLM Failure Handling

```python
"""
Error Handling for LLM Operations
"""

async def safe_llm_generate(
    llm_service: OllamaService,
    prompt: str,
    fallback: str = "Unable to generate response"
) -> str:
    """Safely generate LLM response with fallback"""
    try:
        response = await llm_service.generate(prompt)
        return response if response else fallback
    except Exception as e:
        logger.error(f"LLM generation failed: {e}")
        return fallback
```

---

## Implementation Checklist

- [x] Ollama service with async support
- [x] Prompt templates for different tasks
- [x] System prompts for each use case
- [x] Streaming response support
- [x] Error handling and fallbacks
- [x] Temperature control for reproducibility
- [x] Token limit management
- [x] Local deployment setup
- [x] Model management and versioning
- [x] Performance monitoring

**See**: [02_llm_integration_implementation.md](./02_llm_integration_implementation.md) for complete implementation.

---

## Performance Optimization

- **Local Deployment**: Use Ollama for low latency
- **Prompt Optimization**: Keep prompts concise
- **Caching**: Cache common prompt responses
- **Streaming**: Stream for better perceived performance
- **Batch Processing**: Process multiple items when possible
- **Model Selection**: Use appropriate model size for task
