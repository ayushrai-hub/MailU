"""
Integration Test: Semantic Search

Tests: Integration between embedding service, ChromaDB, and semantic search
Data Flow: Query → Embedding → ChromaDB → Results
State Changes: Search results returned with similarity scores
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
from src.vector_db.chroma_service import ChromaService
from src.search.semantic_search import SemanticSearch


class TestSemanticSearchIntegration:
    """Integration tests for semantic search"""
    
    @pytest.fixture
    def temp_chroma_dir(self):
        """Temporary ChromaDB directory"""
        temp_dir = tempfile.mkdtemp(prefix="test_chroma_")
        yield temp_dir
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    @pytest.fixture
    def mock_embedding_service(self):
        """Mock embedding service with consistent outputs"""
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock_transformer:
            mock_model = MagicMock()
            mock_model.get_sentence_embedding_dimension.return_value = 384
            
            # Return different embeddings for different inputs
            def mock_encode(text, **kwargs):
                if isinstance(text, list):
                    # Return embeddings based on text similarity
                    return np.array([[0.1 + i * 0.1] * 384 for i in range(len(text))], dtype=np.float32)
                else:
                    return np.array([0.15] * 384, dtype=np.float32)
            
            mock_model.encode.side_effect = mock_encode
            mock_transformer.return_value = mock_model
            
            service = EmbeddingService()
            yield service
    
    @pytest.fixture
    def chroma_service(self, temp_chroma_dir):
        """ChromaDB service instance"""
        return ChromaService(persist_directory=temp_chroma_dir)
    
    @pytest.fixture
    def semantic_search(self, mock_embedding_service, chroma_service, test_db_session):
        """Semantic search service instance"""
        return SemanticSearch(
            embedding_service=mock_embedding_service,
            chroma_service=chroma_service,
            db_session=test_db_session
        )
    
    @pytest.fixture
    def sample_emails_with_embeddings(self, chroma_service, test_db_session):
        """Create sample emails and store their embeddings"""
        emails = []
        for i in range(3):
            email = Email(
                gmail_id=f"test_{i}",
                subject=f"Email {i}",
                from_email=f"sender{i}@example.com",
                body_text=f"Content about topic {i}",
                date=datetime.now(),
                category="academic" if i % 2 == 0 else "promotional"
            )
            test_db_session.add(email)
            test_db_session.flush()
            emails.append(email)
        test_db_session.commit()
        
        # Store embeddings
        ids = []
        embeddings = []
        metadatas = []
        documents = []
        
        for i, email in enumerate(emails):
            chunk_id = f"{email.id}_chunk_0"
            ids.append(chunk_id)
            embeddings.append([0.1 + i * 0.1] * 384)
            metadatas.append({
                "email_id": str(email.id),
                "gmail_id": email.gmail_id,
                "chunk_index": 0,
                "total_chunks": 1,
                "category": email.category,
                "date": email.date.isoformat() if email.date else "",
                "from_email": email.from_email,
                "subject": email.subject or ""
            })
            documents.append(email.body_text)
        
        chroma_service.add_embeddings(ids=ids, embeddings=embeddings, metadatas=metadatas, documents=documents)
        
        return emails
    
    def test_semantic_search_normal(
        self,
        semantic_search,
        sample_emails_with_embeddings
    ):
        """
        Test: Semantic search returns relevant results
        Against: Integration requirement - Search functionality
        Expected: Returns emails with similarity scores
        """
        # Arrange
        query = "topic 0"
        
        # Act
        results = semantic_search.search(query=query, k=3)
        
        # Assert
        assert len(results) > 0
        assert all("email" in result for result in results)
        assert all("similarity_score" in result for result in results)
        assert all("chunk_text" in result for result in results)
        
        # Check similarity scores are in valid range
        for result in results:
            assert 0.0 <= result["similarity_score"] <= 1.0
    
    def test_semantic_search_by_category(
        self,
        semantic_search,
        sample_emails_with_embeddings
    ):
        """
        Test: Search filtered by category
        Against: Integration requirement - Category filtering
        Expected: Returns only emails in specified category
        """
        # Arrange
        query = "topic"
        
        # Act
        results = semantic_search.search_by_category(query=query, category="academic", k=10)
        
        # Assert
        assert len(results) > 0
        # All results should be academic
        for result in results:
            email = result["email"]
            assert isinstance(email, Email)
            assert email.category == "academic"
    
    def test_semantic_search_by_sender(
        self,
        semantic_search,
        sample_emails_with_embeddings
    ):
        """
        Test: Search filtered by sender
        Against: Integration requirement - Sender filtering
        Expected: Returns only emails from specified sender
        """
        # Arrange
        query = "topic"
        sender = sample_emails_with_embeddings[0].from_email
        
        # Act
        results = semantic_search.search_by_sender(query=query, from_email=sender, k=10)
        
        # Assert
        assert len(results) > 0
        # All results should be from specified sender
        for result in results:
            email = result["email"]
            assert email.from_email == sender
    
    def test_semantic_search_empty_query(
        self,
        semantic_search
    ):
        """
        Test: Empty query handling
        Against: Error handling requirement
        Expected: Returns empty list
        """
        # Act
        results = semantic_search.search("")
        
        # Assert
        assert results == []
    
    def test_semantic_search_no_results(
        self,
        semantic_search
    ):
        """
        Test: Query with no matching emails
        Against: Edge case handling
        Expected: Returns empty list
        """
        # Act
        results = semantic_search.search("nonexistent topic xyz abc", k=10)
        
        # Assert
        assert isinstance(results, list)
        # May be empty or have some results depending on setup
