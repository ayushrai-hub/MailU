"""
RAG optimization utilities.

This module provides optimization functions for improving
RAG retrieval and response quality.
"""

import logging
from typing import List, Dict, Optional, Any
from sqlalchemy.orm import Session
from sqlalchemy import or_, func

from src.search.semantic_search import SemanticSearch
from src.models.email_models import Email

logger = logging.getLogger(__name__)


class RAGOptimizer:
    """RAG optimization utilities."""
    
    def __init__(
        self,
        semantic_search: SemanticSearch,
        db_session: Session
    ):
        """
        Initialize the RAG optimizer.
        
        Args:
            semantic_search: SemanticSearch instance
            db_session: Database session for keyword search
        """
        self.semantic_search = semantic_search
        self.db_session = db_session
        logger.info("RAG optimizer initialized")
    
    def hybrid_search(
        self,
        query: str,
        k: int = 5,
        semantic_weight: float = 0.7,
        keyword_weight: float = 0.3,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Perform hybrid search combining semantic and keyword search.
        
        Args:
            query: Search query text
            k: Number of results to return (default: 5)
            semantic_weight: Weight for semantic search results (default: 0.7)
            keyword_weight: Weight for keyword search results (default: 0.3)
            filters: Optional metadata filters
            
        Returns:
            List of email dictionaries ranked by combined score
        """
        logger.debug(f"Hybrid search: query='{query[:50]}...', k={k}")
        
        # Get semantic search results
        semantic_results = self.semantic_search.search(
            query=query,
            k=k * 2,  # Get more results for merging
            filters=filters
        )
        
        # Get keyword search results
        keyword_results = self._keyword_search(query, k * 2, filters)
        
        # Merge and re-rank results
        merged_results = self._merge_results(
            semantic_results,
            keyword_results,
            semantic_weight,
            keyword_weight
        )
        
        # Deduplicate and return top-k
        unique_results = self._deduplicate_results(merged_results)
        
        return unique_results[:k]
    
    def _keyword_search(
        self,
        query: str,
        k: int = 10,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Perform keyword-based search using database full-text search.
        
        Args:
            query: Search query text
            k: Number of results to return
            filters: Optional metadata filters
            
        Returns:
            List of email dictionaries
        """
        try:
            # Split query into keywords
            keywords = query.lower().split()
            
            # Build search query
            query_obj = self.db_session.query(Email)
            
            # Apply filters
            if filters:
                if 'category' in filters:
                    query_obj = query_obj.filter(Email.category == filters['category'])
                if 'from_email' in filters:
                    query_obj = query_obj.filter(Email.from_email == filters['from_email'])
            
            # Full-text search on subject and body
            search_conditions = []
            for keyword in keywords:
                keyword_pattern = f"%{keyword}%"
                search_conditions.append(
                    or_(
                        Email.subject.ilike(keyword_pattern),
                        Email.body_text.ilike(keyword_pattern)
                    )
                )
            
            if search_conditions:
                combined_condition = or_(*search_conditions)
                query_obj = query_obj.filter(combined_condition)
            
            # Order by date (most recent first)
            emails = query_obj.order_by(Email.date.desc()).limit(k).all()
            
            # Convert to result format
            results = []
            for email in emails:
                # Calculate a simple relevance score based on keyword matches
                relevance_score = self._calculate_keyword_score(email, keywords)
                
                results.append({
                    "email": email,
                    "similarity_score": relevance_score,
                    "chunk_text": email.body_text[:300] if email.body_text else "",
                    "chunk_index": 0
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Keyword search failed: {e}")
            return []
    
    def _calculate_keyword_score(
        self,
        email: Email,
        keywords: List[str]
    ) -> float:
        """
        Calculate keyword match score for an email.
        
        Args:
            email: Email object
            keywords: List of keywords to match
            
        Returns:
            Relevance score (0.0-1.0)
        """
        if not keywords:
            return 0.5
        
        subject = (email.subject or "").lower()
        body_text = (email.body_text or "").lower()
        text = f"{subject} {body_text}"
        
        matches = sum(1 for keyword in keywords if keyword in text)
        score = matches / len(keywords)
        
        # Boost score if keyword is in subject
        subject_matches = sum(1 for keyword in keywords if keyword in subject)
        if subject_matches > 0:
            score += 0.2 * (subject_matches / len(keywords))
        
        return min(1.0, score)
    
    def _merge_results(
        self,
        semantic_results: List[Dict[str, Any]],
        keyword_results: List[Dict[str, Any]],
        semantic_weight: float,
        keyword_weight: float
    ) -> List[Dict[str, Any]]:
        """
        Merge semantic and keyword search results with weighted scores.
        
        Args:
            semantic_results: Results from semantic search
            keyword_results: Results from keyword search
            semantic_weight: Weight for semantic scores
            keyword_weight: Weight for keyword scores
            
        Returns:
            Merged and re-ranked results
        """
        # Create a map of email_id -> combined result
        results_map: Dict[int, Dict[str, Any]] = {}
        
        # Add semantic results
        for result in semantic_results:
            email = result.get('email')
            if not email:
                continue
            
            email_id = self._get_email_id(email)
            if email_id is None:
                continue
            
            score = result.get('similarity_score', 0.0) * semantic_weight
            
            if email_id not in results_map:
                results_map[email_id] = {
                    "email": email,
                    "combined_score": score,
                    "semantic_score": result.get('similarity_score', 0.0),
                    "keyword_score": 0.0,
                    "chunk_text": result.get('chunk_text', ''),
                    "chunk_index": result.get('chunk_index', 0)
                }
            else:
                results_map[email_id]["combined_score"] += score
                results_map[email_id]["semantic_score"] = result.get('similarity_score', 0.0)
                results_map[email_id]["chunk_text"] = result.get('chunk_text', '')
        
        # Add keyword results
        for result in keyword_results:
            email = result.get('email')
            if not email:
                continue
            
            email_id = self._get_email_id(email)
            if email_id is None:
                continue
            
            score = result.get('similarity_score', 0.0) * keyword_weight
            
            if email_id not in results_map:
                results_map[email_id] = {
                    "email": email,
                    "combined_score": score,
                    "semantic_score": 0.0,
                    "keyword_score": result.get('similarity_score', 0.0),
                    "chunk_text": result.get('chunk_text', ''),
                    "chunk_index": result.get('chunk_index', 0)
                }
            else:
                results_map[email_id]["combined_score"] += score
                results_map[email_id]["keyword_score"] = result.get('similarity_score', 0.0)
                # Use keyword result's chunk_text if semantic didn't have one
                if not results_map[email_id].get('chunk_text'):
                    results_map[email_id]["chunk_text"] = result.get('chunk_text', '')
        
        # Convert to list and sort by combined score
        merged_results = list(results_map.values())
        merged_results.sort(key=lambda x: x["combined_score"], reverse=True)
        
        # Update similarity_score to combined_score for consistency
        for result in merged_results:
            result["similarity_score"] = result["combined_score"]
        
        return merged_results
    
    def _deduplicate_results(
        self,
        results: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Remove duplicate emails from results.
        
        Args:
            results: List of result dictionaries
            
        Returns:
            Deduplicated results
        """
        seen_ids = set()
        unique_results = []
        
        for result in results:
            email = result.get('email')
            if not email:
                continue
            
            email_id = self._get_email_id(email)
            if email_id is None or email_id in seen_ids:
                continue
            
            seen_ids.add(email_id)
            unique_results.append(result)
        
        return unique_results
    
    def _get_email_id(self, email: Any) -> Optional[int]:
        """
        Extract email ID from email object or dict.
        
        Args:
            email: Email object or dict
            
        Returns:
            Email ID or None
        """
        if isinstance(email, dict):
            return email.get('id')
        else:
            return getattr(email, 'id', None)
    
    def optimize_retrieval_params(
        self,
        query: str,
        k_values: List[int] = [3, 5, 7, 10],
        filters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Test different retrieval parameters to find optimal k.
        
        Args:
            query: Test query
            k_values: List of k values to test
            filters: Optional filters
            
        Returns:
            Dictionary with test results and recommendations
        """
        results = {}
        
        for k in k_values:
            try:
                search_results = self.semantic_search.search(
                    query=query,
                    k=k,
                    filters=filters
                )
                
                results[k] = {
                    "num_results": len(search_results),
                    "avg_score": (
                        sum(r.get('similarity_score', 0.0) for r in search_results) / len(search_results)
                        if search_results else 0.0
                    ),
                    "min_score": (
                        min(r.get('similarity_score', 0.0) for r in search_results)
                        if search_results else 0.0
                    )
                }
            except Exception as e:
                logger.error(f"Error testing k={k}: {e}")
                results[k] = {"error": str(e)}
        
        # Recommend k based on score thresholds
        recommended_k = 5  # Default
        for k in sorted(k_values):
            if k in results and not results[k].get('error'):
                min_score = results[k].get('min_score', 0.0)
                if min_score >= 0.5:  # Good relevance threshold
                    recommended_k = k
                    break
        
        return {
            "results": results,
            "recommended_k": recommended_k
        }
    
    def __repr__(self) -> str:
        return f"<RAGOptimizer(semantic_search={self.semantic_search})>"
