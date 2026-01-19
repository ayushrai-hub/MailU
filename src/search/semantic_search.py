"""
Semantic search service for emails.

This module provides functionality to search emails using semantic similarity
by querying ChromaDB vector database with query embeddings.
"""

import logging
from typing import List, Dict, Optional, Any
from datetime import datetime
from sqlalchemy.orm import Session

from src.models.email_models import Email
from src.embeddings.embedding_service import EmbeddingService

# Lazy import for ChromaDB (Python 3.14 compatibility)
try:
    from src.vector_db.chroma_service import ChromaService
except (ImportError, Exception):
    ChromaService = None

from src.utils.cache import cache_search_result
from src.utils.input_sanitizer import sanitize_query

logger = logging.getLogger(__name__)


class SemanticSearch:
    """Service for semantic search over email embeddings."""
    
    def __init__(
        self,
        embedding_service: EmbeddingService,
        chroma_service: ChromaService,
        db_session: Session
    ):
        """
        Initialize the semantic search service.
        
        Args:
            embedding_service: EmbeddingService instance for generating query embeddings
            chroma_service: ChromaService instance for querying embeddings
            db_session: SQLAlchemy database session for fetching full email data
        """
        self.embedding_service = embedding_service
        self.chroma_service = chroma_service
        self.db_session = db_session
    
    def search(
        self,
        query: str,
        k: int = 10,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search emails using semantic similarity with caching.
        
        Args:
            query: Search query text
            k: Number of results to return (default: 10)
            filters: Optional metadata filters (e.g., {"category": "academic"})
            
        Returns:
            List of result dictionaries, each containing:
            - email: Email object or dict
            - similarity_score: float (distance, lower is better, converted to similarity)
            - chunk_text: str (the chunk that matched)
            - chunk_index: int
        """
        # Sanitize input
        try:
            query = sanitize_query(query)
        except ValueError as e:
            logger.warning(f"Invalid query provided: {e}")
            return []
        
        # Check cache first
        from src.utils.cache import _search_cache, hash_query
        cache_key = f"search:{hash_query(query, {'filters': filters or {}, 'k': k})}"
        cached_result = _search_cache.get(cache_key)
        if cached_result is not None:
            logger.debug(f"Search cache hit for query: {query[:50]}...")
            return cached_result
        
        try:
            # Generate embedding for query
            query_embedding = self.embedding_service.generate_embedding(query)
            
            # Query ChromaDB
            results = self.chroma_service.query(
                query_embeddings=[query_embedding.tolist()],
                n_results=k,
                where=filters
            )
            
            # Process results
            search_results = self._process_search_results(results, k)
            
            # Cache result
            _search_cache.set(cache_key, search_results)
            logger.debug(f"Search query '{query[:50]}...' returned {len(search_results)} results")
            return search_results
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise RuntimeError(f"Search failed: {e}")
    
    def search_by_category(
        self,
        query: str,
        category: str,
        k: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search emails within a specific category.
        
        Args:
            query: Search query text
            category: Category to filter by
            k: Number of results to return (default: 10)
            
        Returns:
            List of search result dictionaries
        """
        filters = {"category": category}
        return self.search(query=query, k=k, filters=filters)
    
    def search_by_date_range(
        self,
        query: str,
        start_date: datetime,
        end_date: datetime,
        k: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search emails within a date range.
        
        Note: ChromaDB metadata filtering with dates requires string comparison.
        This method converts dates to ISO format strings for filtering.
        
        Args:
            query: Search query text
            start_date: Start date (inclusive)
            end_date: End date (inclusive)
            k: Number of results to return (default: 10)
            
        Returns:
            List of search result dictionaries
        """
        # ChromaDB doesn't support date range queries directly in metadata
        # We'll filter after retrieval instead
        # Get more results to account for filtering
        all_results = self.search(query=query, k=k * 3, filters=None)
        
        # Filter by date range
        filtered_results = []
        start_iso = start_date.isoformat()
        end_iso = end_date.isoformat()
        
        for result in all_results:
            email = result.get("email")
            if not email:
                continue
            
            if isinstance(email, Email):
                email_date = email.date.isoformat() if email.date else None
            elif isinstance(email, dict):
                email_date = email.get("date")
                if email_date and isinstance(email_date, datetime):
                    email_date = email_date.isoformat()
            else:
                continue
            
            if email_date and start_iso <= email_date <= end_iso:
                filtered_results.append(result)
                if len(filtered_results) >= k:
                    break
        
        return filtered_results
    
    def search_by_sender(
        self,
        query: str,
        from_email: str,
        k: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search emails from a specific sender.
        
        Args:
            query: Search query text
            from_email: Sender email to filter by
            k: Number of results to return (default: 10)
            
        Returns:
            List of search result dictionaries
        """
        filters = {"from_email": from_email}
        return self.search(query=query, k=k, filters=filters)
    
    def _process_search_results(
        self,
        chroma_results: Dict[str, Any],
        k: int
    ) -> List[Dict[str, Any]]:
        """
        Process ChromaDB query results and fetch full email data.
        
        Args:
            chroma_results: Raw results from ChromaDB query
            k: Number of results requested
            
        Returns:
            List of processed search result dictionaries
        """
        if not chroma_results:
            return []
        
        # Extract result lists (ChromaDB returns lists of lists)
        ids_lists = chroma_results.get("ids", [])
        distances_lists = chroma_results.get("distances", [])
        metadatas_lists = chroma_results.get("metadatas", [])
        documents_lists = chroma_results.get("documents", [])
        
        if not ids_lists or not ids_lists[0]:
            return []
        
        # Get first query results (we only query with one embedding)
        result_ids = ids_lists[0]
        result_distances = distances_lists[0] if distances_lists else [1.0] * len(result_ids)
        result_metadatas = metadatas_lists[0] if metadatas_lists else [{}] * len(result_ids)
        result_documents = documents_lists[0] if documents_lists else [""] * len(result_ids)
        
        # Process results
        processed_results = []
        seen_email_ids = set()  # Track to avoid duplicates
        
        for i, (chunk_id, distance, metadata, chunk_text) in enumerate(
            zip(result_ids, result_distances, result_metadatas, result_documents)
        ):
            # Extract email ID from metadata
            email_id = metadata.get("email_id")
            if not email_id:
                logger.warning(f"Missing email_id in metadata for chunk {chunk_id}")
                continue
            
            # Skip if we've already seen this email (remove duplicates)
            if email_id in seen_email_ids:
                continue
            
            try:
                email_id_int = int(email_id)
            except (ValueError, TypeError):
                logger.warning(f"Invalid email_id in metadata: {email_id}")
                continue
            
            # Fetch full email from database
            email = self.db_session.query(Email).filter(Email.id == email_id_int).first()
            
            if not email:
                logger.warning(f"Email {email_id} not found in database")
                continue
            
            # Convert distance to similarity score (cosine distance: 0 = identical, 2 = opposite)
            # Similarity: 1 - (distance / 2) for cosine distance
            similarity_score = 1.0 - (distance / 2.0) if distance <= 2.0 else 0.0
            similarity_score = max(0.0, min(1.0, similarity_score))  # Clamp to [0, 1]
            
            # Create result dictionary
            result = {
                "email": email,
                "similarity_score": similarity_score,
                "chunk_text": chunk_text or "",
                "chunk_index": metadata.get("chunk_index", 0)
            }
            
            processed_results.append(result)
            seen_email_ids.add(email_id)
            
            # Limit results
            if len(processed_results) >= k:
                break
        
        # Sort by similarity score (descending)
        processed_results.sort(key=lambda x: x["similarity_score"], reverse=True)
        
        return processed_results
    
    def __repr__(self):
        return f"<SemanticSearch(embedding_service={self.embedding_service}, chroma_service={self.chroma_service})>"
