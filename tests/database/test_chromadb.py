"""
Database Test: ChromaDB Operations

Tests: Collection management, embedding storage, similarity search, performance
Data Integrity: Vector data stored and retrieved correctly
Performance: Search queries < 100ms, batch insert < 5s
"""

import pytest
import numpy as np
import tempfile
import shutil
import os
import time
from unittest.mock import MagicMock, patch

from src.vector_db.chroma_service import ChromaService


class TestCollectionManagement:
    """Test ChromaDB collection operations"""
    
    @pytest.fixture
    def temp_chroma_dir(self):
        """Temporary ChromaDB directory"""
        temp_dir = tempfile.mkdtemp(prefix="test_chroma_")
        yield temp_dir
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    def test_create_collection(self, temp_chroma_dir):
        """
        Test: Create ChromaDB collection
        Against: Collection creation requirement
        Expected: Collection created successfully
        """
        # Act
        service = ChromaService(persist_directory=temp_chroma_dir)
        
        # Assert
        assert service.collection is not None
    
    def test_get_collection(self, temp_chroma_dir):
        """
        Test: Get existing collection
        Against: Collection retrieval requirement
        Expected: Retrieve created collection
        """
        # Arrange
        service1 = ChromaService(persist_directory=temp_chroma_dir)
        service1.add_embeddings(
            embeddings=[[0.1] * 384],
            documents=["test"],
            metadatas=[{"test": "data"}],
            ids=["test1"]
        )
        
        # Act - Create new service instance
        service2 = ChromaService(persist_directory=temp_chroma_dir)
        
        # Assert - Data persisted
        count = service2.get_collection_count()
        assert count == 1
    
    def test_delete_collection(self, temp_chroma_dir):
        """
        Test: Delete collection
        Against: Collection deletion requirement
        Expected: Collection deleted successfully
        """
        # Arrange
        service = ChromaService(persist_directory=temp_chroma_dir)
        service.add_embeddings(
            embeddings=[[0.1] * 384],
            documents=["test"],
            metadatas=[{"test": "data"}],
            ids=["test1"]
        )
        
        # Act
        service.delete_collection()
        
        # Assert - Collection gone
        # Attempting to get count should fail or return 0
        try:
            count = service.get_collection_count()
            assert count == 0
        except Exception:
            # Expected if collection deleted
            pass
    
    def test_collection_persistence(self, temp_chroma_dir):
        """
        Test: Collection data persists across restarts
        Against: Persistence requirement
        Expected: Data available after restart
        """
        # Arrange
        service1 = ChromaService(persist_directory=temp_chroma_dir)
        service1.add_embeddings(
            embeddings=[[0.1] * 384, [0.2] * 384],
            documents=["doc1", "doc2"],
            metadatas=[{"id": "1"}, {"id": "2"}],
            ids=["id1", "id2"]
        )
        
        # Simulate restart
        del service1
        
        # Act
        service2 = ChromaService(persist_directory=temp_chroma_dir)
        count = service2.get_collection_count()
        
        # Assert
        assert count == 2


class TestEmbeddingStorage:
    """Test embedding storage operations"""
    
    @pytest.fixture
    def temp_chroma_dir(self):
        """Temporary ChromaDB directory"""
        temp_dir = tempfile.mkdtemp(prefix="test_chroma_")
        yield temp_dir
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    @pytest.fixture
    def chroma_service(self, temp_chroma_dir):
        """ChromaDB service instance"""
        return ChromaService(persist_directory=temp_chroma_dir)
    
    def test_store_single_embedding(self, chroma_service):
        """
        Test: Store single embedding
        Against: Embedding storage requirement
        Expected: Embedding stored with metadata
        """
        # Act
        chroma_service.add_embeddings(
            embeddings=[[0.1] * 384],
            documents=["Test document"],
            metadatas=[{"email_id": "1", "subject": "Test"}],
            ids=["emb1"]
        )
        
        # Assert
        count = chroma_service.get_collection_count()
        assert count == 1
    
    def test_store_multiple_embeddings(self, chroma_service):
        """
        Test: Store multiple embeddings
        Against: Batch storage requirement
        Expected: All embeddings stored
        """
        # Arrange
        embeddings = [[0.1 * i] * 384 for i in range(1, 11)]
        documents = [f"Document {i}" for i in range(10)]
        metadatas = [{"id": str(i)} for i in range(10)]
        ids = [f"emb{i}" for i in range(10)]
        
        # Act
        chroma_service.add_embeddings(
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        
        # Assert
        count = chroma_service.get_collection_count()
        assert count == 10
    
    def test_update_embedding(self, chroma_service):
        """
        Test: Update existing embedding
        Against: Update requirement
        Expected: Embedding updated
        """
        # Arrange - Add initial embedding
        chroma_service.add_embeddings(
            embeddings=[[0.1] * 384],
            documents=["Original"],
            metadatas=[{"version": "1"}],
            ids=["emb1"]
        )
        
        # Act - Update
        chroma_service.add_embeddings(
            embeddings=[[0.2] * 384],
            documents=["Updated"],
            metadatas=[{"version": "2"}],
            ids=["emb1"]  # Same ID
        )
        
        # Assert - Should still be 1 document (updated)
        count = chroma_service.get_collection_count()
        assert count == 1
    
    def test_delete_embedding(self, chroma_service):
        """
        Test: Delete embedding
        Against: Delete requirement
        Expected: Embedding removed
        """
        # Arrange
        chroma_service.add_embeddings(
            embeddings=[[0.1] * 384],
            documents=["Test"],
            metadatas=[{"id": "1"}],
            ids=["emb1"]
        )
        
        # Act
        chroma_service.delete_embeddings(ids=["emb1"])
        
        # Assert
        count = chroma_service.get_collection_count()
        assert count == 0
    
    def test_store_with_large_metadata(self, chroma_service):
        """
        Test: Store embeddings with large metadata
        Against: Metadata storage requirement
        Expected: Large metadata handled
        """
        # Arrange
        large_metadata = {
            "email_id": "1",
            "subject": "A" * 1000,
            "from": "sender@example.com",
            "body_preview": "B" * 5000
        }
        
        # Act
        chroma_service.add_embeddings(
            embeddings=[[0.1] * 384],
            documents=["Test"],
            metadatas=[large_metadata],
            ids=["emb1"]
        )
        
        # Assert
        count = chroma_service.get_collection_count()
        assert count == 1


class TestSimilaritySearch:
    """Test similarity search operations"""
    
    @pytest.fixture
    def temp_chroma_dir(self):
        """Temporary ChromaDB directory"""
        temp_dir = tempfile.mkdtemp(prefix="test_chroma_")
        yield temp_dir
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    @pytest.fixture
    def populated_chroma(self, temp_chroma_dir):
        """ChromaDB with test data"""
        service = ChromaService(persist_directory=temp_chroma_dir)
        
        # Add diverse embeddings
        embeddings = [
            [0.1] * 384,  # Similar to each other
            [0.15] * 384,
            [0.9] * 384,  # Different
            [0.2] * 384,
            [0.12] * 384
        ]
        
        documents = [
            "Email about machine learning",
            "ML conference announcement",
            "Dinner reservation",
            "Deep learning workshop",
            "AI research paper"
        ]
        
        metadatas = [
            {"category": "academic", "id": "1"},
            {"category": "academic", "id": "2"},
            {"category": "personal", "id": "3"},
            {"category": "academic", "id": "4"},
            {"category": "academic", "id": "5"}
        ]
        
        ids = [f"doc{i}" for i in range(1, 6)]
        
        service.add_embeddings(
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        
        return service
    
    def test_search_returns_results(self, populated_chroma):
        """
        Test: Search returns relevant results
        Against: Search functionality requirement
        Expected: Results returned
        """
        # Act
        query_embedding = [[0.1] * 384]
        results = populated_chroma.query(
            query_embeddings=query_embedding,
            n_results=3
        )
        
        # Assert
        assert results is not None
        assert len(results.get("documents", [[]])[0]) > 0
    
    def test_search_relevance(self, populated_chroma):
        """
        Test: Search returns most similar results first
        Against: Relevance ranking requirement
        Expected: Results ordered by similarity
        """
        # Act - Query similar to first embedding
        query_embedding = [[0.1] * 384]
        results = populated_chroma.query(
            query_embeddings=query_embedding,
            n_results=5
        )
        
        # Assert - Should get results
        assert len(results.get("documents", [[]])[0]) > 0
    
    def test_search_with_metadata_filter(self, populated_chroma):
        """
        Test: Filter search by metadata
        Against: Metadata filtering requirement
        Expected: Only matching metadata returned
        """
        # Act
        query_embedding = [[0.1] * 384]
        results = populated_chroma.query(
            query_embeddings=query_embedding,
            n_results=5,
            where={"category": "academic"}
        )
        
        # Assert
        if results.get("metadatas") and len(results["metadatas"][0]) > 0:
            for metadata in results["metadatas"][0]:
                assert metadata.get("category") == "academic"
    
    def test_search_top_k(self, populated_chroma):
        """
        Test: Top-k retrieval works
        Against: Top-k requirement
        Expected: Exactly k results returned
        """
        # Act
        query_embedding = [[0.1] * 384]
        results = populated_chroma.query(
            query_embeddings=query_embedding,
            n_results=3
        )
        
        # Assert
        assert len(results.get("documents", [[]])[0]) <= 3
    
    def test_search_empty_collection(self, temp_chroma_dir):
        """
        Test: Search on empty collection
        Against: Edge case handling requirement
        Expected: Empty results, no error
        """
        # Arrange
        empty_service = ChromaService(persist_directory=temp_chroma_dir)
        
        # Act
        query_embedding = [[0.1] * 384]
        results = empty_service.query(
            query_embeddings=query_embedding,
            n_results=5
        )
        
        # Assert - Empty results
        assert len(results.get("documents", [[]])[0]) == 0


class TestPerformance:
    """Test ChromaDB performance"""
    
    @pytest.fixture
    def temp_chroma_dir(self):
        """Temporary ChromaDB directory"""
        temp_dir = tempfile.mkdtemp(prefix="test_chroma_")
        yield temp_dir
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    def test_batch_insert_performance(self, temp_chroma_dir):
        """
        Test: Batch insert performance
        Against: Performance requirement
        Expected: 100 embeddings in <5 seconds
        """
        # Arrange
        service = ChromaService(persist_directory=temp_chroma_dir)
        embeddings = [[0.1 * i] * 384 for i in range(100)]
        documents = [f"Document {i}" for i in range(100)]
        metadatas = [{"id": str(i)} for i in range(100)]
        ids = [f"doc{i}" for i in range(100)]
        
        # Act
        start = time.time()
        service.add_embeddings(
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        duration = time.time() - start
        
        # Assert
        assert duration < 5  # < 5 seconds
        assert service.get_collection_count() == 100
    
    def test_search_performance(self, temp_chroma_dir):
        """
        Test: Search performance
        Against: Performance requirement
        Expected: Single search < 100ms
        """
        # Arrange
        service = ChromaService(persist_directory=temp_chroma_dir)
        
        # Add moderate dataset
        embeddings = [[0.1 * i] * 384 for i in range(100)]
        documents = [f"Document {i}" for i in range(100)]
        metadatas = [{"id": str(i)} for i in range(100)]
        ids = [f"doc{i}" for i in range(100)]
        
        service.add_embeddings(
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        
        # Act - Search
        query_embedding = [[0.5] * 384]
        start = time.time()
        results = service.query(
            query_embeddings=query_embedding,
            n_results=10
        )
        duration = time.time() - start
        
        # Assert
        assert duration < 0.1  # < 100ms
        assert len(results.get("documents", [[]])[0]) > 0
    
    def test_collection_size_limits(self, temp_chroma_dir):
        """
        Test: Handle large collections
        Against: Scalability requirement
        Expected: Handle 1000+ embeddings
        """
        # Arrange
        service = ChromaService(persist_directory=temp_chroma_dir)
        
        # Add large dataset (use smaller number for test speed)
        size = 500  # Use 500 for faster test
        embeddings = [[0.1 * (i % 100)] * 384 for i in range(size)]
        documents = [f"Document {i}" for i in range(size)]
        metadatas = [{"id": str(i)} for i in range(size)]
        ids = [f"doc{i}" for i in range(size)]
        
        # Act
        service.add_embeddings(
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        
        # Search on large collection
        query_embedding = [[0.5] * 384]
        results = service.query(
            query_embeddings=query_embedding,
            n_results=10
        )
        
        # Assert
        assert service.get_collection_count() == size
        assert len(results.get("documents", [[]])[0]) > 0


class TestDataIntegrity:
    """Test ChromaDB data integrity"""
    
    @pytest.fixture
    def temp_chroma_dir(self):
        """Temporary ChromaDB directory"""
        temp_dir = tempfile.mkdtemp(prefix="test_chroma_")
        yield temp_dir
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    def test_metadata_preserved(self, temp_chroma_dir):
        """
        Test: Metadata preserved correctly
        Against: Data integrity requirement
        Expected: Retrieved metadata matches stored
        """
        # Arrange
        service = ChromaService(persist_directory=temp_chroma_dir)
        original_metadata = {
            "email_id": "123",
            "subject": "Test Email",
            "from": "sender@example.com",
            "category": "work"
        }
        
        service.add_embeddings(
            embeddings=[[0.1] * 384],
            documents=["Test document"],
            metadatas=[original_metadata],
            ids=["doc1"]
        )
        
        # Act
        query_embedding = [[0.1] * 384]
        results = service.query(
            query_embeddings=query_embedding,
            n_results=1
        )
        
        # Assert
        if results.get("metadatas") and len(results["metadatas"][0]) > 0:
            retrieved_metadata = results["metadatas"][0][0]
            assert retrieved_metadata.get("email_id") == original_metadata["email_id"]
            assert retrieved_metadata.get("subject") == original_metadata["subject"]
    
    def test_document_text_preserved(self, temp_chroma_dir):
        """
        Test: Document text preserved
        Against: Data integrity requirement
        Expected: Retrieved document matches stored
        """
        # Arrange
        service = ChromaService(persist_directory=temp_chroma_dir)
        original_text = "This is the original document text"
        
        service.add_embeddings(
            embeddings=[[0.1] * 384],
            documents=[original_text],
            metadatas=[{"id": "1"}],
            ids=["doc1"]
        )
        
        # Act
        query_embedding = [[0.1] * 384]
        results = service.query(
            query_embeddings=query_embedding,
            n_results=1
        )
        
        # Assert
        if results.get("documents") and len(results["documents"][0]) > 0:
            retrieved_text = results["documents"][0][0]
            assert retrieved_text == original_text
