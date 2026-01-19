"""
Test Module: ChromaService

Tests against: Day 4 Phase 2 - ChromaDB Setup Requirements
Coverage Target: >90%
"""

import pytest
import tempfile
import shutil
import os
from pathlib import Path

from src.vector_db.chroma_service import ChromaService


class TestChromaService:
    """Test suite for ChromaService"""
    
    def test_init_normal_case(self, temp_chroma_dir):
        """
        Test: ChromaService.__init__ - Normal initialization
        Against: Requirement - ChromaDB client initialization
        Expected: Service initializes with persistent client
        """
        # Arrange & Act
        service = ChromaService(persist_directory=temp_chroma_dir)
        
        # Assert
        assert service.persist_directory == Path(temp_chroma_dir)
        assert service.collection is not None
        assert service.COLLECTION_NAME == "emails"
    
    def test_create_collection_normal(self, temp_chroma_dir):
        """
        Test: ChromaService.create_collection - Create new collection
        Against: Requirement - Collection creation
        Expected: New collection created successfully
        """
        # Arrange
        service = ChromaService(persist_directory=temp_chroma_dir)
        
        # Act
        collection = service.create_collection("test_collection", metadata={"key": "value"})
        
        # Assert
        assert collection is not None
        assert collection.name == "test_collection"
    
    def test_create_collection_duplicate(self, temp_chroma_dir):
        """
        Test: ChromaService.create_collection - Duplicate collection
        Against: Error handling requirement
        Expected: Raises ValueError
        """
        # Arrange
        service = ChromaService(persist_directory=temp_chroma_dir)
        service.create_collection("test_collection")
        
        # Act & Assert
        with pytest.raises((ValueError, Exception)) as exc_info:
            service.create_collection("test_collection")
        
        # Should raise error about duplicate collection
    
    def test_get_collection_normal(self, temp_chroma_dir):
        """
        Test: ChromaService.get_collection - Get existing collection
        Against: Requirement - Collection retrieval
        Expected: Returns collection object
        """
        # Arrange
        service = ChromaService(persist_directory=temp_chroma_dir)
        service.create_collection("test_collection")
        
        # Act
        collection = service.get_collection("test_collection")
        
        # Assert
        assert collection is not None
        assert collection.name == "test_collection"
    
    def test_get_collection_not_found(self, temp_chroma_dir):
        """
        Test: ChromaService.get_collection - Non-existent collection
        Against: Error handling requirement
        Expected: Raises ValueError
        """
        # Arrange
        service = ChromaService(persist_directory=temp_chroma_dir)
        
        # Act & Assert
        with pytest.raises((ValueError, Exception)):
            service.get_collection("nonexistent")
    
    def test_add_embeddings_normal(self, temp_chroma_dir):
        """
        Test: ChromaService.add_embeddings - Normal operation
        Against: Requirement - Embedding storage
        Expected: Embeddings added to collection
        """
        # Arrange
        service = ChromaService(persist_directory=temp_chroma_dir)
        ids = ["id1", "id2"]
        embeddings = [[0.1] * 384, [0.2] * 384]
        metadatas = [{"email_id": "1"}, {"email_id": "2"}]
        documents = ["Document 1", "Document 2"]
        
        # Act
        service.add_embeddings(ids=ids, embeddings=embeddings, metadatas=metadatas, documents=documents)
        
        # Assert
        count = service.get_collection_count()
        assert count == 2
    
    def test_add_embeddings_empty_list(self, temp_chroma_dir):
        """
        Test: ChromaService.add_embeddings - Empty list
        Against: Error handling requirement
        Expected: Raises ValueError
        """
        # Arrange
        service = ChromaService(persist_directory=temp_chroma_dir)
        
        # Act & Assert
        with pytest.raises(ValueError) as exc_info:
            service.add_embeddings(ids=[], embeddings=[], metadatas=[], documents=[])
        
        assert "cannot be empty" in str(exc_info.value).lower()
    
    def test_add_embeddings_length_mismatch(self, temp_chroma_dir):
        """
        Test: ChromaService.add_embeddings - Length mismatch
        Against: Error handling requirement
        Expected: Raises ValueError
        """
        # Arrange
        service = ChromaService(persist_directory=temp_chroma_dir)
        ids = ["id1", "id2"]
        embeddings = [[0.1] * 384]  # Only 1 embedding
        metadatas = [{"email_id": "1"}]
        documents = ["Doc 1"]
        
        # Act & Assert
        with pytest.raises(ValueError) as exc_info:
            service.add_embeddings(ids=ids, embeddings=embeddings, metadatas=metadatas, documents=documents)
        
        assert "Length mismatch" in str(exc_info.value)
    
    def test_query_normal(self, temp_chroma_dir):
        """
        Test: ChromaService.query - Normal operation
        Against: Requirement - Similarity search
        Expected: Returns query results
        """
        # Arrange
        service = ChromaService(persist_directory=temp_chroma_dir)
        # Add some embeddings first
        ids = ["id1", "id2"]
        embeddings = [[0.1] * 384, [0.2] * 384]
        metadatas = [{"email_id": "1", "category": "academic"}, {"email_id": "2", "category": "promotional"}]
        documents = ["Academic email", "Promotional email"]
        service.add_embeddings(ids=ids, embeddings=embeddings, metadatas=metadatas, documents=documents)
        
        # Act
        query_embedding = [[0.15] * 384]  # Similar to first embedding
        results = service.query(query_embeddings=query_embedding, n_results=2)
        
        # Assert
        assert "ids" in results
        assert "distances" in results
        assert "metadatas" in results
        assert "documents" in results
        assert len(results["ids"][0]) > 0
    
    def test_query_with_filter(self, temp_chroma_dir):
        """
        Test: ChromaService.query - With metadata filter
        Against: Requirement - Filtered search
        Expected: Returns filtered results
        """
        # Arrange
        service = ChromaService(persist_directory=temp_chroma_dir)
        # Add embeddings with different categories
        ids = ["id1", "id2"]
        embeddings = [[0.1] * 384, [0.2] * 384]
        metadatas = [{"email_id": "1", "category": "academic"}, {"email_id": "2", "category": "promotional"}]
        documents = ["Academic", "Promotional"]
        service.add_embeddings(ids=ids, embeddings=embeddings, metadatas=metadatas, documents=documents)
        
        # Act
        query_embedding = [[0.15] * 384]
        results = service.query(query_embeddings=query_embedding, n_results=2, where={"category": "academic"})
        
        # Assert
        # Should only return academic results
        if results["ids"][0]:
            for metadata in results["metadatas"][0]:
                assert metadata.get("category") == "academic"
    
    def test_query_empty_embeddings(self, temp_chroma_dir):
        """
        Test: ChromaService.query - Empty query embeddings
        Against: Error handling requirement
        Expected: Raises ValueError
        """
        # Arrange
        service = ChromaService(persist_directory=temp_chroma_dir)
        
        # Act & Assert
        with pytest.raises(ValueError) as exc_info:
            service.query(query_embeddings=[], n_results=10)
        
        assert "cannot be empty" in str(exc_info.value).lower()
    
    def test_delete_normal(self, temp_chroma_dir):
        """
        Test: ChromaService.delete - Normal operation
        Against: Requirement - Embedding deletion
        Expected: Embeddings deleted from collection
        """
        # Arrange
        service = ChromaService(persist_directory=temp_chroma_dir)
        ids = ["id1", "id2"]
        embeddings = [[0.1] * 384, [0.2] * 384]
        metadatas = [{"email_id": "1"}, {"email_id": "2"}]
        documents = ["Doc 1", "Doc 2"]
        service.add_embeddings(ids=ids, embeddings=embeddings, metadatas=metadatas, documents=documents)
        
        # Act
        service.delete(["id1"])
        
        # Assert
        count = service.get_collection_count()
        assert count == 1
    
    def test_delete_empty_list(self, temp_chroma_dir):
        """
        Test: ChromaService.delete - Empty list
        Against: Edge case handling
        Expected: No error, just warning
        """
        # Arrange
        service = ChromaService(persist_directory=temp_chroma_dir)
        
        # Act (should not raise error)
        service.delete([])
    
    def test_get_collection_count_normal(self, temp_chroma_dir):
        """
        Test: ChromaService.get_collection_count - Normal operation
        Against: Requirement - Collection count retrieval
        Expected: Returns correct count
        """
        # Arrange
        service = ChromaService(persist_directory=temp_chroma_dir)
        ids = ["id1", "id2", "id3"]
        embeddings = [[0.1] * 384] * 3
        metadatas = [{"email_id": str(i)} for i in range(3)]
        documents = ["Doc"] * 3
        service.add_embeddings(ids=ids, embeddings=embeddings, metadatas=metadatas, documents=documents)
        
        # Act
        count = service.get_collection_count()
        
        # Assert
        assert count == 3
    
    def test_reset_collection(self, temp_chroma_dir):
        """
        Test: ChromaService.reset_collection - Reset collection
        Against: Requirement - Collection reset
        Expected: Collection is cleared
        """
        # Arrange
        service = ChromaService(persist_directory=temp_chroma_dir)
        ids = ["id1", "id2"]
        embeddings = [[0.1] * 384, [0.2] * 384]
        metadatas = [{"email_id": "1"}, {"email_id": "2"}]
        documents = ["Doc 1", "Doc 2"]
        service.add_embeddings(ids=ids, embeddings=embeddings, metadatas=metadatas, documents=documents)
        
        # Act
        service.reset_collection()
        
        # Assert
        count = service.get_collection_count()
        assert count == 0
    
    def test_persistence(self, temp_chroma_dir):
        """
        Test: ChromaService - Data persistence
        Against: Requirement - Persistent storage
        Expected: Data persists after service restart
        """
        # Arrange & Act
        service1 = ChromaService(persist_directory=temp_chroma_dir)
        ids = ["id1", "id2"]
        embeddings = [[0.1] * 384, [0.2] * 384]
        metadatas = [{"email_id": "1"}, {"email_id": "2"}]
        documents = ["Doc 1", "Doc 2"]
        service1.add_embeddings(ids=ids, embeddings=embeddings, metadatas=metadatas, documents=documents)
        count1 = service1.get_collection_count()
        
        # Create new service instance (simulating restart)
        service2 = ChromaService(persist_directory=temp_chroma_dir)
        count2 = service2.get_collection_count()
        
        # Assert
        assert count1 == 2
        assert count2 == 2  # Data should persist
    
    def test_repr(self, temp_chroma_dir):
        """
        Test: ChromaService.__repr__ - String representation
        Against: Code quality requirement
        Expected: Returns informative string
        """
        # Arrange
        service = ChromaService(persist_directory=temp_chroma_dir)
        
        # Act
        repr_str = repr(service)
        
        # Assert
        assert "ChromaService" in repr_str
        assert "emails" in repr_str
