"""
Embedding generation service using sentence-transformers.

This module provides functionality to generate semantic embeddings
for email content using pre-trained transformer models.
"""

import logging
import numpy as np
from typing import List, Optional, Union
from functools import lru_cache
from sentence_transformers import SentenceTransformer

from src.utils.cache import get_embedding_cache

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Service for generating text embeddings using sentence-transformers."""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", device: Optional[str] = None):
        """
        Initialize the embedding service with a sentence-transformer model.
        
        Args:
            model_name: Name of the sentence-transformer model to use
                       Default: "all-MiniLM-L6-v2" (384 dimensions, fast)
            device: Device to run model on ("cpu", "cuda", or None for auto-detect)
        
        Raises:
            RuntimeError: If model fails to load
        """
        self.model_name = model_name
        self.device = device or "cpu"
        
        try:
            logger.info(f"Loading embedding model: {model_name}")
            self.model = SentenceTransformer(model_name, device=self.device)
            logger.info(f"✅ Model loaded successfully on {self.device}")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            raise RuntimeError(f"Failed to load embedding model {model_name}: {e}")
    
    def generate_embedding(self, text: str) -> np.ndarray:
        """
        Generate embedding for a single text with caching.
        
        Args:
            text: Text to embed
            
        Returns:
            numpy array of shape (embedding_dim,) containing the embedding vector
            
        Raises:
            ValueError: If text is empty or invalid
        """
        if not text or not isinstance(text, str):
            raise ValueError("Text must be a non-empty string")
        
        # Preprocess text
        cleaned_text = self._preprocess_text(text)
        
        if not cleaned_text:
            # Return zero vector for empty text
            logger.warning("Empty text after preprocessing, returning zero vector")
            return np.zeros(self.get_embedding_dimension(), dtype=np.float32)
        
        # Check cache first
        embedding_cache = get_embedding_cache()
        cache_key = f"{self.model_name}:{cleaned_text}"
        
        if cache_key in embedding_cache:
            logger.debug(f"Embedding cache hit for text: {cleaned_text[:50]}...")
            return embedding_cache[cache_key]
        
        try:
            # Generate embedding
            embedding = self.model.encode(cleaned_text, convert_to_numpy=True, show_progress_bar=False)
            embedding = embedding.astype(np.float32)
            
            # Cache result (limit cache size to prevent memory issues)
            if len(embedding_cache) < 1000:  # Limit to 1000 entries
                embedding_cache[cache_key] = embedding
            else:
                # Remove oldest entry (simple FIFO)
                oldest_key = next(iter(embedding_cache))
                del embedding_cache[oldest_key]
                embedding_cache[cache_key] = embedding
            
            return embedding
        except Exception as e:
            logger.error(f"Failed to generate embedding: {e}")
            raise RuntimeError(f"Embedding generation failed: {e}")
    
    def generate_embeddings_batch(
        self, 
        texts: List[str], 
        batch_size: int = 32,
        show_progress: bool = False
    ) -> np.ndarray:
        """
        Generate embeddings for a batch of texts.
        
        Args:
            texts: List of texts to embed
            batch_size: Number of texts to process in each batch (default: 32)
            show_progress: Whether to show progress bar (default: False)
            
        Returns:
            numpy array of shape (num_texts, embedding_dim) containing embeddings
            
        Raises:
            ValueError: If texts is empty or contains invalid entries
        """
        if not texts:
            raise ValueError("Texts list cannot be empty")
        
        if not isinstance(texts, list):
            raise ValueError("Texts must be a list")
        
        # Preprocess all texts
        cleaned_texts = []
        valid_indices = []
        
        for i, text in enumerate(texts):
            if not text or not isinstance(text, str):
                logger.warning(f"Skipping invalid text at index {i}")
                continue
            
            cleaned = self._preprocess_text(text)
            if cleaned:
                cleaned_texts.append(cleaned)
                valid_indices.append(i)
            else:
                logger.warning(f"Empty text after preprocessing at index {i}")
        
        if not cleaned_texts:
            logger.warning("No valid texts after preprocessing, returning empty array")
            return np.array([], dtype=np.float32).reshape(0, self.get_embedding_dimension())
        
        try:
            # Generate embeddings in batches
            embeddings = self.model.encode(
                cleaned_texts,
                batch_size=batch_size,
                convert_to_numpy=True,
                show_progress_bar=show_progress,
                device=self.device
            )
            
            # Handle case where some texts were filtered out
            if len(valid_indices) < len(texts):
                # Create full array with zero vectors for invalid texts
                full_embeddings = np.zeros(
                    (len(texts), self.get_embedding_dimension()),
                    dtype=np.float32
                )
                for idx, valid_idx in enumerate(valid_indices):
                    full_embeddings[valid_idx] = embeddings[idx]
                return full_embeddings
            
            return embeddings.astype(np.float32)
            
        except MemoryError as e:
            logger.error(f"Memory error during batch embedding generation: {e}")
            raise RuntimeError(
                f"Memory error: Try reducing batch_size (current: {batch_size}). "
                f"Original error: {e}"
            )
        except Exception as e:
            logger.error(f"Failed to generate batch embeddings: {e}")
            raise RuntimeError(f"Batch embedding generation failed: {e}")
    
    def get_embedding_dimension(self) -> int:
        """
        Get the dimension of embeddings produced by this model.
        
        Returns:
            Embedding dimension (e.g., 384 for all-MiniLM-L6-v2)
        """
        return self.model.get_sentence_embedding_dimension()
    
    def _preprocess_text(self, text: str, max_length: int = 2000) -> str:
        """
        Preprocess text for embedding generation.
        
        Args:
            text: Raw text to preprocess
            max_length: Maximum character length (default: 2000, ~512 tokens)
            
        Returns:
            Cleaned and truncated text
        """
        if not text:
            return ""
        
        # Clean whitespace
        cleaned = " ".join(text.split())
        
        # Truncate if too long (model max: 512 tokens, ~2000 chars)
        if len(cleaned) > max_length:
            logger.debug(f"Truncating text from {len(cleaned)} to {max_length} characters")
            cleaned = cleaned[:max_length].rsplit(" ", 1)[0]  # Truncate at word boundary
        
        return cleaned.strip()
    
    def __repr__(self):
        return f"<EmbeddingService(model='{self.model_name}', dim={self.get_embedding_dimension()})>"
