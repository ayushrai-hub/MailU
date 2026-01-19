"""
Smart search features for enhanced email search experience.

This module provides:
- Autocomplete for senders
- Category suggestions
- Related emails feature
- Search history tracking
"""

import logging
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta, UTC
from sqlalchemy import func, distinct, desc, or_
from sqlalchemy.orm import Session

from src.models.email_models import Email, Category, SearchHistory
from src.search.semantic_search import SemanticSearch

logger = logging.getLogger(__name__)


class SmartSearchError(Exception):
    """Custom exception for smart search errors."""
    pass


class SmartSearch:
    """
    Smart search features for enhanced email discovery.
    
    Provides autocomplete, suggestions, related emails, and search history.
    """
    
    def __init__(
        self,
        db_session: Session,
        semantic_search: Optional[SemanticSearch] = None
    ):
        """
        Initialize SmartSearch.
        
        Args:
            db_session: SQLAlchemy database session
            semantic_search: Optional SemanticSearch instance for semantic queries
        """
        if not db_session:
            raise ValueError("db_session cannot be None")
        self.db_session = db_session
        self.semantic_search = semantic_search
    
    def autocomplete_senders(
        self,
        query: str,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Get sender autocomplete suggestions based on partial email or name.
        
        Args:
            query: Partial email address or name to search for
            limit: Maximum number of suggestions to return (default: 20)
            
        Returns:
            List of dictionaries with sender information:
            [
                {
                    "email": str,
                    "name": str,
                    "count": int  # Number of emails from this sender
                },
                ...
            ]
            
        Raises:
            SmartSearchError: If autocomplete fails
        """
        if not query:
            return []
        
        if not isinstance(query, str):
            raise SmartSearchError(f"Query must be string, got {type(query)}")
        
        if limit <= 0:
            raise SmartSearchError(f"Limit must be positive, got {limit}")
        
        try:
            query_pattern = f"%{query}%"
            
            # Search in both email and name fields
            results = self.db_session.query(
                Email.from_email,
                Email.from_name,
                func.count(Email.id).label('count')
            ).filter(
                or_(
                    Email.from_email.ilike(query_pattern),
                    Email.from_name.ilike(query_pattern)
                )
            ).group_by(
                Email.from_email,
                Email.from_name
            ).order_by(
                desc('count'),
                Email.from_email
            ).limit(limit).all()
            
            suggestions = []
            seen_emails = set()
            
            for result in results:
                email = result.from_email or ""
                name = result.from_name or ""
                count = result.count
                
                # Avoid duplicates (same email with different names)
                if email and email not in seen_emails:
                    seen_emails.add(email)
                    suggestions.append({
                        "email": email,
                        "name": name,
                        "count": count
                    })
            
            logger.debug(f"Autocomplete for '{query}' returned {len(suggestions)} suggestions")
            return suggestions
            
        except Exception as e:
            logger.error(f"Error in autocomplete_senders: {e}")
            raise SmartSearchError(f"Autocomplete failed: {e}")
    
    def suggest_categories(
        self,
        query: str,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Suggest relevant categories based on search query.
        
        Uses keyword matching and semantic similarity if available.
        
        Args:
            query: Search query text
            limit: Maximum number of suggestions (default: 5)
            
        Returns:
            List of dictionaries with category information:
            [
                {
                    "name": str,
                    "match_score": float,  # Relevance score (0-1)
                    "email_count": int
                },
                ...
            ]
            
        Raises:
            SmartSearchError: If suggestion fails
        """
        if not query:
            return []
        
        if not isinstance(query, str):
            raise SmartSearchError(f"Query must be string, got {type(query)}")
        
        if limit <= 0:
            raise SmartSearchError(f"Limit must be positive, got {limit}")
        
        try:
            query_lower = query.lower()
            
            # Get all categories with email counts
            category_stats = self.db_session.query(
                Email.category,
                func.count(Email.id).label('count')
            ).filter(
                Email.category.isnot(None)
            ).group_by(
                Email.category
            ).all()
            
            suggestions = []
            
            for category, count in category_stats:
                if not category:
                    continue
                
                # Calculate match score based on keyword matching
                category_lower = category.lower()
                match_score = 0.0
                
                # Exact match
                if category_lower == query_lower:
                    match_score = 1.0
                # Contains match
                elif query_lower in category_lower or category_lower in query_lower:
                    match_score = 0.7
                # Word match
                else:
                    query_words = query_lower.split()
                    category_words = category_lower.split()
                    common_words = set(query_words) & set(category_words)
                    if common_words:
                        match_score = len(common_words) / max(len(query_words), len(category_words))
                
                if match_score > 0:
                    suggestions.append({
                        "name": category,
                        "match_score": match_score,
                        "email_count": count
                    })
            
            # Sort by match score and email count
            suggestions.sort(
                key=lambda x: (x["match_score"], x["email_count"]),
                reverse=True
            )
            
            # Use semantic search for better suggestions if available
            if self.semantic_search and len(suggestions) < limit:
                try:
                    # Search for emails matching the query and get their categories
                    semantic_results = self.semantic_search.search(query=query, k=10)
                    category_scores = {}
                    
                    for result in semantic_results:
                        email = result.get("email")
                        if email and hasattr(email, 'category') and email.category:
                            category = email.category
                            similarity = result.get("similarity_score", 0.0)
                            
                            if category not in category_scores:
                                category_scores[category] = 0.0
                            category_scores[category] += similarity
                    
                    # Add semantic suggestions
                    for category, score in category_scores.items():
                        # Check if already in suggestions
                        existing = next(
                            (s for s in suggestions if s["name"] == category),
                            None
                        )
                        
                        if existing:
                            # Boost existing score
                            existing["match_score"] = max(existing["match_score"], score / 10.0)
                        else:
                            # Add new suggestion
                            # Get count
                            count = next(
                                (c for cat, c in category_stats if cat == category),
                                0
                            )
                            suggestions.append({
                                "name": category,
                                "match_score": score / 10.0,  # Normalize
                                "email_count": count
                            })
                except Exception as e:
                    logger.warning(f"Semantic category suggestion failed: {e}")
            
            # Sort again and limit
            suggestions.sort(
                key=lambda x: (x["match_score"], x["email_count"]),
                reverse=True
            )
            
            result = suggestions[:limit]
            logger.debug(f"Category suggestions for '{query}' returned {len(result)} suggestions")
            return result
            
        except Exception as e:
            logger.error(f"Error in suggest_categories: {e}")
            raise SmartSearchError(f"Category suggestion failed: {e}")
    
    def get_related_emails(
        self,
        email: Email,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Get emails related to the given email using semantic similarity.
        
        Args:
            email: Email object to find related emails for
            limit: Maximum number of related emails to return (default: 5)
            
        Returns:
            List of dictionaries with related email information:
            [
                {
                    "email": Email object,
                    "similarity_score": float,
                    "reason": str  # Why it's related
                },
                ...
            ]
            
        Raises:
            SmartSearchError: If semantic search is not available or fails
        """
        if not email:
            raise SmartSearchError("Email cannot be None")
        
        if not isinstance(email, Email):
            raise SmartSearchError(f"Email must be Email object, got {type(email)}")
        
        if limit <= 0:
            raise SmartSearchError(f"Limit must be positive, got {limit}")
        
        if not self.semantic_search:
            raise SmartSearchError("Semantic search is not available")
        
        try:
            # Build query from email content
            query_parts = []
            
            if email.subject:
                query_parts.append(email.subject)
            if email.body_text:
                # Use first 500 chars of body
                query_parts.append(email.body_text[:500])
            
            if not query_parts:
                logger.warning(f"Email {email.id} has no searchable content")
                return []
            
            query = " ".join(query_parts)
            
            # Search for similar emails
            results = self.semantic_search.search(query=query, k=limit + 1)
            
            # Filter out the email itself and format results
            related = []
            for result in results:
                result_email = result.get("email")
                if not result_email:
                    continue
                
                # Skip the email itself
                if isinstance(result_email, Email) and result_email.id == email.id:
                    continue
                if isinstance(result_email, dict) and result_email.get("id") == email.id:
                    continue
                
                similarity_score = result.get("similarity_score", 0.0)
                
                # Determine reason for relationship
                reason = "Semantic similarity"
                if isinstance(result_email, Email):
                    if result_email.subject and email.subject:
                        if result_email.subject.lower() == email.subject.lower():
                            reason = "Same subject"
                    if result_email.from_email == email.from_email:
                        reason = "Same sender"
                    if result_email.thread_id and email.thread_id and result_email.thread_id == email.thread_id:
                        reason = "Same thread"
                
                related.append({
                    "email": result_email,
                    "similarity_score": similarity_score,
                    "reason": reason
                })
                
                if len(related) >= limit:
                    break
            
            logger.debug(f"Found {len(related)} related emails for email {email.id}")
            return related
            
        except Exception as e:
            logger.error(f"Error in get_related_emails: {e}")
            raise SmartSearchError(f"Related emails search failed: {e}")
    
    def add_to_search_history(
        self,
        query: str,
        results_count: Optional[int] = None
    ) -> SearchHistory:
        """
        Add a search query to search history.
        
        Args:
            query: Search query text
            results_count: Number of results returned (optional)
            
        Returns:
            SearchHistory object
            
        Raises:
            SmartSearchError: If history tracking fails
        """
        if not query:
            raise SmartSearchError("Query cannot be empty")
        
        if not isinstance(query, str):
            raise SmartSearchError(f"Query must be string, got {type(query)}")
        
        try:
            search_history = SearchHistory(
                query=query,
                results_count=results_count
            )
            
            self.db_session.add(search_history)
            self.db_session.commit()
            
            logger.debug(f"Added search to history: {query[:50]}")
            return search_history
            
        except Exception as e:
            self.db_session.rollback()
            logger.error(f"Error adding to search history: {e}")
            raise SmartSearchError(f"Failed to add to search history: {e}")
    
    def get_search_history(
        self,
        limit: int = 20,
        days: Optional[int] = None
    ) -> List[SearchHistory]:
        """
        Get recent search history.
        
        Args:
            limit: Maximum number of history entries to return (default: 20)
            days: Only return searches from last N days (optional)
            
        Returns:
            List of SearchHistory objects, most recent first
            
        Raises:
            SmartSearchError: If history retrieval fails
        """
        if limit <= 0:
            raise SmartSearchError(f"Limit must be positive, got {limit}")
        
        try:
            query = self.db_session.query(SearchHistory)
            
            if days and days > 0:
                cutoff_date = datetime.now(UTC) - timedelta(days=days)
                query = query.filter(SearchHistory.timestamp >= cutoff_date)
            
            history = query.order_by(
                desc(SearchHistory.timestamp)
            ).limit(limit).all()
            
            logger.debug(f"Retrieved {len(history)} search history entries")
            return history
            
        except Exception as e:
            logger.error(f"Error getting search history: {e}")
            raise SmartSearchError(f"Failed to get search history: {e}")
    
    def clear_search_history(self, days: Optional[int] = None) -> int:
        """
        Clear search history.
        
        Args:
            days: Only clear searches older than N days (optional, if None clears all)
            
        Returns:
            Number of entries deleted
            
        Raises:
            SmartSearchError: If clearing fails
        """
        try:
            query = self.db_session.query(SearchHistory)
            
            if days and days > 0:
                cutoff_date = datetime.now(UTC) - timedelta(days=days)
                query = query.filter(SearchHistory.timestamp < cutoff_date)
            
            count = query.count()
            query.delete(synchronize_session=False)
            self.db_session.commit()
            
            logger.debug(f"Cleared {count} search history entries")
            return count
            
        except Exception as e:
            self.db_session.rollback()
            logger.error(f"Error clearing search history: {e}")
            raise SmartSearchError(f"Failed to clear search history: {e}")
    
    def __repr__(self):
        return f"<SmartSearch(db_session={self.db_session}, semantic_search={self.semantic_search is not None})>"
