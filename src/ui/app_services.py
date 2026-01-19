"""
Service initialization for Streamlit app.
"""

import os
import logging
from typing import Optional
from sqlalchemy.orm import Session

from src.db.database import get_engine, get_session_local
from src.llm.ollama_service import OllamaService
from src.embeddings.embedding_service import EmbeddingService

# Lazy imports for ChromaDB (Python 3.14 compatibility issue)
try:
    from src.vector_db.chroma_service import ChromaService
    CHROMADB_AVAILABLE = True
except (ImportError, Exception) as e:
    ChromaService = None
    CHROMADB_AVAILABLE = False
    import logging
    logger = logging.getLogger(__name__)
    logger.warning(f"ChromaDB not available (Python 3.14 compatibility issue): {e}")

# Lazy imports for search services (Python 3.14 compatibility)
try:
    from src.search.semantic_search import SemanticSearch
except (ImportError, Exception) as e:
    SemanticSearch = None
    logger.warning(f"SemanticSearch not available: {e}")

from src.search.advanced_filter import AdvancedFilter
from src.search.smart_search import SmartSearch
from src.services.attachment_service import AttachmentService
from src.services.gmail_service import GmailService
from src.rag.rag_service import RAGService
from src.analysis.sender_analyzer import SenderAnalyzer
from src.analysis.thread_analyzer import ThreadAnalyzer
from src.analysis.sender_insights import SenderInsights

logger = logging.getLogger(__name__)


class AppServices:
    """Container for initialized services."""
    
    def __init__(self):
        """Initialize all services."""
        self.db_session: Optional[Session] = None
        self.ollama_service: Optional[OllamaService] = None
        self.embedding_service: Optional[EmbeddingService] = None
        self.chroma_service: Optional[ChromaService] = None
        self.semantic_search: Optional[SemanticSearch] = None
        self.advanced_filter: Optional[AdvancedFilter] = None
        self.smart_search: Optional[SmartSearch] = None
        self.attachment_service: Optional[AttachmentService] = None
        self.gmail_service: Optional[GmailService] = None
        self.rag_service: Optional[RAGService] = None
        self.sender_analyzer: Optional[SenderAnalyzer] = None
        self.thread_analyzer: Optional[ThreadAnalyzer] = None
        self.sender_insights: Optional[SenderInsights] = None
        self._initialized = False
    
    def initialize(
        self,
        database_url: str = "sqlite:///./mailu.db",
        ollama_base_url: str = "http://localhost:11434",
        chroma_persist_dir: str = "./chroma_db",
        attachment_storage_path: str = "./attachments",
        gmail_token_path: Optional[str] = None
    ) -> None:
        """
        Initialize all services.
        
        Args:
            database_url: Database connection URL
            ollama_base_url: Ollama server URL
            chroma_persist_dir: ChromaDB persistence directory
        """
        if self._initialized:
            return
        
        try:
            # Initialize database
            engine = get_engine(database_url)
            SessionLocal = get_session_local(engine)
            self.db_session = SessionLocal()
            
            # Initialize Ollama service
            try:
                self.ollama_service = OllamaService(base_url=ollama_base_url)
            except Exception as e:
                logger.warning(f"Ollama service initialization failed: {e}")
                self.ollama_service = None
            
            # Initialize embedding service
            try:
                self.embedding_service = EmbeddingService()
            except Exception as e:
                logger.warning(f"Embedding service initialization failed: {e}")
                self.embedding_service = None
            
            # Initialize ChromaDB service (skip if not available due to Python 3.14 compatibility)
            if CHROMADB_AVAILABLE and ChromaService is not None:
                try:
                    self.chroma_service = ChromaService(
                        persist_directory=chroma_persist_dir
                    )
                except Exception as e:
                    logger.warning(f"ChromaDB service initialization failed: {e}")
                    self.chroma_service = None
            else:
                logger.warning("ChromaDB not available (Python 3.14 compatibility issue). Semantic search will be disabled.")
                self.chroma_service = None
            
            # Initialize semantic search (only if ChromaDB and SemanticSearch are available)
            if SemanticSearch and self.embedding_service and self.chroma_service:
                try:
                    self.semantic_search = SemanticSearch(
                        embedding_service=self.embedding_service,
                        chroma_service=self.chroma_service,
                        db_session=self.db_session
                    )
                except Exception as e:
                    logger.warning(f"Semantic search initialization failed: {e}")
                    self.semantic_search = None
            else:
                logger.info("Semantic search disabled (ChromaDB not available on Python 3.14)")
                self.semantic_search = None
            
            # Initialize RAG service
            if self.semantic_search and self.ollama_service:
                try:
                    self.rag_service = RAGService(
                        semantic_search=self.semantic_search,
                        ollama_service=self.ollama_service
                    )
                except Exception as e:
                    logger.warning(f"RAG service initialization failed: {e}")
                    self.rag_service = None
            
            # Initialize advanced filter
            try:
                self.advanced_filter = AdvancedFilter(self.db_session)
            except Exception as e:
                logger.warning(f"Advanced filter initialization failed: {e}")
                self.advanced_filter = None
            
            # Initialize smart search
            try:
                self.smart_search = SmartSearch(
                    db_session=self.db_session,
                    semantic_search=self.semantic_search
                )
            except Exception as e:
                logger.warning(f"Smart search initialization failed: {e}")
                self.smart_search = None
            
            # Initialize Gmail service (optional, for attachment download)
            if gmail_token_path and os.path.exists(gmail_token_path):
                try:
                    self.gmail_service = GmailService(token_path=gmail_token_path)
                except Exception as e:
                    logger.warning(f"Gmail service initialization failed: {e}")
                    self.gmail_service = None
            
            # Initialize attachment service
            try:
                self.attachment_service = AttachmentService(
                    db_session=self.db_session,
                    gmail_service=self.gmail_service,
                    storage_base_path=attachment_storage_path
                )
            except Exception as e:
                logger.warning(f"Attachment service initialization failed: {e}")
                self.attachment_service = None
            
            # Initialize analyzers
            try:
                self.sender_analyzer = SenderAnalyzer(self.db_session)
                self.thread_analyzer = ThreadAnalyzer(self.db_session)
                if self.sender_analyzer:
                    self.sender_insights = SenderInsights(self.sender_analyzer)
            except Exception as e:
                logger.warning(f"Analyzer initialization failed: {e}")
            
            self._initialized = True
            logger.info("All services initialized successfully")
            
        except Exception as e:
            logger.error(f"Service initialization failed: {e}")
            raise
    
    def cleanup(self) -> None:
        """Cleanup services and close connections."""
        if self.db_session:
            try:
                self.db_session.close()
            except Exception:
                pass
        
        self._initialized = False
    
    def is_ready(self) -> bool:
        """Check if essential services are ready."""
        # Database is required, but semantic search and RAG are optional
        # (semantic search disabled due to ChromaDB Python 3.14 compatibility)
        return self.db_session is not None