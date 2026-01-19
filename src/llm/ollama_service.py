"""
Ollama LLM integration service.

This module provides functionality to interact with Ollama (local LLM)
for chat completion, text generation, and streaming responses.
"""

import logging
import time
from typing import List, Dict, Optional, Generator, Any, AsyncGenerator
import ollama
import asyncio
try:
    from requests.exceptions import ConnectionError, Timeout
except ImportError:
    # Fallback for different versions
    ConnectionError = Exception
    Timeout = Exception

try:
    from ollama import ResponseError
except ImportError:
    ResponseError = Exception

logger = logging.getLogger(__name__)


class OllamaService:
    """Service for interacting with Ollama local LLM."""
    
    def __init__(
        self, 
        model_name: str = "llama3.1:8b", 
        base_url: str = "http://localhost:11434",
        timeout: int = 300,
        temperature: float = 0.7
    ):
        """
        Initialize the Ollama service.
        
        Args:
            model_name: Name of the Ollama model to use (default: "llama3.1:8b")
            base_url: Base URL of Ollama server (default: "http://localhost:11434")
            timeout: Request timeout in seconds (default: 300)
            temperature: Default sampling temperature (default: 0.7)
            
        Raises:
            RuntimeError: If Ollama server is not accessible
        """
        self.model_name = model_name
        self.base_url = base_url
        self.timeout = timeout
        self.temperature = temperature
        
        # Configure Ollama client
        try:
            self.client = ollama.Client(host=base_url)
            logger.info(f"Ollama client initialized: {base_url}")
        except Exception as e:
            logger.error(f"Failed to initialize Ollama client: {e}")
            raise RuntimeError(f"Failed to initialize Ollama client: {e}")
        
        # Track availability
        self._ollama_available = True
        
        # Verify server is accessible (doesn't raise on failure)
        self._verify_connection()
    
    def _verify_connection(self) -> None:
        """
        Verify Ollama server is accessible and model is available.
        
        Raises:
            RuntimeError: If server is not accessible or model not found
        """
        try:
            # Check if server is running
            models_response = self.client.list()
            # Handle different response formats
            if isinstance(models_response, dict):
                models_list = models_response.get('models', [])
            elif isinstance(models_response, list):
                models_list = models_response
            else:
                models_list = []
            
            model_names = []
            for model in models_list:
                if isinstance(model, dict):
                    # Try different possible keys for model name
                    name = model.get('name') or model.get('model') or model.get('id', '')
                    if name:
                        model_names.append(name)
                elif isinstance(model, str):
                    model_names.append(model)
            
            # Check if model is available (exact match or partial match)
            model_found = False
            for name in model_names:
                if self.model_name == name or name.startswith(self.model_name.split(':')[0]):
                    model_found = True
                    break
            
            if not model_found:
                logger.warning(
                    f"Model '{self.model_name}' not found. "
                    f"Available models: {model_names}. "
                    f"Run: ollama pull {self.model_name}"
                )
                # Don't raise error, allow graceful degradation
            else:
                logger.info(f"✅ Model '{self.model_name}' is available")
                
        except (ConnectionError, Timeout) as e:
            logger.warning(f"Ollama server not accessible at {self.base_url}: {e}")
            logger.warning("System will continue with graceful degradation (simple responses)")
            # Don't raise error, allow graceful degradation
            self._ollama_available = False
        except Exception as e:
            logger.warning(f"Could not verify Ollama connection: {e}")
            # Don't fail initialization, might work later
            self._ollama_available = True  # Assume available, will fail on actual use
    
    def is_available(self) -> bool:
        """
        Check if Ollama service is available.
        
        Returns:
            True if Ollama is accessible, False otherwise
        """
        try:
            # Quick check - just try to list models
            self.client.list()
            return True
        except (ConnectionError, Timeout, Exception):
            return False
    
    def chat(
        self, 
        messages: List[Dict[str, str]], 
        temperature: float = 0.7, 
        max_tokens: int = 1000
    ) -> str:
        """
        Generate chat completion from messages.
        
        Args:
            messages: List of message dicts with 'role' and 'content' keys
                    Roles: 'system', 'user', 'assistant'
            temperature: Sampling temperature (0.0-2.0, default: 0.7)
            max_tokens: Maximum tokens to generate (default: 1000)
            
        Returns:
            Generated response text
            
        Raises:
            RuntimeError: If generation fails
        """
        if not messages:
            raise ValueError("Messages list cannot be empty")
        
        # Validate message format
        for msg in messages:
            if not isinstance(msg, dict):
                raise ValueError("Each message must be a dict")
            if 'role' not in msg or 'content' not in msg:
                raise ValueError("Each message must have 'role' and 'content' keys")
        
        try:
            logger.debug(f"Chat request: {len(messages)} messages, model={self.model_name}")
            
            # Call Ollama chat API
            response = self.client.chat(
                model=self.model_name,
                messages=messages,
                options={
                    "temperature": temperature,
                    "num_predict": max_tokens  # Ollama uses num_predict instead of max_tokens
                }
            )
            
            # Extract response content
            if isinstance(response, dict):
                content = response.get('message', {}).get('content', '')
            else:
                content = str(response)
            
            if not content:
                logger.warning("Empty response from Ollama")
                return ""
            
            logger.debug(f"Chat response received: {len(content)} characters")
            return content.strip()
            
        except (ConnectionError, Timeout) as e:
            error_msg = f"Ollama connection error: {e}"
            logger.error(error_msg)
            # Return graceful fallback response
            logger.warning("Ollama unavailable, returning simple fallback response")
            last_user_msg = [m for m in messages if m.get('role') == 'user']
            if last_user_msg:
                return f"I'm sorry, I'm having trouble connecting to the AI service right now. Your query was: '{last_user_msg[-1].get('content', '')[:100]}...'. Please try again later."
            return "I'm sorry, I'm having trouble connecting to the AI service right now. Please try again later."
        except ResponseError as e:
            logger.error(f"Ollama API error: {e}")
            logger.warning("Ollama API error, returning fallback response")
            return "I'm sorry, there was an error processing your request. Please try again later."
        except Exception as e:
            logger.error(f"Unexpected error in chat: {e}")
            logger.warning("Unexpected error, returning fallback response")
            return "I'm sorry, there was an unexpected error. Please try again later."
    
    def generate(
        self, 
        prompt: str, 
        temperature: float = 0.7, 
        max_tokens: int = 1000
    ) -> str:
        """
        Generate text from a prompt (simple generation without chat context).
        
        Args:
            prompt: Input prompt text
            temperature: Sampling temperature (0.0-2.0, default: 0.7)
            max_tokens: Maximum tokens to generate (default: 1000)
            
        Returns:
            Generated text
            
        Raises:
            RuntimeError: If generation fails
        """
        if not prompt or not isinstance(prompt, str):
            raise ValueError("Prompt must be a non-empty string")
        
        try:
            logger.debug(f"Generate request: prompt length={len(prompt)}, model={self.model_name}")
            
            # Use chat API with single user message
            messages = [{"role": "user", "content": prompt}]
            
            response = self.client.chat(
                model=self.model_name,
                messages=messages,
                options={
                    "temperature": temperature,
                    "num_predict": max_tokens
                }
            )
            
            # Extract response content
            if isinstance(response, dict):
                content = response.get('message', {}).get('content', '')
            else:
                content = str(response)
            
            logger.debug(f"Generate response received: {len(content)} characters")
            return content.strip()
            
        except (ConnectionError, Timeout) as e:
            error_msg = f"Ollama connection error: {e}"
            logger.error(error_msg)
            # Return graceful fallback response
            logger.warning("Ollama unavailable, returning simple fallback response")
            return f"I'm sorry, I'm having trouble connecting to the AI service right now. Your prompt was: '{prompt[:100]}...'. Please try again later."
        except ResponseError as e:
            logger.error(f"Ollama API error: {e}")
            logger.warning("Ollama API error, returning fallback response")
            return "I'm sorry, there was an error processing your request. Please try again later."
        except Exception as e:
            logger.error(f"Unexpected error in generate: {e}")
            logger.warning("Unexpected error, returning fallback response")
            return "I'm sorry, there was an unexpected error. Please try again later."
    
    def stream_chat(
        self, 
        messages: List[Dict[str, str]], 
        temperature: float = 0.7
    ) -> Generator[str, None, None]:
        """
        Stream chat completion responses.
        
        Args:
            messages: List of message dicts with 'role' and 'content' keys
            temperature: Sampling temperature (0.0-2.0, default: 0.7)
            
        Yields:
            Response chunks as strings
            
        Raises:
            RuntimeError: If streaming fails
        """
        if not messages:
            raise ValueError("Messages list cannot be empty")
        
        try:
            logger.debug(f"Stream chat request: {len(messages)} messages, model={self.model_name}")
            
            # Call Ollama chat API with streaming
            stream = self.client.chat(
                model=self.model_name,
                messages=messages,
                stream=True,
                options={
                    "temperature": temperature
                }
            )
            
            # Yield chunks
            for chunk in stream:
                if isinstance(chunk, dict):
                    content = chunk.get('message', {}).get('content', '')
                    if content:
                        yield content
                else:
                    yield str(chunk)
                    
        except ConnectionError as e:
            logger.error(f"Ollama connection error during streaming: {e}")
            raise RuntimeError(
                f"Ollama server not accessible. Make sure Ollama is running: ollama serve"
            )
        except Timeout as e:
            logger.error(f"Ollama request timeout during streaming: {e}")
            raise RuntimeError(f"Ollama request timed out after {self.timeout}s")
        except ResponseError as e:
            logger.error(f"Ollama API error during streaming: {e}")
            raise RuntimeError(f"Ollama API error: {e}")
        except Exception as e:
            logger.error(f"Unexpected error in stream_chat: {e}")
            raise RuntimeError(f"Streaming chat failed: {e}")
    
    def test_connection(self) -> bool:
        """
        Test if Ollama server is accessible.
        
        Returns:
            True if accessible, False otherwise
        """
        try:
            self.client.list()
            return True
        except Exception as e:
            logger.warning(f"Ollama connection test failed: {e}")
            return False
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: int = 1000,
        stream: bool = False
    ) -> str:
        """
        Generate text using Ollama with system prompt support (async).
        
        Args:
            prompt: User prompt
            system_prompt: System prompt (optional)
            temperature: Sampling temperature (uses default if None)
            max_tokens: Maximum tokens to generate
            stream: Stream response (if True, collects all chunks and returns full response)
            
        Returns:
            Generated text
            
        Note:
            This is an async wrapper around the synchronous generate method.
            For true async streaming, use stream_response().
        """
        # Run synchronous generate in executor to avoid blocking
        loop = asyncio.get_event_loop()
        
        # Build messages with system prompt if provided
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        # Use chat method which supports system prompts
        temp = temperature if temperature is not None else self.temperature
        
        try:
            if stream:
                # For streaming, collect all chunks
                result = ""
                for chunk in self.stream_chat(messages, temperature=temp):
                    result += chunk
                return result
            else:
                # Use chat method for system prompt support
                return await loop.run_in_executor(
                    None,
                    lambda: self.chat(messages, temperature=temp, max_tokens=max_tokens)
                )
        except Exception as e:
            logger.error(f"Async generate error: {e}")
            raise
    
    async def stream_response(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None
    ) -> AsyncGenerator[str, None]:
        """
        Stream response token by token (async generator).
        
        Args:
            prompt: User prompt
            system_prompt: System prompt (optional)
            temperature: Sampling temperature (uses default if None)
            
        Yields:
            Response chunks as strings
        """
        # Build messages with system prompt if provided
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        temp = temperature if temperature is not None else self.temperature
        
        try:
            # Use stream_chat which is synchronous generator
            # We'll wrap it in async
            loop = asyncio.get_event_loop()
            stream = self.stream_chat(messages, temperature=temp)
            
            for chunk in stream:
                yield chunk
                
        except Exception as e:
            logger.error(f"Async streaming error: {e}")
            yield f"Error: {str(e)}"
    
    def __repr__(self) -> str:
        return f"<OllamaService(model='{self.model_name}', base_url='{self.base_url}')>"
