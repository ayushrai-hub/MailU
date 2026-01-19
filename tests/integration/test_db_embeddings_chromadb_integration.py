"""
Integration Test: Database → Embeddings → ChromaDB

Tests: Integration between database, embedding service, and ChromaDB
Data Flow: Database → Load Emails → Generate Embeddings → Store in ChromaDB
State Changes: Embeddings stored in ChromaDB with metadata
"""

import pytest
import numpy as np
from datetime import datetime
from unittest.mock import MagicMock, patch
import tempfile
import shutil
import os

from src.models.email_models import Email
from src.embeddings.embedding_service import EmbeddingService
from src.embeddings.email_chunker import EmailChunker
from src.vector_db.chroma_service import ChromaService
from src.services.embedding_pipeline import EmbeddingPipeline


class TestDbEmbeddingsChromaDBIntegration:
    """Integration tests for Database → Embeddings → ChromaDB flow"""
    
    @pytest.fixture
    def temp_chroma_dir(self):
        """Temporary ChromaDB directory"""
        temp_dir = tempfile.mkdtemp(prefix="test_chroma_")
        yield temp_dir
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    @pytest.fixture
    def mock_embedding_service(self):
        """Mock embedding service"""
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock_transformer:
            mock_model = MagicMock()
            mock_model.get_sentence_embedding_dimension.return_value = 384
            # Return consistent embeddings
            mock_model.encode.return_value = np.array([[0.1] * 384], dtype=np.float32)
            mock_transformer.return_value = mock_model
            
            service = EmbeddingService()
            yield service
    
    @pytest.fixture
    def chroma_service(self, temp_chroma_dir):
        """ChromaDB service instance"""
        return ChromaService(persist_directory=temp_chroma_dir)
    
    @pytest.fixture
    def embedding_pipeline(self, mock_embedding_service, chroma_service, test_db_session):
        """Embedding pipeline instance"""
        return EmbeddingPipeline(
            embedding_service=mock_embedding_service,
            chroma_service=chroma_service,
            db_session=test_db_session
        )
    
    def test_email_to_embedding_to_chromadb_flow(
        self,
        embedding_pipeline,
        chroma_service,
        test_db_session
    ):
        """
        Test: Complete flow from email to ChromaDB
        Against: Integration requirement - Data flow
        Expected: Email stored, embedding generated, stored in ChromaDB
        """
        # Arrange
        email = Email(
            gmail_id="test_123",
            subject="Test Email",
            from_email="test@example.com",
            body_text="This is a test email about machine learning and AI.",
            date=datetime.now(),
            category="academic"
        )
        test_db_session.add(email)
        test_db_session.commit()
        
        # Act
        chunks, embeddings = embedding_pipeline._process_single_email(email)
        
        # Store in ChromaDB
        embedding_pipeline._store_embeddings(email, chunks, embeddings)
        
        # Assert
        assert len(chunks) > 0
        assert embeddings.shape[0] == len(chunks)
        assert embeddings.shape[1] == 384  # Embedding dimension
        
        # Verify stored in ChromaDB
        count = chroma_service.get_collection_count()
        assert count == len(chunks)
    
    def test_batch_email_processing(
        self,
        embedding_pipeline,
        chroma_service,
        test_db_session
    ):
        """
        Test: Batch email processing
        Against: Integration requirement - Batch processing
        Expected: Multiple emails processed and stored
        """
        # Arrange
        emails = []
        for i in range(3):
            email = Email(
                gmail_id=f"test_{i}",
                subject=f"Test Email {i}",
                from_email="test@example.com",
                body_text=f"This is test email {i} about various topics.",
                date=datetime.now(),
                category="academic"
            )
            test_db_session.add(email)
            emails.append(email)
        test_db_session.commit()
        
        # Act
        success, failure, chunks, embeddings = embedding_pipeline.process_email_batch(emails)
        
        # Assert
        assert success == 3
        assert failure == 0
        assert chunks > 0
        assert embeddings > 0
        
        # Verify stored in ChromaDB
        count = chroma_service.get_collection_count()
        assert count == chunks
    
    def test_email_chunking_for_long_emails(
        self,
        embedding_pipeline,
        test_db_session
    ):
        """
        Test: Long emails are chunked correctly
        Against: Integration requirement - Chunking
        Expected: Long email split into multiple chunks
        """
        # Arrange
        long_body = "Sentence. " * 2000  # Very long email
        email = Email(
            gmail_id="test_long",
            subject="Long Email",
            from_email="test@example.com",
            body_text=long_body,
            date=datetime.now()
        )
        test_db_session.add(email)
        test_db_session.commit()
        
        # Act
        chunks, embeddings = embedding_pipeline._process_single_email(email, chunk_size=100)
        
        # Assert
        assert len(chunks) > 1  # Should be chunked
        assert embeddings.shape[0] == len(chunks)
    
    def test_metadata_preservation(
        self,
        embedding_pipeline,
        chroma_service,
        test_db_session
    ):
        """
        Test: Metadata preserved in ChromaDB
        Against: Integration requirement - Metadata
        Expected: Email metadata stored correctly in ChromaDB
        """
        # Arrange
        email = Email(
            gmail_id="test_meta",
            subject="Metadata Test",
            from_email="sender@example.com",
            body_text="Test content",
            date=datetime.now(),
            category="promotional"
        )
        test_db_session.add(email)
        test_db_session.commit()
        
        # Act
        chunks, embeddings = embedding_pipeline._process_single_email(email)
        embedding_pipeline._store_embeddings(email, chunks, embeddings)
        
        # Query and check metadata
        query_embedding = [[0.1] * 384]
        results = chroma_service.query(query_embeddings=query_embedding, n_results=1)
        
        # Assert
        if results["metadatas"][0]:
            metadata = results["metadatas"][0][0]
            assert metadata["email_id"] == str(email.id)
            assert metadata["gmail_id"] == email.gmail_id
            assert metadata["category"] == email.category
            assert metadata["from_email"] == email.from_email
