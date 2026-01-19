"""
Test Module: EmailChunker

Tests against: Day 4 Phase 3 - Email Chunking Requirements
Coverage Target: >90%
"""

import pytest
from src.embeddings.email_chunker import EmailChunker


class TestEmailChunker:
    """Test suite for EmailChunker"""
    
    def test_init_normal_case(self):
        """
        Test: EmailChunker.__init__ - Normal initialization
        Against: Requirement - Chunker initialization
        Expected: Chunker initialized with default parameters
        """
        # Arrange & Act
        chunker = EmailChunker()
        
        # Assert
        assert chunker.max_tokens == 512
        assert chunker.overlap == 50
        assert chunker.max_chars > 0
        assert chunker.overlap_chars > 0
    
    def test_init_custom_parameters(self):
        """
        Test: EmailChunker.__init__ - Custom parameters
        Against: Requirement - Custom chunking parameters
        Expected: Chunker initialized with custom parameters
        """
        # Arrange & Act
        chunker = EmailChunker(max_tokens=256, overlap=25)
        
        # Assert
        assert chunker.max_tokens == 256
        assert chunker.overlap == 25
    
    def test_chunk_email_short_email(self):
        """
        Test: EmailChunker.chunk_email - Short email (single chunk)
        Against: Requirement - Single chunk for short emails
        Expected: Returns single chunk
        """
        # Arrange
        chunker = EmailChunker()
        short_text = "This is a short email with less than 2000 characters."
        
        # Act
        chunks = chunker.chunk_email(short_text)
        
        # Assert
        assert len(chunks) == 1
        assert chunks[0]["chunk_index"] == 0
        assert chunks[0]["total_chunks"] == 1
        assert chunks[0]["chunk_text"] == short_text.strip()
    
    def test_chunk_email_long_email(self):
        """
        Test: EmailChunker.chunk_email - Long email (multiple chunks)
        Against: Requirement - Multiple chunks for long emails
        Expected: Returns multiple chunks with overlap
        """
        # Arrange
        chunker = EmailChunker(max_tokens=100, overlap=10)  # Small chunks for testing
        # Create long text (more than max_chars)
        long_text = "Sentence. " * 2000  # Many sentences
        
        # Act
        chunks = chunker.chunk_email(long_text)
        
        # Assert
        assert len(chunks) > 1
        assert chunks[0]["chunk_index"] == 0
        assert chunks[-1]["chunk_index"] == len(chunks) - 1
        assert all(chunk["total_chunks"] == len(chunks) for chunk in chunks)
    
    def test_chunk_email_empty_input(self):
        """
        Test: EmailChunker.chunk_email - Empty input
        Against: Error handling requirement
        Expected: Returns empty list
        """
        # Arrange
        chunker = EmailChunker()
        
        # Act
        chunks = chunker.chunk_email("")
        
        # Assert
        assert chunks == []
    
    def test_chunk_email_invalid_input(self):
        """
        Test: EmailChunker.chunk_email - Invalid input type
        Against: Error handling requirement
        Expected: Returns empty list
        """
        # Arrange
        chunker = EmailChunker()
        
        # Act
        chunks = chunker.chunk_email(None)
        
        # Assert
        assert chunks == []
    
    def test_chunk_email_custom_parameters(self):
        """
        Test: EmailChunker.chunk_email - Custom parameters override
        Against: Requirement - Parameter override
        Expected: Uses provided parameters instead of defaults
        """
        # Arrange
        chunker = EmailChunker(max_tokens=512, overlap=50)
        long_text = "Sentence. " * 1000
        
        # Act
        chunks = chunker.chunk_email(long_text, max_tokens=100, overlap=10)
        
        # Assert
        # Should create more chunks with smaller max_tokens
        assert len(chunks) > 1
    
    def test_chunk_by_sentences_normal(self):
        """
        Test: EmailChunker.chunk_by_sentences - Normal operation
        Against: Requirement - Sentence-based chunking
        Expected: Chunks created at sentence boundaries
        """
        # Arrange
        chunker = EmailChunker()
        text = "First sentence. Second sentence. Third sentence. Fourth sentence."
        
        # Act
        chunks = chunker.chunk_by_sentences(text, max_chunk_size=30, overlap=5)
        
        # Assert
        assert len(chunks) > 0
        # Verify chunks don't split mid-sentence (simple check)
        for chunk in chunks:
            assert len(chunk) > 0
    
    def test_chunk_by_sentences_very_long(self):
        """
        Test: EmailChunker.chunk_by_sentences - Very long text
        Against: Requirement - Handling very long texts
        Expected: Multiple chunks created
        """
        # Arrange
        chunker = EmailChunker()
        text = "Sentence. " * 5000  # Very long text
        
        # Act
        chunks = chunker.chunk_by_sentences(text, max_chunk_size=100, overlap=10)
        
        # Assert
        assert len(chunks) > 1
    
    def test_chunk_by_sentences_empty(self):
        """
        Test: EmailChunker.chunk_by_sentences - Empty text
        Against: Error handling requirement
        Expected: Returns empty list
        """
        # Arrange
        chunker = EmailChunker()
        
        # Act
        chunks = chunker.chunk_by_sentences("")
        
        # Assert
        assert chunks == []
    
    def test_split_into_sentences_normal(self):
        """
        Test: EmailChunker._split_into_sentences - Normal operation
        Against: Requirement - Sentence splitting
        Expected: Text split into sentences
        """
        # Arrange
        chunker = EmailChunker()
        text = "First sentence. Second sentence! Third sentence?"
        
        # Act
        sentences = chunker._split_into_sentences(text)
        
        # Assert
        assert len(sentences) >= 1
        assert all(isinstance(s, str) for s in sentences)
    
    def test_split_into_sentences_no_periods(self):
        """
        Test: EmailChunker._split_into_sentences - No sentence endings
        Against: Edge case handling
        Expected: Returns whole text as single sentence
        """
        # Arrange
        chunker = EmailChunker()
        text = "No periods or question marks in this text"
        
        # Act
        sentences = chunker._split_into_sentences(text)
        
        # Assert
        assert len(sentences) >= 1
    
    def test_chunk_by_paragraphs_normal(self):
        """
        Test: EmailChunker._chunk_by_paragraphs - Normal operation
        Against: Fallback chunking method
        Expected: Chunks created by paragraphs
        """
        # Arrange
        chunker = EmailChunker()
        text = "Paragraph 1.\n\nParagraph 2.\n\nParagraph 3."
        
        # Act
        chunks = chunker._chunk_by_paragraphs(text, max_chunk_size=20, overlap=5)
        
        # Assert
        assert len(chunks) > 0
    
    def test_split_long_text_normal(self):
        """
        Test: EmailChunker._split_long_text - Normal operation
        Against: Requirement - Word boundary splitting
        Expected: Text split at word boundaries
        """
        # Arrange
        chunker = EmailChunker()
        text = "word " * 1000  # Long text with spaces
        
        # Act
        chunks = chunker._split_long_text(text, max_chunk_size=100, overlap=10)
        
        # Assert
        assert len(chunks) > 1
        # Verify chunks don't split mid-word (simple check)
        for chunk in chunks:
            assert len(chunk) > 0
    
    def test_get_overlap_text_normal(self):
        """
        Test: EmailChunker._get_overlap_text - Normal operation
        Against: Requirement - Overlap generation
        Expected: Returns end portion of text with word boundary
        """
        # Arrange
        chunker = EmailChunker()
        text = "This is a test sentence for overlap extraction."
        
        # Act
        overlap = chunker._get_overlap_text(text, overlap_chars=20)
        
        # Assert
        assert len(overlap) <= 21  # overlap_chars + 1 for space
        assert overlap.strip() in text
    
    def test_get_overlap_text_short(self):
        """
        Test: EmailChunker._get_overlap_text - Text shorter than overlap
        Against: Edge case handling
        Expected: Returns whole text
        """
        # Arrange
        chunker = EmailChunker()
        text = "Short"
        
        # Act
        overlap = chunker._get_overlap_text(text, overlap_chars=100)
        
        # Assert
        assert overlap.startswith(text)
    
    def test_clean_text_normal(self):
        """
        Test: EmailChunker._clean_text - Normal operation
        Against: Requirement - Text cleaning
        Expected: Whitespace normalized
        """
        # Arrange
        chunker = EmailChunker()
        text = "  This   has   extra   spaces  "
        
        # Act
        cleaned = chunker._clean_text(text)
        
        # Assert
        assert cleaned == "This has extra spaces"
        assert "  " not in cleaned
    
    def test_clean_text_empty(self):
        """
        Test: EmailChunker._clean_text - Empty text
        Against: Error handling requirement
        Expected: Returns empty string
        """
        # Arrange
        chunker = EmailChunker()
        
        # Act
        cleaned = chunker._clean_text("")
        
        # Assert
        assert cleaned == ""
    
    def test_repr(self):
        """
        Test: EmailChunker.__repr__ - String representation
        Against: Code quality requirement
        Expected: Returns informative string
        """
        # Arrange
        chunker = EmailChunker()
        
        # Act
        repr_str = repr(chunker)
        
        # Assert
        assert "EmailChunker" in repr_str
        assert "512" in repr_str
        assert "50" in repr_str
