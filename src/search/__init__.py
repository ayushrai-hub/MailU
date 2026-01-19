"""Search services."""

# Lazy imports for compatibility (ChromaDB has Python 3.14 compatibility issues)
try:
    from src.search.semantic_search import SemanticSearch
except (ImportError, Exception):
    SemanticSearch = None

from src.search.advanced_filter import AdvancedFilter, FilterError
from src.search.smart_search import SmartSearch, SmartSearchError

__all__ = ["SemanticSearch", "AdvancedFilter", "FilterError", "SmartSearch", "SmartSearchError"]
