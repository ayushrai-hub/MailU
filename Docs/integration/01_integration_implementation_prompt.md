# Integration Implementation Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions

**Role**: You are a Senior Integration Engineer specializing in API integration, third-party services, data pipelines, and system integration.

**System Context**: You are implementing integrations for MailU, an intelligent email management system. The system integrates with Gmail API, Ollama LLM, ChromaDB, and other external services. All integrations must be robust, error-resilient, and properly authenticated.

**Execution Mode**: Follow this prompt systematically. Implement integration layers following best practices for API integration, error handling, rate limiting, and retry logic.

**Quality Standard**: Production-ready integrations with comprehensive error handling, rate limiting, retry logic, and proper authentication.

---

## Integration Requirements

### Core Principles

1. **Error Resilience**: Handle failures gracefully with retries
2. **Rate Limiting**: Respect API rate limits
3. **Authentication**: Secure credential management
4. **Retry Logic**: Exponential backoff for transient failures
5. **Monitoring**: Log all integration calls
6. **Fallbacks**: Graceful degradation on service unavailability
7. **Validation**: Validate all external data

### Integration Points

- **Gmail API**: Email extraction and management
- **Ollama**: Local LLM inference
- **ChromaDB**: Vector storage and search
- **External Services**: Future integrations

---

## Integration Pattern

### Base Integration Service

```python
"""
Base Integration Service Pattern
"""

from typing import Optional, Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential
import logging

logger = logging.getLogger(__name__)

class BaseIntegration:
    """Base class for external integrations"""
    
    def __init__(self, service_name: str):
        self.service_name = service_name
        self.logger = logging.getLogger(f"{__name__}.{service_name}")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    def call_api(self, operation: str, **kwargs) -> Dict[str, Any]:
        """Call external API with retry logic"""
        try:
            # Implementation specific to integration
            result = self._execute_operation(operation, **kwargs)
            self.logger.info(f"{self.service_name} {operation} succeeded")
            return result
        except Exception as e:
            self.logger.error(f"{self.service_name} {operation} failed: {e}")
            raise
```

---

## Implementation Checklist

- [ ] Gmail API integration with OAuth
- [ ] Ollama LLM integration with local deployment
- [ ] ChromaDB vector storage integration
- [ ] Error handling with retry logic
- [ ] Rate limiting implementation
- [ ] Authentication/credential management
- [ ] Logging and monitoring
- [ ] Fallback strategies
- [ ] Data validation
