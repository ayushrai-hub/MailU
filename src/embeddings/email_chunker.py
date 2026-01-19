"""
Email chunking utilities for long emails.

This module provides functionality to split long emails into smaller chunks
that fit within embedding model token limits while preserving context.
"""

import logging
import re
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class EmailChunker:
    """Service for chunking long emails into manageable pieces."""
    
    def __init__(self, max_tokens: int = 512, overlap: int = 50):
        """
        Initialize the email chunker.
        
        Args:
            max_tokens: Maximum tokens per chunk (default: 512, model limit)
            overlap: Number of tokens to overlap between chunks (default: 50)
                    This preserves context across chunk boundaries
        """
        self.max_tokens = max_tokens
        self.overlap = overlap
        # Rough estimate: ~4 characters per token for English text
        self.chars_per_token = 4
        self.max_chars = max_tokens * self.chars_per_token  # ~2000 chars
        self.overlap_chars = overlap * self.chars_per_token  # ~200 chars
    
    def chunk_email(
        self, 
        email_text: str, 
        max_tokens: Optional[int] = None,
        overlap: Optional[int] = None,
        show_progress: bool = False
    ) -> List[Dict[str, any]]:
        """
        Chunk an email into smaller pieces if it's too long.
        Optimized for large emails (>1MB).
        
        Args:
            email_text: Full email text to chunk
            max_tokens: Override default max_tokens (optional)
            overlap: Override default overlap (optional)
            show_progress: If True, log progress for large emails
            
        Returns:
            List of chunk dictionaries, each containing:
            - chunk_index: Sequential chunk number (0-based)
            - chunk_text: The actual text chunk
            - total_chunks: Total number of chunks for this email
        """
        if not email_text or not isinstance(email_text, str):
            logger.warning("Empty or invalid email_text provided")
            return []
        
        # Check email size for optimization
        email_size_mb = len(email_text.encode('utf-8')) / (1024 * 1024)
        if email_size_mb > 1.0 and show_progress:
            logger.info(f"Processing large email ({email_size_mb:.2f} MB), chunking...")
        
        # Use instance defaults if not overridden
        max_chars = (max_tokens or self.max_tokens) * self.chars_per_token
        overlap_chars = (overlap or self.overlap) * self.chars_per_token
        
        # For very large emails (>1MB), use more aggressive chunking
        if email_size_mb > 1.0:
            # Reduce max_chars to prevent memory issues
            max_chars = min(max_chars, 1500)  # Cap at ~1500 chars per chunk
            logger.debug(f"Large email detected, using reduced chunk size: {max_chars} chars")
        
        # Clean text (memory-efficient for large emails)
        if email_size_mb > 1.0:
            # For large emails, clean in chunks to save memory
            cleaned = self._clean_text_large(email_text)
        else:
            cleaned = self._clean_text(email_text)
        
        # Short emails: single chunk
        if len(cleaned) <= max_chars:
            return [{
                "chunk_index": 0,
                "chunk_text": cleaned,
                "total_chunks": 1
            }]
        
        # Long emails: split into chunks
        if show_progress:
            logger.info(f"Chunking email into pieces of ~{max_chars} characters...")
        
        chunks = self.chunk_by_sentences(
            cleaned, 
            max_chunk_size=max_chars,
            overlap=overlap_chars
        )
        
        # Format chunks with metadata
        result = []
        for i, chunk_text in enumerate(chunks):
            result.append({
                "chunk_index": i,
                "chunk_text": chunk_text,
                "total_chunks": len(chunks)
            })
        
        if show_progress:
            logger.info(f"✅ Chunked email into {len(chunks)} chunks ({email_size_mb:.2f} MB total)")
        else:
            logger.debug(f"Chunked email into {len(chunks)} chunks")
        
        return result
    
    def chunk_by_sentences(
        self, 
        text: str, 
        max_chunk_size: int = 2000,
        overlap: int = 200
    ) -> List[str]:
        """
        Chunk text by sentences, preserving sentence boundaries.
        
        Args:
            text: Text to chunk
            max_chunk_size: Maximum characters per chunk (default: 2000)
            overlap: Characters to overlap between chunks (default: 200)
            
        Returns:
            List of text chunks
        """
        if not text:
            return []
        
        # Split into sentences (simple sentence detection)
        sentences = self._split_into_sentences(text)
        
        if not sentences:
            # Fallback: split by paragraphs or lines
            return self._chunk_by_paragraphs(text, max_chunk_size, overlap)
        
        chunks = []
        current_chunk = ""
        current_length = 0
        
        for sentence in sentences:
            sentence_length = len(sentence)
            
            # If single sentence exceeds max, split it
            if sentence_length > max_chunk_size:
                # Save current chunk if exists
                if current_chunk:
                    chunks.append(current_chunk.strip())
                    # Start new chunk with overlap
                    overlap_text = self._get_overlap_text(current_chunk, overlap)
                    current_chunk = overlap_text + sentence
                    current_length = len(current_chunk)
                else:
                    # Split the long sentence
                    sub_chunks = self._split_long_text(sentence, max_chunk_size, overlap)
                    chunks.extend(sub_chunks[:-1])  # Add all but last
                    if sub_chunks:
                        current_chunk = sub_chunks[-1]
                        current_length = len(current_chunk)
                continue
            
            # Check if adding sentence would exceed max
            if current_length + sentence_length > max_chunk_size and current_chunk:
                # Save current chunk
                chunks.append(current_chunk.strip())
                
                # Start new chunk with overlap
                overlap_text = self._get_overlap_text(current_chunk, overlap)
                current_chunk = overlap_text + sentence
                current_length = len(current_chunk)
            else:
                # Add sentence to current chunk
                if current_chunk:
                    current_chunk += " " + sentence
                else:
                    current_chunk = sentence
                current_length = len(current_chunk)
        
        # Add final chunk if exists
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks if chunks else [text]
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """
        Split text into sentences using simple regex.
        
        Args:
            text: Text to split
            
        Returns:
            List of sentences
        """
        # Simple sentence splitting (can be improved with NLP libraries)
        # Split on sentence-ending punctuation followed by space or newline
        sentence_endings = r'[.!?]+(?:\s+|$)'
        sentences = re.split(sentence_endings, text)
        
        # Clean and filter empty sentences
        cleaned = [s.strip() for s in sentences if s.strip()]
        
        # If we didn't find good sentence boundaries, return whole text
        if len(cleaned) <= 1:
            return cleaned if cleaned else [text]
        
        return cleaned
    
    def _chunk_by_paragraphs(
        self, 
        text: str, 
        max_chunk_size: int, 
        overlap: int
    ) -> List[str]:
        """
        Fallback: chunk by paragraphs or lines.
        
        Args:
            text: Text to chunk
            max_chunk_size: Maximum characters per chunk
            overlap: Characters to overlap
            
        Returns:
            List of text chunks
        """
        # Split by double newlines (paragraphs) or single newlines (lines)
        paragraphs = re.split(r'\n\n+', text)
        if not paragraphs:
            paragraphs = text.split('\n')
        
        chunks = []
        current_chunk = ""
        current_length = 0
        
        for para in paragraphs:
            para_length = len(para)
            
            # If paragraph is too long, split it
            if para_length > max_chunk_size:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                sub_chunks = self._split_long_text(para, max_chunk_size, overlap)
                chunks.extend(sub_chunks[:-1])
                current_chunk = sub_chunks[-1] if sub_chunks else ""
                current_length = len(current_chunk)
                continue
            
            # Check if adding paragraph would exceed max
            if current_length + para_length > max_chunk_size and current_chunk:
                chunks.append(current_chunk.strip())
                overlap_text = self._get_overlap_text(current_chunk, overlap)
                current_chunk = overlap_text + para
                current_length = len(current_chunk)
            else:
                if current_chunk:
                    current_chunk += "\n\n" + para
                else:
                    current_chunk = para
                current_length = len(current_chunk)
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks if chunks else [text]
    
    def _split_long_text(
        self, 
        text: str, 
        max_chunk_size: int, 
        overlap: int
    ) -> List[str]:
        """
        Split long text into smaller chunks at word boundaries.
        
        Args:
            text: Text to split
            max_chunk_size: Maximum characters per chunk
            overlap: Characters to overlap
            
        Returns:
            List of text chunks
        """
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + max_chunk_size
            
            if end >= len(text):
                chunks.append(text[start:])
                break
            
            # Try to find word boundary near end
            boundary = text.rfind(' ', start, end)
            if boundary == -1 or boundary < start + max_chunk_size // 2:
                # No good boundary, split at character
                boundary = end
            
            chunk = text[start:boundary].strip()
            if chunk:
                chunks.append(chunk)
            
            # Move start forward with overlap
            start = max(boundary - overlap, start + 1)
        
        return chunks if chunks else [text]
    
    def _get_overlap_text(self, text: str, overlap_chars: int) -> str:
        """
        Get overlap text from the end of previous chunk.
        
        Args:
            text: Previous chunk text
            overlap_chars: Number of characters to overlap
            
        Returns:
            Overlap text to prepend to next chunk
        """
        if len(text) <= overlap_chars:
            return text + " "
        
        overlap = text[-overlap_chars:]
        # Try to start at word boundary
        first_space = overlap.find(' ')
        if first_space > 0:
            overlap = overlap[first_space + 1:]
        
        return overlap + " "
    
    def _clean_text(self, text: str) -> str:
        """
        Clean text by removing extra whitespace.
        
        Args:
            text: Raw text
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Normalize whitespace
        cleaned = " ".join(text.split())
        return cleaned.strip()
    
    def _clean_text_large(self, text: str) -> str:
        """
        Clean large text efficiently to save memory.
        Processes in chunks to avoid loading entire text into memory.
        
        Args:
            text: Raw text (potentially very large)
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # For very large text, process in chunks
        chunk_size = 100000  # Process 100KB at a time
        cleaned_parts = []
        
        for i in range(0, len(text), chunk_size):
            chunk = text[i:i + chunk_size]
            # Normalize whitespace in chunk
            cleaned_chunk = " ".join(chunk.split())
            cleaned_parts.append(cleaned_chunk)
        
        # Join and final cleanup
        result = " ".join(cleaned_parts)
        return result.strip()
    
    def __repr__(self):
        return f"<EmailChunker(max_tokens={self.max_tokens}, overlap={self.overlap})>"
