"""Embedding generation services."""

from src.embeddings.embedding_service import EmbeddingService
from src.embeddings.email_chunker import EmailChunker

__all__ = ["EmbeddingService", "EmailChunker"]
