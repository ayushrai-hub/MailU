# LLM Integration Implementation

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

This document describes the complete LLM integration implementation for MailU using Ollama with Llama 3.1. The implementation provides async support, streaming responses, prompt templates, task-specific functions, and comprehensive error handling.

**Version**: 1.0.0  
**Last Updated**: 2024  
**Status**: Production-Ready

---

## Architecture

### Component Structure

```
src/llm/
├── __init__.py              # Module exports
├── ollama_service.py        # Core Ollama service (enhanced with async)
├── system_prompts.py        # System prompt templates
├── task_functions.py        # Task-specific LLM functions
└── error_handling.py        # Error handling utilities
```

### Core Components

1. **OllamaService**: Core service for Ollama LLM interactions
2. **System Prompts**: Standardized prompts for different tasks
3. **Task Functions**: High-level functions for categorization, summarization
4. **Error Handling**: Safe wrappers with fallback responses

---

## 1. OllamaService Implementation

### Features

- ✅ Async/await support for non-blocking operations
- ✅ System prompt support in `generate()` method
- ✅ Streaming response support (async generator)
- ✅ Default temperature (0.7) for consistency
- ✅ Graceful error handling with fallbacks
- ✅ Connection verification and availability checks

### Key Methods

#### `async generate()`
```python
response = await ollama_service.generate(
    prompt="Summarize this email...",
    system_prompt=SUMMARIZATION_SYSTEM_PROMPT,
    temperature=0.7,
    max_tokens=1000,
    stream=False
)
```

#### `async stream_response()`
```python
async for chunk in ollama_service.stream_response(
    prompt="Answer this question...",
    system_prompt=RAG_SYSTEM_PROMPT
):
    print(chunk, end='', flush=True)
```

#### `chat()` (synchronous)
```python
messages = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": "User question"}
]
response = ollama_service.chat(messages, temperature=0.7)
```

#### `stream_chat()` (synchronous generator)
```python
for chunk in ollama_service.stream_chat(messages, temperature=0.7):
    yield chunk
```

### Configuration

```python
from src.llm.ollama_service import OllamaService

# Initialize with defaults
service = OllamaService()

# Or with custom configuration
service = OllamaService(
    model_name="llama3.1:8b",
    base_url="http://localhost:11434",
    temperature=0.7,
    timeout=300
)
```

---

## 2. System Prompts

### Available Prompts

Located in `src/llm/system_prompts.py`:

- **EMAIL_ASSISTANT_SYSTEM_PROMPT**: General email assistant tasks
- **CATEGORIZATION_SYSTEM_PROMPT**: Email categorization
- **SUMMARIZATION_SYSTEM_PROMPT**: Email summarization
- **RAG_SYSTEM_PROMPT**: RAG-based queries
- **CHAT_SYSTEM_PROMPT**: General chat interactions

### Usage

```python
from src.llm.system_prompts import (
    CATEGORIZATION_SYSTEM_PROMPT,
    SUMMARIZATION_SYSTEM_PROMPT
)

response = await ollama_service.generate(
    prompt=user_prompt,
    system_prompt=CATEGORIZATION_SYSTEM_PROMPT
)
```

---

## 3. Task-Specific Functions

### Email Categorization

```python
from src.llm.task_functions import categorize_email

categories = ["meeting", "academic", "promotional", "transactional", "spam"]
category = await categorize_email(
    email_content="Meeting tomorrow at 2pm...",
    categories=categories,
    llm_service=ollama_service
)
# Returns: "meeting"
```

**Features**:
- Lower temperature (0.3) for more deterministic classification
- Automatic category matching from LLM response
- Fallback to "other" if no match found

### Email Summarization

```python
from src.llm.task_functions import summarize_email

summary = await summarize_email(
    email_content="Long email content...",
    llm_service=ollama_service,
    max_length=200
)
```

**Features**:
- Configurable summary length
- Automatic content truncation for long emails
- Token limit management

### Synchronous Wrappers

For use in non-async contexts:

```python
from src.llm.task_functions import categorize_email_sync, summarize_email_sync

category = categorize_email_sync(email_content, categories, ollama_service)
summary = summarize_email_sync(email_content, ollama_service, max_length=200)
```

---

## 4. Error Handling

### Safe LLM Generation

```python
from src.llm.error_handling import safe_llm_generate

response = await safe_llm_generate(
    llm_service=ollama_service,
    prompt="Summarize this email",
    system_prompt=SUMMARIZATION_SYSTEM_PROMPT,
    fallback="Unable to generate summary",
    temperature=0.7
)
```

**Features**:
- Automatic error catching
- Customizable fallback responses
- Comprehensive error logging

### Safe Chat

```python
from src.llm.error_handling import safe_llm_chat

messages = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": "User question"}
]

response = await safe_llm_chat(
    llm_service=ollama_service,
    messages=messages,
    fallback="I'm having trouble processing your request."
)
```

---

## 5. Usage Examples

### Example 1: Basic Generation

```python
import asyncio
from src.llm.ollama_service import OllamaService
from src.llm.system_prompts import SUMMARIZATION_SYSTEM_PROMPT

async def main():
    service = OllamaService()
    
    response = await service.generate(
        prompt="Summarize: Meeting tomorrow at 2pm to discuss project.",
        system_prompt=SUMMARIZATION_SYSTEM_PROMPT,
        temperature=0.7,
        max_tokens=100
    )
    
    print(response)

asyncio.run(main())
```

### Example 2: Streaming Response

```python
import asyncio
from src.llm.ollama_service import OllamaService

async def main():
    service = OllamaService()
    
    async for chunk in service.stream_response(
        prompt="Explain RAG in simple terms",
        system_prompt="You are a helpful assistant."
    ):
        print(chunk, end='', flush=True)

asyncio.run(main())
```

### Example 3: Task-Specific Usage

```python
import asyncio
from src.llm.ollama_service import OllamaService
from src.llm.task_functions import categorize_email, summarize_email

async def main():
    service = OllamaService()
    
    email_content = """
    Subject: Team Meeting Tomorrow
    Body: Let's meet tomorrow at 2pm to discuss the Q4 project.
    """
    
    # Categorize
    categories = ["meeting", "academic", "promotional", "transactional"]
    category = await categorize_email(email_content, categories, service)
    print(f"Category: {category}")
    
    # Summarize
    summary = await summarize_email(email_content, service, max_length=100)
    print(f"Summary: {summary}")

asyncio.run(main())
```

### Example 4: Error Handling

```python
import asyncio
from src.llm.ollama_service import OllamaService
from src.llm.error_handling import safe_llm_generate
from src.llm.system_prompts import SUMMARIZATION_SYSTEM_PROMPT

async def main():
    service = OllamaService()
    
    # Safe generation with fallback
    response = await safe_llm_generate(
        llm_service=service,
        prompt="Summarize this email...",
        system_prompt=SUMMARIZATION_SYSTEM_PROMPT,
        fallback="Summary generation is currently unavailable."
    )
    
    print(response)

asyncio.run(main())
```

---

## 6. Configuration & Environment

### Environment Variables

```bash
# .env file
OLLAMA_BASE_URL=http://localhost:11434
```

### Default Configuration

- **Model**: `llama3.1:8b`
- **Base URL**: `http://localhost:11434`
- **Temperature**: `0.7`
- **Timeout**: `300` seconds
- **Max Tokens**: `1000` (configurable per call)

---

## 7. Performance Considerations

### Temperature Settings

- **Categorization**: `0.3` (more deterministic)
- **Summarization**: `0.7` (balanced creativity)
- **Chat/RAG**: `0.7` (default)
- **Creative tasks**: `0.8-1.0` (if needed)

### Token Limits

- **Default**: `1000` tokens
- **Summarization**: `50-200` tokens (based on summary length)
- **Categorization**: `50` tokens (category names are short)
- **RAG/Chat**: `1000-2000` tokens
- **Context Window**: Maximum `4000` tokens (as per prompt requirements)

### Streaming

- Use `stream_response()` for long responses (better UX)
- Use `generate()` for short, immediate responses

---

## 8. Error Handling Best Practices

### Always Use Try-Except

```python
try:
    response = await ollama_service.generate(prompt)
except Exception as e:
    logger.error(f"LLM generation failed: {e}")
    response = "Fallback response"
```

### Use Safe Wrappers

```python
# Preferred approach
response = await safe_llm_generate(
    ollama_service,
    prompt,
    fallback="Error occurred"
)
```

### Check Service Availability

```python
if ollama_service.is_available():
    response = await ollama_service.generate(prompt)
else:
    response = "Service unavailable"
```

---

## 9. Testing

### Unit Tests

```python
import pytest
from unittest.mock import Mock, patch
from src.llm.ollama_service import OllamaService

@pytest.mark.asyncio
async def test_generate():
    service = OllamaService()
    response = await service.generate("Test prompt")
    assert isinstance(response, str)
```

### Integration Tests

```python
@pytest.mark.asyncio
async def test_categorization():
    service = OllamaService()
    category = await categorize_email(
        "Meeting tomorrow at 2pm",
        ["meeting", "academic"],
        service
    )
    assert category in ["meeting", "academic", "other"]
```

---

## 10. Implementation Checklist

- [x] Ollama service with async support
- [x] Prompt templates for different tasks
- [x] System prompts for each use case
- [x] Streaming response support
- [x] Error handling and fallbacks
- [x] Temperature control for reproducibility
- [x] Token limit management
- [x] Local deployment setup (Ollama)
- [x] Model management and versioning
- [x] Performance monitoring (logging)

---

## 11. Migration Guide

### From Synchronous to Async

**Before**:
```python
response = ollama_service.generate("prompt")
```

**After**:
```python
response = await ollama_service.generate("prompt")
```

### Adding System Prompts

**Before**:
```python
response = ollama_service.chat([{"role": "user", "content": "prompt"}])
```

**After**:
```python
response = await ollama_service.generate(
    prompt="prompt",
    system_prompt=SYSTEM_PROMPT
)
```

---

## 12. Troubleshooting

### Common Issues

**Issue**: "Ollama server not accessible"
- **Solution**: Ensure Ollama is running: `ollama serve`

**Issue**: "Model not found"
- **Solution**: Pull the model: `ollama pull llama3.1:8b`

**Issue**: "Timeout errors"
- **Solution**: Increase timeout in OllamaService initialization

**Issue**: "Empty responses"
- **Solution**: Check prompt format and model availability

---

## 13. References

- [Ollama Documentation](https://github.com/ollama/ollama)
- [Ollama Python Client](https://github.com/ollama/ollama-python)
- [System Design Document](../system_design/02_system_architecture_design.md)
- [LLM Integration Prompt](./01_llm_integration_prompt.md)

---

**Document Version**: 1.0.0  
**Last Updated**: 2024  
**Maintained By**: MailU Development Team
