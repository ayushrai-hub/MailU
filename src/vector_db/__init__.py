"""Vector database services."""

# Lazy import for ChromaDB (Python 3.14 compatibility)
try:
    from src.vector_db.chroma_service import ChromaService
    __all__ = ["ChromaService"]
except (ImportError, Exception):
    ChromaService = None
    __all__ = []
