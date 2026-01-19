"""
ChromaDB vector database integration service.

This module provides functionality to store and query embeddings
using ChromaDB for semantic search capabilities.
"""

import logging
import os
from typing import List, Dict, Optional, Any
from pathlib import Path

# Lazy import for ChromaDB (Python 3.14 compatibility)
try:
    import chromadb
    from chromadb.api.types import Documents, Embeddings, Metadatas
    from chromadb.config import Settings
    CHROMADB_AVAILABLE = True
except (ImportError, Exception) as e:
    chromadb = None
    Documents = None
    Embeddings = None
    Metadatas = None
    Settings = None
    CHROMADB_AVAILABLE = False

logger = logging.getLogger(__name__)


class ChromaService:
    """Service for managing ChromaDB vector database operations."""
    
    COLLECTION_NAME = "emails"
    
    def __init__(self, persist_directory: str = "data/chroma_data"):
        """
        Initialize ChromaDB client and collection.
        
        Args:
            persist_directory: Directory to persist ChromaDB data
                              Default: "data/chroma_data"
        
        Raises:
            RuntimeError: If ChromaDB client fails to initialize or ChromaDB is not available
        """
        if not CHROMADB_AVAILABLE or chromadb is None:
            raise RuntimeError(
                "ChromaDB is not available. This is likely due to Python 3.14 compatibility issues. "
                "ChromaDB uses pydantic v1 which is incompatible with Python 3.14+. "
                "Please use Python 3.11 or 3.12, or wait for ChromaDB to release a compatible version."
            )
        
        self.persist_directory = Path(persist_directory)
        
        # Create directory if it doesn't exist
        try:
            self.persist_directory.mkdir(parents=True, exist_ok=True)
            logger.info(f"ChromaDB persist directory: {self.persist_directory.absolute()}")
        except Exception as e:
            logger.error(f"Failed to create persist directory: {e}")
            raise RuntimeError(f"Failed to create persist directory: {e}")
        
        try:
            # Initialize persistent client
            self.client = chromadb.PersistentClient(
                path=str(self.persist_directory),
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            logger.info("✅ ChromaDB client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB client: {e}")
            raise RuntimeError(f"Failed to initialize ChromaDB client: {e}")
        
        # Initialize collection (create if not exists)
        self.collection = self._get_or_create_collection()
    
    def _get_or_create_collection(self):
        """
        Get existing collection or create new one.
        
        Returns:
            ChromaDB Collection object
        """
        try:
            # Try to get existing collection
            collection = self.client.get_collection(
                name=self.COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"}  # Cosine similarity
            )
            logger.info(f"✅ Retrieved existing collection: {self.COLLECTION_NAME}")
            return collection
        except Exception:
            # Collection doesn't exist, create it
            try:
                collection = self.client.create_collection(
                    name=self.COLLECTION_NAME,
                    metadata={"hnsw:space": "cosine"}  # Cosine similarity for embeddings
                )
                logger.info(f"✅ Created new collection: {self.COLLECTION_NAME}")
                return collection
            except Exception as e:
                logger.error(f"Failed to create collection: {e}")
                raise RuntimeError(f"Failed to create collection: {e}")
    
    def create_collection(
        self, 
        name: str, 
        metadata: Optional[Dict[str, Any]] = None
    ) -> Any:
        """
        Create a new collection.
        
        Args:
            name: Collection name
            metadata: Optional metadata for collection
            
        Returns:
            ChromaDB Collection object
            
        Raises:
            ValueError: If collection already exists
        """
        try:
            collection = self.client.create_collection(
                name=name,
                metadata=metadata or {}
            )
            logger.info(f"✅ Created collection: {name}")
            return collection
        except Exception as e:
            if "already exists" in str(e).lower():
                raise ValueError(f"Collection '{name}' already exists")
            raise RuntimeError(f"Failed to create collection: {e}")
    
    def get_collection(self, name: str) -> Any:
        """
        Get an existing collection.
        
        Args:
            name: Collection name
            
        Returns:
            ChromaDB Collection object
            
        Raises:
            ValueError: If collection doesn't exist
        """
        try:
            return self.client.get_collection(name=name)
        except Exception as e:
            if "not found" in str(e).lower() or "does not exist" in str(e).lower():
                raise ValueError(f"Collection '{name}' does not exist")
            raise RuntimeError(f"Failed to get collection: {e}")
    
    def add_embeddings(
        self,
        ids: List[str],
        embeddings: List[List[float]],
        metadatas: List[Dict[str, Any]],
        documents: List[str]
    ) -> None:
        """
        Add embeddings to the collection.
        
        Args:
            ids: List of unique IDs for each embedding
            embeddings: List of embedding vectors (list of floats)
            metadatas: List of metadata dicts (one per embedding)
            documents: List of document texts (one per embedding)
            
        Raises:
            ValueError: If input lengths don't match or are invalid
        """
        if not ids:
            raise ValueError("IDs list cannot be empty")
        
        # Validate lengths match
        if not (len(ids) == len(embeddings) == len(metadatas) == len(documents)):
            raise ValueError(
                f"Length mismatch: ids={len(ids)}, embeddings={len(embeddings)}, "
                f"metadatas={len(metadatas)}, documents={len(documents)}"
            )
        
        try:
            self.collection.add(
                ids=ids,
                embeddings=embeddings,
                metadatas=metadatas,
                documents=documents
            )
            logger.debug(f"Added {len(ids)} embeddings to collection")
        except Exception as e:
            logger.error(f"Failed to add embeddings: {e}")
            raise RuntimeError(f"Failed to add embeddings: {e}")
    
    def query(
        self,
        query_embeddings: List[List[float]],
        n_results: int = 10,
        where: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Query similar embeddings from the collection.
        
        Args:
            query_embeddings: List of query embedding vectors
            n_results: Number of results to return per query (default: 10)
            where: Optional metadata filter dict (e.g., {"category": "academic"})
            
        Returns:
            Dictionary with keys:
            - ids: List of lists of result IDs (one list per query)
            - distances: List of lists of distances (one list per query)
            - metadatas: List of lists of metadata dicts (one list per query)
            - documents: List of lists of document texts (one list per query)
        """
        if not query_embeddings:
            raise ValueError("query_embeddings cannot be empty")
        
        try:
            results = self.collection.query(
                query_embeddings=query_embeddings,
                n_results=n_results,
                where=where
            )
            logger.debug(f"Query returned {len(results.get('ids', [[]])[0])} results")
            return results
        except Exception as e:
            logger.error(f"Failed to query embeddings: {e}")
            raise RuntimeError(f"Failed to query embeddings: {e}")
    
    def delete(self, ids: List[str]) -> None:
        """
        Delete embeddings by IDs.
        
        Args:
            ids: List of IDs to delete
        """
        if not ids:
            logger.warning("Empty IDs list provided for deletion")
            return
        
        try:
            self.collection.delete(ids=ids)
            logger.debug(f"Deleted {len(ids)} embeddings from collection")
        except Exception as e:
            logger.error(f"Failed to delete embeddings: {e}")
            raise RuntimeError(f"Failed to delete embeddings: {e}")
    
    def get_collection_count(self, collection_name: Optional[str] = None) -> int:
        """
        Get the number of embeddings in a collection.
        
        Args:
            collection_name: Collection name (default: uses default collection)
            
        Returns:
            Number of embeddings in the collection
        """
        try:
            collection = self.collection if collection_name is None else self.get_collection(collection_name)
            count = collection.count()
            return count
        except Exception as e:
            logger.error(f"Failed to get collection count: {e}")
            raise RuntimeError(f"Failed to get collection count: {e}")
    
    def reset_collection(self) -> None:
        """
        Reset (clear all data from) the default collection.
        
        ⚠️ WARNING: This will delete all embeddings!
        """
        try:
            self.client.delete_collection(name=self.COLLECTION_NAME)
            self.collection = self._get_or_create_collection()
            logger.warning(f"✅ Collection '{self.COLLECTION_NAME}' has been reset")
        except Exception as e:
            logger.error(f"Failed to reset collection: {e}")
            raise RuntimeError(f"Failed to reset collection: {e}")
    
    def __repr__(self):
        count = self.get_collection_count()
        return f"<ChromaService(collection='{self.COLLECTION_NAME}', count={count})>"
