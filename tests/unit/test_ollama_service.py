"""
Test Module: OllamaService

Tests against: Day 5 Phase 1 - Ollama Integration Requirements
Coverage Target: >90%
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from requests.exceptions import ConnectionError, Timeout

from src.llm.ollama_service import OllamaService


class TestOllamaService:
    """Test suite for OllamaService"""
    
    def test_init_normal_case(self):
        """
        Test: OllamaService.__init__ - Normal initialization
        Against: Requirement - Service initialization
        Expected: Service initializes with default model
        """
        # Arrange & Act
        with patch('src.llm.ollama_service.ollama.Client') as mock_client_class:
            mock_client = MagicMock()
            mock_client.list.return_value = {'models': [{'name': 'llama3.1:8b'}]}
            mock_client_class.return_value = mock_client
            
            service = OllamaService()
        
        # Assert
        assert service.model_name == "llama3.1:8b"
        assert service.base_url == "http://localhost:11434"
        mock_client_class.assert_called_once_with(host="http://localhost:11434")
    
    def test_init_custom_model(self):
        """
        Test: OllamaService.__init__ - Custom model and URL
        Against: Requirement - Custom configuration
        Expected: Service initializes with custom parameters
        """
        # Arrange & Act
        with patch('src.llm.ollama_service.ollama.Client') as mock_client_class:
            mock_client = MagicMock()
            mock_client.list.return_value = {'models': [{'name': 'custom-model'}]}
            mock_client_class.return_value = mock_client
            
            service = OllamaService(
                model_name="custom-model",
                base_url="http://custom:11434",
                timeout=600
            )
        
        # Assert
        assert service.model_name == "custom-model"
        assert service.base_url == "http://custom:11434"
        assert service.timeout == 600
    
    def test_init_connection_error(self):
        """
        Test: OllamaService.__init__ - Connection error
        Against: Error handling requirement
        Expected: Raises RuntimeError
        """
        # Arrange & Act
        with patch('src.llm.ollama_service.ollama.Client') as mock_client_class:
            mock_client = MagicMock()
            mock_client.list.side_effect = ConnectionError("Connection refused")
            mock_client_class.return_value = mock_client
            
            # Assert
            with pytest.raises(RuntimeError) as exc_info:
                OllamaService()
            
            assert "not accessible" in str(exc_info.value).lower()
    
    def test_init_model_not_found(self):
        """
        Test: OllamaService.__init__ - Model not found
        Against: Error handling requirement
        Expected: Service initializes with warning (doesn't fail)
        """
        # Arrange & Act
        with patch('src.llm.ollama_service.ollama.Client') as mock_client_class:
            mock_client = MagicMock()
            mock_client.list.return_value = {'models': [{'name': 'other-model'}]}
            mock_client_class.return_value = mock_client
            
            service = OllamaService(model_name="missing-model")
        
        # Assert - Should not raise error, just warn
        assert service.model_name == "missing-model"
    
    def test_chat_normal_case(self):
        """
        Test: OllamaService.chat - Normal operation
        Against: Requirement - Chat completion
        Expected: Returns generated response
        """
        # Arrange
        with patch('src.llm.ollama_service.ollama.Client') as mock_client_class:
            mock_client = MagicMock()
            mock_client.list.return_value = {'models': [{'name': 'llama3.1:8b'}]}
            mock_client.chat.return_value = {
                'message': {'content': 'This is a test response'}
            }
            mock_client_class.return_value = mock_client
            
            service = OllamaService()
            messages = [
                {"role": "system", "content": "You are a helpful assistant"},
                {"role": "user", "content": "Hello"}
            ]
        
        # Act
        response = service.chat(messages)
        
        # Assert
        assert response == "This is a test response"
        mock_client.chat.assert_called_once()
        call_args = mock_client.chat.call_args
        assert call_args[1]['model'] == "llama3.1:8b"
        assert call_args[1]['messages'] == messages
    
    def test_chat_empty_messages(self):
        """
        Test: OllamaService.chat - Empty messages
        Against: Error handling requirement
        Expected: Raises ValueError
        """
        # Arrange
        with patch('src.llm.ollama_service.ollama.Client') as mock_client_class:
            mock_client = MagicMock()
            mock_client.list.return_value = {'models': [{'name': 'llama3.1:8b'}]}
            mock_client_class.return_value = mock_client
            
            service = OllamaService()
        
        # Act & Assert
        with pytest.raises(ValueError) as exc_info:
            service.chat([])
        
        assert "cannot be empty" in str(exc_info.value).lower()
    
    def test_chat_invalid_message_format(self):
        """
        Test: OllamaService.chat - Invalid message format
        Against: Error handling requirement
        Expected: Raises ValueError
        """
        # Arrange
        with patch('src.llm.ollama_service.ollama.Client') as mock_client_class:
            mock_client = MagicMock()
            mock_client.list.return_value = {'models': [{'name': 'llama3.1:8b'}]}
            mock_client_class.return_value = mock_client
            
            service = OllamaService()
        
        # Act & Assert
        with pytest.raises(ValueError):
            service.chat(["not a dict"])
        
        with pytest.raises(ValueError):
            service.chat([{"invalid": "format"}])
    
    def test_chat_connection_error(self):
        """
        Test: OllamaService.chat - Connection error
        Against: Error handling requirement
        Expected: Raises RuntimeError
        """
        # Arrange
        with patch('src.llm.ollama_service.ollama.Client') as mock_client_class:
            mock_client = MagicMock()
            mock_client.list.return_value = {'models': [{'name': 'llama3.1:8b'}]}
            mock_client.chat.side_effect = ConnectionError("Connection refused")
            mock_client_class.return_value = mock_client
            
            service = OllamaService()
            messages = [{"role": "user", "content": "Hello"}]
        
        # Act & Assert
        with pytest.raises(RuntimeError) as exc_info:
            service.chat(messages)
        
        assert "not accessible" in str(exc_info.value).lower()
    
    def test_chat_timeout_error(self):
        """
        Test: OllamaService.chat - Timeout error
        Against: Error handling requirement
        Expected: Raises RuntimeError
        """
        # Arrange
        with patch('src.llm.ollama_service.ollama.Client') as mock_client_class:
            mock_client = MagicMock()
            mock_client.list.return_value = {'models': [{'name': 'llama3.1:8b'}]}
            mock_client.chat.side_effect = Timeout("Request timeout")
            mock_client_class.return_value = mock_client
            
            service = OllamaService()
            messages = [{"role": "user", "content": "Hello"}]
        
        # Act & Assert
        with pytest.raises(RuntimeError) as exc_info:
            service.chat(messages)
        
        assert "timed out" in str(exc_info.value).lower()
    
    def test_chat_temperature_and_max_tokens(self):
        """
        Test: OllamaService.chat - Temperature and max_tokens parameters
        Against: Requirement - Parameter handling
        Expected: Parameters passed correctly
        """
        # Arrange
        with patch('src.llm.ollama_service.ollama.Client') as mock_client_class:
            mock_client = MagicMock()
            mock_client.list.return_value = {'models': [{'name': 'llama3.1:8b'}]}
            mock_client.chat.return_value = {
                'message': {'content': 'Response'}
            }
            mock_client_class.return_value = mock_client
            
            service = OllamaService()
            messages = [{"role": "user", "content": "Hello"}]
        
        # Act
        service.chat(messages, temperature=0.9, max_tokens=500)
        
        # Assert
        call_args = mock_client.chat.call_args
        options = call_args[1]['options']
        assert options['temperature'] == 0.9
        assert options['num_predict'] == 500
    
    def test_generate_normal_case(self):
        """
        Test: OllamaService.generate - Normal operation
        Against: Requirement - Text generation
        Expected: Returns generated text
        """
        # Arrange
        with patch('src.llm.ollama_service.ollama.Client') as mock_client_class:
            mock_client = MagicMock()
            mock_client.list.return_value = {'models': [{'name': 'llama3.1:8b'}]}
            mock_client.chat.return_value = {
                'message': {'content': 'Generated text'}
            }
            mock_client_class.return_value = mock_client
            
            service = OllamaService()
        
        # Act
        response = service.generate("Tell me a story")
        
        # Assert
        assert response == "Generated text"
        mock_client.chat.assert_called_once()
        call_args = mock_client.chat.call_args
        assert call_args[1]['messages'][0]['role'] == "user"
        assert call_args[1]['messages'][0]['content'] == "Tell me a story"
    
    def test_generate_empty_prompt(self):
        """
        Test: OllamaService.generate - Empty prompt
        Against: Error handling requirement
        Expected: Raises ValueError
        """
        # Arrange
        with patch('src.llm.ollama_service.ollama.Client') as mock_client_class:
            mock_client = MagicMock()
            mock_client.list.return_value = {'models': [{'name': 'llama3.1:8b'}]}
            mock_client_class.return_value = mock_client
            
            service = OllamaService()
        
        # Act & Assert
        with pytest.raises(ValueError):
            service.generate("")
        
        with pytest.raises(ValueError):
            service.generate(None)
    
    def test_stream_chat_normal_case(self):
        """
        Test: OllamaService.stream_chat - Normal operation
        Against: Requirement - Streaming chat
        Expected: Yields response chunks
        """
        # Arrange
        with patch('src.llm.ollama_service.ollama.Client') as mock_client_class:
            mock_client = MagicMock()
            mock_client.list.return_value = {'models': [{'name': 'llama3.1:8b'}]}
            mock_client.chat.return_value = [
                {'message': {'content': 'Chunk 1'}},
                {'message': {'content': 'Chunk 2'}},
                {'message': {'content': 'Chunk 3'}}
            ]
            mock_client_class.return_value = mock_client
            
            service = OllamaService()
            messages = [{"role": "user", "content": "Hello"}]
        
        # Act
        chunks = list(service.stream_chat(messages))
        
        # Assert
        assert len(chunks) == 3
        assert chunks == ['Chunk 1', 'Chunk 2', 'Chunk 3']
        mock_client.chat.assert_called_once_with(
            model="llama3.1:8b",
            messages=messages,
            stream=True,
            options={'temperature': 0.7}
        )
    
    def test_stream_chat_empty_messages(self):
        """
        Test: OllamaService.stream_chat - Empty messages
        Against: Error handling requirement
        Expected: Raises ValueError
        """
        # Arrange
        with patch('src.llm.ollama_service.ollama.Client') as mock_client_class:
            mock_client = MagicMock()
            mock_client.list.return_value = {'models': [{'name': 'llama3.1:8b'}]}
            mock_client_class.return_value = mock_client
            
            service = OllamaService()
        
        # Act & Assert
        with pytest.raises(ValueError):
            list(service.stream_chat([]))
    
    def test_stream_chat_connection_error(self):
        """
        Test: OllamaService.stream_chat - Connection error
        Against: Error handling requirement
        Expected: Raises RuntimeError
        """
        # Arrange
        with patch('src.llm.ollama_service.ollama.Client') as mock_client_class:
            mock_client = MagicMock()
            mock_client.list.return_value = {'models': [{'name': 'llama3.1:8b'}]}
            mock_client.chat.side_effect = ConnectionError("Connection refused")
            mock_client_class.return_value = mock_client
            
            service = OllamaService()
            messages = [{"role": "user", "content": "Hello"}]
        
        # Act & Assert
        with pytest.raises(RuntimeError):
            list(service.stream_chat(messages))
    
    def test_test_connection_success(self):
        """
        Test: OllamaService.test_connection - Success
        Against: Requirement - Connection testing
        Expected: Returns True
        """
        # Arrange
        with patch('src.llm.ollama_service.ollama.Client') as mock_client_class:
            mock_client = MagicMock()
            mock_client.list.return_value = {'models': []}
            mock_client_class.return_value = mock_client
            
            service = OllamaService()
        
        # Act
        result = service.test_connection()
        
        # Assert
        assert result is True
    
    def test_test_connection_failure(self):
        """
        Test: OllamaService.test_connection - Failure
        Against: Requirement - Connection testing
        Expected: Returns False
        """
        # Arrange
        with patch('src.llm.ollama_service.ollama.Client') as mock_client_class:
            mock_client = MagicMock()
            mock_client.list.side_effect = Exception("Connection error")
            mock_client_class.return_value = mock_client
            
            service = OllamaService()
        
        # Act
        result = service.test_connection()
        
        # Assert
        assert result is False
    
    def test_repr(self):
        """
        Test: OllamaService.__repr__ - String representation
        Against: Code quality requirement
        Expected: Returns informative string
        """
        # Arrange
        with patch('src.llm.ollama_service.ollama.Client') as mock_client_class:
            mock_client = MagicMock()
            mock_client.list.return_value = {'models': []}
            mock_client_class.return_value = mock_client
            
            service = OllamaService()
        
        # Act
        repr_str = repr(service)
        
        # Assert
        assert "OllamaService" in repr_str
        assert "llama3.1:8b" in repr_str
