"""
Test Module: EmbeddingService

Tests against: Day 4 Phase 1 - Embedding Generation Requirements
Coverage Target: >90%
"""

import pytest
import numpy as np
from unittest.mock import Mock, patch, MagicMock

from src.embeddings.embedding_service import EmbeddingService


class TestEmbeddingService:
    """Test suite for EmbeddingService"""
    
    def test_init_normal_case(self):
        """
        Test: EmbeddingService.__init__ - Normal initialization
        Against: Requirement - Model loading
        Expected: Service initializes with default model
        """
        # Arrange & Act
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock_transformer:
            mock_model = MagicMock()
            mock_model.get_sentence_embedding_dimension.return_value = 384
            mock_transformer.return_value = mock_model
            
            service = EmbeddingService()
        
        # Assert
        assert service.model_name == "all-MiniLM-L6-v2"
        assert service.device == "cpu"
        mock_transformer.assert_called_once_with("all-MiniLM-L6-v2", device="cpu")
    
    def test_init_custom_model(self):
        """
        Test: EmbeddingService.__init__ - Custom model
        Against: Requirement - Model loading with custom name
        Expected: Service initializes with custom model
        """
        # Arrange & Act
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock_transformer:
            mock_model = MagicMock()
            mock_model.get_sentence_embedding_dimension.return_value = 768
            mock_transformer.return_value = mock_model
            
            service = EmbeddingService(model_name="custom-model", device="cuda")
        
        # Assert
        assert service.model_name == "custom-model"
        assert service.device == "cuda"
        mock_transformer.assert_called_once_with("custom-model", device="cuda")
    
    def test_init_model_loading_failure(self):
        """
        Test: EmbeddingService.__init__ - Model loading failure
        Against: Error handling requirement
        Expected: Raises RuntimeError with proper message
        """
        # Arrange & Act
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock_transformer:
            mock_transformer.side_effect = Exception("Model not found")
            
            # Assert
            with pytest.raises(RuntimeError) as exc_info:
                EmbeddingService()
            
            assert "Failed to load embedding model" in str(exc_info.value)
    
    def test_generate_embedding_normal_case(self):
        """
        Test: EmbeddingService.generate_embedding - Normal operation
        Against: Requirement - Single embedding generation
        Expected: Returns 384-dim numpy array
        """
        # Arrange
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock_transformer:
            mock_model = MagicMock()
            mock_model.get_sentence_embedding_dimension.return_value = 384
            mock_model.encode.return_value = np.array([0.1] * 384, dtype=np.float32)
            mock_transformer.return_value = mock_model
            
            service = EmbeddingService()
            test_text = "This is a test email about machine learning"
        
        # Act
        embedding = service.generate_embedding(test_text)
        
        # Assert
        assert isinstance(embedding, np.ndarray)
        assert embedding.shape == (384,)
        assert embedding.dtype == np.float32
        mock_model.encode.assert_called_once()
    
    def test_generate_embedding_empty_input(self):
        """
        Test: EmbeddingService.generate_embedding - Empty input
        Against: Error handling requirement
        Expected: Raises ValueError
        """
        # Arrange
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock_transformer:
            mock_model = MagicMock()
            mock_model.get_sentence_embedding_dimension.return_value = 384
            mock_transformer.return_value = mock_model
            
            service = EmbeddingService()
        
        # Act & Assert
        with pytest.raises(ValueError) as exc_info:
            service.generate_embedding("")
        
        assert "non-empty string" in str(exc_info.value).lower()
    
    def test_generate_embedding_invalid_type(self):
        """
        Test: EmbeddingService.generate_embedding - Invalid input type
        Against: Error handling requirement
        Expected: Raises ValueError
        """
        # Arrange
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock_transformer:
            mock_model = MagicMock()
            mock_model.get_sentence_embedding_dimension.return_value = 384
            mock_transformer.return_value = mock_model
            
            service = EmbeddingService()
        
        # Act & Assert
        with pytest.raises(ValueError):
            service.generate_embedding(None)
        
        with pytest.raises(ValueError):
            service.generate_embedding(123)
    
    def test_generate_embedding_very_long_text(self):
        """
        Test: EmbeddingService.generate_embedding - Very long text
        Against: Requirement - Text truncation
        Expected: Text is truncated and embedding generated
        """
        # Arrange
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock_transformer:
            mock_model = MagicMock()
            mock_model.get_sentence_embedding_dimension.return_value = 384
            mock_model.encode.return_value = np.array([0.1] * 384, dtype=np.float32)
            mock_transformer.return_value = mock_model
            
            service = EmbeddingService()
            long_text = "word " * 10000  # Very long text
        
        # Act
        embedding = service.generate_embedding(long_text)
        
        # Assert
        assert embedding.shape == (384,)
        # Verify text was truncated (encode called with truncated text)
        call_args = mock_model.encode.call_args[0][0]
        assert len(call_args) <= 2000  # Should be truncated to max_length
    
    def test_generate_embedding_encoding_error(self):
        """
        Test: EmbeddingService.generate_embedding - Encoding error
        Against: Error handling requirement
        Expected: Raises RuntimeError
        """
        # Arrange
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock_transformer:
            mock_model = MagicMock()
            mock_model.get_sentence_embedding_dimension.return_value = 384
            mock_model.encode.side_effect = Exception("Encoding failed")
            mock_transformer.return_value = mock_model
            
            service = EmbeddingService()
        
        # Act & Assert
        with pytest.raises(RuntimeError) as exc_info:
            service.generate_embedding("test text")
        
        assert "Embedding generation failed" in str(exc_info.value)
    
    def test_generate_embeddings_batch_normal_case(self):
        """
        Test: EmbeddingService.generate_embeddings_batch - Normal operation
        Against: Requirement - Batch embedding generation
        Expected: Returns numpy array with shape (num_texts, 384)
        """
        # Arrange
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock_transformer:
            mock_model = MagicMock()
            mock_model.get_sentence_embedding_dimension.return_value = 384
            mock_model.encode.return_value = np.array([[0.1] * 384] * 3, dtype=np.float32)
            mock_transformer.return_value = mock_model
            
            service = EmbeddingService()
            test_texts = ["Email 1", "Email 2", "Email 3"]
        
        # Act
        embeddings = service.generate_embeddings_batch(test_texts)
        
        # Assert
        assert isinstance(embeddings, np.ndarray)
        assert embeddings.shape == (3, 384)
        assert embeddings.dtype == np.float32
        mock_model.encode.assert_called_once()
    
    def test_generate_embeddings_batch_empty_list(self):
        """
        Test: EmbeddingService.generate_embeddings_batch - Empty list
        Against: Error handling requirement
        Expected: Raises ValueError
        """
        # Arrange
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock_transformer:
            mock_model = MagicMock()
            mock_model.get_sentence_embedding_dimension.return_value = 384
            mock_transformer.return_value = mock_model
            
            service = EmbeddingService()
        
        # Act & Assert
        with pytest.raises(ValueError) as exc_info:
            service.generate_embeddings_batch([])
        
        assert "cannot be empty" in str(exc_info.value).lower()
    
    def test_generate_embeddings_batch_invalid_type(self):
        """
        Test: EmbeddingService.generate_embeddings_batch - Invalid type
        Against: Error handling requirement
        Expected: Raises ValueError
        """
        # Arrange
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock_transformer:
            mock_model = MagicMock()
            mock_model.get_sentence_embedding_dimension.return_value = 384
            mock_transformer.return_value = mock_model
            
            service = EmbeddingService()
        
        # Act & Assert
        with pytest.raises(ValueError):
            service.generate_embeddings_batch("not a list")
    
    def test_generate_embeddings_batch_with_invalid_entries(self):
        """
        Test: EmbeddingService.generate_embeddings_batch - Invalid entries in list
        Against: Error handling requirement
        Expected: Skips invalid entries and processes valid ones
        """
        # Arrange
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock_transformer:
            mock_model = MagicMock()
            mock_model.get_sentence_embedding_dimension.return_value = 384
            # Only 2 valid texts processed
            mock_model.encode.return_value = np.array([[0.1] * 384] * 2, dtype=np.float32)
            mock_transformer.return_value = mock_model
            
            service = EmbeddingService()
            test_texts = ["Valid 1", None, "", "Valid 2", 123]
        
        # Act
        embeddings = service.generate_embeddings_batch(test_texts)
        
        # Assert
        assert embeddings.shape[0] == 5  # Full array length
        # Some entries will be zero vectors for invalid inputs
    
    def test_generate_embeddings_batch_memory_error(self):
        """
        Test: EmbeddingService.generate_embeddings_batch - Memory error
        Against: Error handling requirement
        Expected: Raises RuntimeError with helpful message
        """
        # Arrange
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock_transformer:
            mock_model = MagicMock()
            mock_model.get_sentence_embedding_dimension.return_value = 384
            mock_model.encode.side_effect = MemoryError("Out of memory")
            mock_transformer.return_value = mock_model
            
            service = EmbeddingService()
            test_texts = ["text"] * 1000
        
        # Act & Assert
        with pytest.raises(RuntimeError) as exc_info:
            service.generate_embeddings_batch(test_texts)
        
        assert "Memory error" in str(exc_info.value)
        assert "batch_size" in str(exc_info.value).lower()
    
    def test_get_embedding_dimension(self):
        """
        Test: EmbeddingService.get_embedding_dimension - Get dimension
        Against: Requirement - Dimension retrieval
        Expected: Returns embedding dimension (384)
        """
        # Arrange
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock_transformer:
            mock_model = MagicMock()
            mock_model.get_sentence_embedding_dimension.return_value = 384
            mock_transformer.return_value = mock_model
            
            service = EmbeddingService()
        
        # Act
        dimension = service.get_embedding_dimension()
        
        # Assert
        assert dimension == 384
        mock_model.get_sentence_embedding_dimension.assert_called_once()
    
    def test_preprocess_text_normal(self):
        """
        Test: EmbeddingService._preprocess_text - Normal text
        Against: Requirement - Text preprocessing
        Expected: Text is cleaned and whitespace normalized
        """
        # Arrange
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock_transformer:
            mock_model = MagicMock()
            mock_model.get_sentence_embedding_dimension.return_value = 384
            mock_transformer.return_value = mock_model
            
            service = EmbeddingService()
            text = "  This   is   a   test  "
        
        # Act
        cleaned = service._preprocess_text(text)
        
        # Assert
        assert cleaned == "This is a test"
        assert "  " not in cleaned  # No double spaces
    
    def test_preprocess_text_truncation(self):
        """
        Test: EmbeddingService._preprocess_text - Text truncation
        Against: Requirement - Text truncation at max_length
        Expected: Text is truncated at word boundary
        """
        # Arrange
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock_transformer:
            mock_model = MagicMock()
            mock_model.get_sentence_embedding_dimension.return_value = 384
            mock_transformer.return_value = mock_model
            
            service = EmbeddingService()
            long_text = "word " * 10000  # Very long text
        
        # Act
        cleaned = service._preprocess_text(long_text, max_length=100)
        
        # Assert
        assert len(cleaned) <= 100
        assert cleaned.endswith("word") or len(cleaned) < 100  # Truncated at word boundary
    
    def test_preprocess_text_empty(self):
        """
        Test: EmbeddingService._preprocess_text - Empty text
        Against: Error handling requirement
        Expected: Returns empty string
        """
        # Arrange
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock_transformer:
            mock_model = MagicMock()
            mock_model.get_sentence_embedding_dimension.return_value = 384
            mock_transformer.return_value = mock_model
            
            service = EmbeddingService()
        
        # Act
        cleaned = service._preprocess_text("")
        
        # Assert
        assert cleaned == ""
    
    def test_repr(self):
        """
        Test: EmbeddingService.__repr__ - String representation
        Against: Code quality requirement
        Expected: Returns informative string
        """
        # Arrange
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock_transformer:
            mock_model = MagicMock()
            mock_model.get_sentence_embedding_dimension.return_value = 384
            mock_transformer.return_value = mock_model
            
            service = EmbeddingService()
        
        # Act
        repr_str = repr(service)
        
        # Assert
        assert "EmbeddingService" in repr_str
        assert "all-MiniLM-L6-v2" in repr_str
        assert "384" in repr_str
