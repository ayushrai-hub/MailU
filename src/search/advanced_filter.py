"""
Advanced filtering system for emails.

This module provides comprehensive filtering capabilities including:
- Multi-filter support with boolean operators (AND, OR, NOT)
- Filter presets for common searches
- Saved search functionality
- Complex filter combinations
"""

import logging
from typing import Dict, List, Optional, Any, Union
from datetime import datetime, timedelta, UTC
from sqlalchemy import and_, or_, not_, func
from sqlalchemy.orm import Query, Session
from sqlalchemy.sql import expression

from src.models.email_models import Email, SavedSearch

logger = logging.getLogger(__name__)


class FilterError(Exception):
    """Custom exception for filter-related errors."""
    pass


class AdvancedFilter:
    """
    Advanced filtering system for email queries.
    
    Supports multiple filter types, boolean operators, and filter presets.
    Provides a flexible query builder for complex email searches.
    """
    
    # Filter presets
    PRESETS = {
        "unread": {
            "read": False
        },
        "this_week": {
            "date_range": {
                "start": datetime.now() - timedelta(days=7),
                "end": datetime.now()
            }
        },
        "academic_only": {
            "category": "academic"
        },
        "starred": {
            "starred": True
        },
        "with_attachments": {
            "has_attachments": True
        },
        "last_month": {
            "date_range": {
                "start": datetime.now() - timedelta(days=30),
                "end": datetime.now()
            }
        }
    }
    
    def __init__(self, db_session: Session):
        """
        Initialize the AdvancedFilter.
        
        Args:
            db_session: SQLAlchemy database session
        """
        if not db_session:
            raise ValueError("db_session cannot be None")
        self.db_session = db_session
        self.base_query = db_session.query(Email)
    
    def apply_filters(self, filters: Dict[str, Any]) -> Query:
        """
        Apply multiple filters to the email query.
        
        Args:
            filters: Dictionary of filter parameters:
                - category: str or list[str] - Filter by category(ies)
                - categories: list[str] - Alias for category (OR within categories)
                - date_range: dict with 'start' and 'end' datetime keys
                - sender: str or list[str] - Filter by sender email(s)
                - keyword: str - Text search in subject/body
                - read: bool - Filter by read status
                - unread: bool - Filter by unread status (alias for read=False)
                - starred: bool - Filter by starred status
                - labels: str or list[str] - Filter by Gmail labels
                - has_attachments: bool - Filter by attachment presence
                - thread_id: str - Filter by thread ID
                - from_date: datetime - Emails after this date
                - to_date: datetime - Emails before this date
                
        Returns:
            SQLAlchemy Query object with filters applied
            
        Raises:
            FilterError: If filter validation fails
        """
        if not filters:
            logger.debug("No filters provided, returning base query")
            return self.base_query
        
        if not isinstance(filters, dict):
            raise FilterError(f"Filters must be a dictionary, got {type(filters)}")
        
        try:
            query = self.base_query
            
            # Category filter (supports multiple categories with OR logic)
            if "category" in filters or "categories" in filters:
                categories = filters.get("category") or filters.get("categories")
                if categories:
                    if isinstance(categories, str):
                        categories = [categories]
                    if isinstance(categories, list) and categories:
                        # OR within categories, AND with other filters
                        query = query.filter(Email.category.in_(categories))
                    elif not isinstance(categories, (str, list)):
                        raise FilterError(f"Category filter must be string or list, got {type(categories)}")
            
            # Date range filter
            if "date_range" in filters:
                date_range = filters["date_range"]
                if isinstance(date_range, dict):
                    start_date = date_range.get("start")
                    end_date = date_range.get("end")
                    if start_date:
                        if isinstance(start_date, str):
                            start_date = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
                        query = query.filter(Email.date >= start_date)
                    if end_date:
                        if isinstance(end_date, str):
                            end_date = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
                        query = query.filter(Email.date <= end_date)
            
            # Individual date filters
            if "from_date" in filters:
                from_date = filters["from_date"]
                if isinstance(from_date, str):
                    from_date = datetime.fromisoformat(from_date.replace('Z', '+00:00'))
                query = query.filter(Email.date >= from_date)
            
            if "to_date" in filters:
                to_date = filters["to_date"]
                if isinstance(to_date, str):
                    to_date = datetime.fromisoformat(to_date.replace('Z', '+00:00'))
                query = query.filter(Email.date <= to_date)
            
            # Sender filter (supports multiple senders with OR logic)
            if "sender" in filters or "from_email" in filters:
                senders = filters.get("sender") or filters.get("from_email")
                if senders:
                    if isinstance(senders, str):
                        senders = [senders]
                    if isinstance(senders, list) and senders:
                        query = query.filter(Email.from_email.in_(senders))
                    elif not isinstance(senders, (str, list)):
                        raise FilterError(f"Sender filter must be string or list, got {type(senders)}")
            
            # Keyword search (searches in subject and body)
            if "keyword" in filters:
                keyword = filters["keyword"]
                if keyword:
                    if not isinstance(keyword, str):
                        raise FilterError(f"Keyword filter must be string, got {type(keyword)}")
                    keyword_pattern = f"%{keyword}%"
                    query = query.filter(
                        or_(
                            Email.subject.ilike(keyword_pattern),
                            Email.body_text.ilike(keyword_pattern)
                        )
                    )
            
            # Read/unread filter
            if "read" in filters:
                read_status = filters["read"]
                if isinstance(read_status, bool):
                    query = query.filter(Email.read == read_status)
                elif not isinstance(read_status, bool):
                    raise FilterError(f"Read filter must be boolean, got {type(read_status)}")
            
            if "unread" in filters:
                unread_status = filters["unread"]
                if isinstance(unread_status, bool) and unread_status:
                    query = query.filter(Email.read == False)
            
            # Starred filter
            if "starred" in filters:
                starred_status = filters["starred"]
                if isinstance(starred_status, bool):
                    query = query.filter(Email.starred == starred_status)
                elif not isinstance(starred_status, bool):
                    raise FilterError(f"Starred filter must be boolean, got {type(starred_status)}")
            
            # Labels filter (Gmail labels)
            if "labels" in filters:
                labels = filters["labels"]
                if labels:
                    if isinstance(labels, str):
                        labels = [labels]
                    if isinstance(labels, list) and labels:
                        # Check if any label in the JSON array contains any of the specified labels
                        label_conditions = []
                        for label in labels:
                            label_conditions.append(Email.labels.contains([label]))
                        query = query.filter(or_(*label_conditions))
                    elif not isinstance(labels, (str, list)):
                        raise FilterError(f"Labels filter must be string or list, got {type(labels)}")
            
            # Attachments filter
            if "has_attachments" in filters:
                has_attachments = filters["has_attachments"]
                if isinstance(has_attachments, bool):
                    query = query.filter(Email.has_attachments == has_attachments)
                elif not isinstance(has_attachments, bool):
                    raise FilterError(f"Has attachments filter must be boolean, got {type(has_attachments)}")
            
            # Thread ID filter
            if "thread_id" in filters:
                thread_id = filters["thread_id"]
                if thread_id:
                    if not isinstance(thread_id, str):
                        raise FilterError(f"Thread ID filter must be string, got {type(thread_id)}")
                    query = query.filter(Email.thread_id == thread_id)
            
            logger.debug(f"Applied filters: {filters}")
            return query
            
        except Exception as e:
            logger.error(f"Error applying filters: {e}")
            if isinstance(e, FilterError):
                raise
            raise FilterError(f"Failed to apply filters: {e}")
    
    def combine_filters(
        self,
        filter_list: List[Dict[str, Any]],
        operator: str = "AND"
    ) -> Query:
        """
        Combine multiple filter dictionaries with boolean operators.
        
        Args:
            filter_list: List of filter dictionaries
            operator: Boolean operator to use ("AND", "OR", "NOT")
                - "AND": All filters must match (default)
                - "OR": Any filter matches
                - "NOT": None of the filters match (negation)
                
        Returns:
            SQLAlchemy Query object with combined filters
            
        Raises:
            FilterError: If operator is invalid or filter combination fails
        """
        if not filter_list:
            logger.debug("Empty filter list, returning base query")
            return self.base_query
        
        if not isinstance(filter_list, list):
            raise FilterError(f"Filter list must be a list, got {type(filter_list)}")
        
        operator = operator.upper()
        valid_operators = ["AND", "OR", "NOT"]
        if operator not in valid_operators:
            raise FilterError(f"Invalid operator '{operator}'. Must be one of {valid_operators}")
        
        try:
            # Build queries for each filter
            queries = []
            for i, filters in enumerate(filter_list):
                if not isinstance(filters, dict):
                    raise FilterError(f"Filter at index {i} must be a dictionary, got {type(filters)}")
                query = self.apply_filters(filters)
                queries.append(query)
            
            if not queries:
                return self.base_query
            
            # Combine queries based on operator
            if operator == "AND":
                # For AND, we need to intersect all conditions
                # Start with first query's conditions
                combined_query = queries[0]
                # Apply additional filters from other queries
                for query in queries[1:]:
                    # Get the WHERE clause conditions from each query
                    # This is complex, so we'll use a different approach
                    # Apply all filters to the base query instead
                    pass
                # Actually, simpler approach: apply all filters sequentially
                all_filters = {}
                for filter_dict in filter_list:
                    all_filters.update(filter_dict)
                return self.apply_filters(all_filters)
            
            elif operator == "OR":
                # For OR, we need to union the conditions
                # Get email IDs from each query and combine
                email_id_sets = []
                for query in queries:
                    email_ids = {email.id for email in query.all()}
                    email_id_sets.append(email_ids)
                
                # Union all email IDs
                combined_ids = set()
                for id_set in email_id_sets:
                    combined_ids.update(id_set)
                
                if combined_ids:
                    return self.base_query.filter(Email.id.in_(combined_ids))
                else:
                    # Return empty query
                    return self.base_query.filter(Email.id == -1)  # Impossible condition
            
            elif operator == "NOT":
                # For NOT, exclude emails matching any filter
                excluded_ids = set()
                for query in queries:
                    email_ids = {email.id for email in query.all()}
                    excluded_ids.update(email_ids)
                
                if excluded_ids:
                    return self.base_query.filter(~Email.id.in_(excluded_ids))
                else:
                    return self.base_query
            
            return self.base_query
            
        except Exception as e:
            logger.error(f"Error combining filters: {e}")
            if isinstance(e, FilterError):
                raise
            raise FilterError(f"Failed to combine filters: {e}")
    
    def apply_preset(self, preset_name: str) -> Query:
        """
        Apply a filter preset.
        
        Args:
            preset_name: Name of the preset (e.g., "unread", "this_week")
                Available presets: unread, this_week, academic_only, starred,
                with_attachments, last_month
                
        Returns:
            SQLAlchemy Query object with preset filters applied
            
        Raises:
            FilterError: If preset name is invalid
        """
        if not preset_name:
            raise FilterError("Preset name cannot be empty")
        
        if not isinstance(preset_name, str):
            raise FilterError(f"Preset name must be string, got {type(preset_name)}")
        
        preset_name = preset_name.lower()
        
        if preset_name not in self.PRESETS:
            available = ", ".join(self.PRESETS.keys())
            raise FilterError(
                f"Unknown preset '{preset_name}'. Available presets: {available}"
            )
        
        preset_filters = self.PRESETS[preset_name].copy()
        
        # Handle date range in presets (they use datetime.now() which needs to be evaluated)
        if "date_range" in preset_filters:
            date_range = preset_filters["date_range"]
            if isinstance(date_range, dict):
                start = date_range.get("start")
                end = date_range.get("end")
                # If they're callables or need evaluation, handle them
                if callable(start):
                    start = start()
                if callable(end):
                    end = end()
                preset_filters["date_range"] = {"start": start, "end": end}
        
        logger.debug(f"Applying preset: {preset_name} with filters: {preset_filters}")
        return self.apply_filters(preset_filters)
    
    def save_search(
        self,
        name: str,
        query_params: Dict[str, Any],
        user_id: Optional[str] = None
    ) -> SavedSearch:
        """
        Save a search query for later use.
        
        Args:
            name: Name for the saved search
            query_params: Filter parameters dictionary
            user_id: Optional user identifier
            
        Returns:
            SavedSearch object
            
        Raises:
            FilterError: If save operation fails
        """
        if not name or not isinstance(name, str) or not name.strip():
            raise FilterError("Search name cannot be empty")
        
        if not query_params or not isinstance(query_params, dict):
            raise FilterError("Query params must be a non-empty dictionary")
        
        try:
            # Check if name already exists for this user
            existing = self.db_session.query(SavedSearch).filter(
                SavedSearch.name == name
            )
            if user_id:
                existing = existing.filter(SavedSearch.user_id == user_id)
            existing = existing.first()
            
            if existing:
                # Update existing saved search
                existing.query_params = query_params
                existing.updated_at = datetime.now(UTC)
                saved_search = existing
                logger.debug(f"Updated saved search: {name}")
            else:
                # Create new saved search
                saved_search = SavedSearch(
                    name=name,
                    query_params=query_params,
                    user_id=user_id
                )
                self.db_session.add(saved_search)
                logger.debug(f"Created saved search: {name}")
            
            self.db_session.commit()
            return saved_search
            
        except Exception as e:
            self.db_session.rollback()
            logger.error(f"Error saving search: {e}")
            raise FilterError(f"Failed to save search: {e}")
    
    def load_search(self, search_id: Optional[int] = None, name: Optional[str] = None, user_id: Optional[str] = None) -> Optional[SavedSearch]:
        """
        Load a saved search by ID or name.
        
        Args:
            search_id: Saved search ID
            name: Saved search name
            user_id: Optional user identifier for filtering
            
        Returns:
            SavedSearch object or None if not found
            
        Raises:
            FilterError: If loading fails
        """
        if not search_id and not name:
            raise FilterError("Either search_id or name must be provided")
        
        try:
            query = self.db_session.query(SavedSearch)
            
            if search_id:
                query = query.filter(SavedSearch.id == search_id)
            elif name:
                query = query.filter(SavedSearch.name == name)
            
            if user_id:
                query = query.filter(SavedSearch.user_id == user_id)
            
            saved_search = query.first()
            
            if saved_search:
                # Update last_used timestamp
                saved_search.last_used = datetime.now(UTC)
                self.db_session.commit()
                logger.debug(f"Loaded saved search: {saved_search.name}")
            
            return saved_search
            
        except Exception as e:
            logger.error(f"Error loading search: {e}")
            raise FilterError(f"Failed to load search: {e}")
    
    def list_saved_searches(self, user_id: Optional[str] = None) -> List[SavedSearch]:
        """
        List all saved searches.
        
        Args:
            user_id: Optional user identifier to filter by
            
        Returns:
            List of SavedSearch objects
        """
        try:
            query = self.db_session.query(SavedSearch)
            
            if user_id:
                query = query.filter(SavedSearch.user_id == user_id)
            
            saved_searches = query.order_by(SavedSearch.last_used.desc(), SavedSearch.created_at.desc()).all()
            logger.debug(f"Listed {len(saved_searches)} saved searches")
            return saved_searches
            
        except Exception as e:
            logger.error(f"Error listing saved searches: {e}")
            return []
    
    def delete_saved_search(self, search_id: int, user_id: Optional[str] = None) -> bool:
        """
        Delete a saved search.
        
        Args:
            search_id: Saved search ID
            user_id: Optional user identifier for verification
            
        Returns:
            True if deleted, False if not found
            
        Raises:
            FilterError: If deletion fails
        """
        try:
            query = self.db_session.query(SavedSearch).filter(SavedSearch.id == search_id)
            
            if user_id:
                query = query.filter(SavedSearch.user_id == user_id)
            
            saved_search = query.first()
            
            if saved_search:
                self.db_session.delete(saved_search)
                self.db_session.commit()
                logger.debug(f"Deleted saved search: {search_id}")
                return True
            else:
                logger.warning(f"Saved search not found: {search_id}")
                return False
                
        except Exception as e:
            self.db_session.rollback()
            logger.error(f"Error deleting saved search: {e}")
            raise FilterError(f"Failed to delete saved search: {e}")
    
    def get_available_presets(self) -> List[str]:
        """
        Get list of available filter presets.
        
        Returns:
            List of preset names
        """
        return list(self.PRESETS.keys())
    
    def __repr__(self):
        return f"<AdvancedFilter(db_session={self.db_session})>"
