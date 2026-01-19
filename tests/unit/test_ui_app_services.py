"""
Test Module: App Services

Tests against: Day 7 Phase 1 - Service Initialization Requirements
Coverage Target: >90%
"""

import pytest
from unittest.mock import Mock, MagicMock, patch
import os
import sys

# Mock chromadb and its submodules before importing to avoid Python 3.14 compatibility issues
mock_chromadb = MagicMock()
mock_chromadb_api = MagicMock()
mock_chromadb_api_types = MagicMock()
mock_chromadb_config = MagicMock()

sys.modules['chromadb'] = mock_chromadb
sys.modules['chromadb.api'] = mock_chromadb_api
sys.modules['chromadb.api.types'] = mock_chromadb_api_types
sys.modules['chromadb.config'] = mock_chromadb_config

from src.ui.app_services import AppServices


class TestAppServices:
    """Test suite for AppServices"""
    
    def test_init(self):
        """Test AppServices initialization"""
        services = AppServices()
        assert services.db_session is None
        assert services.ollama_service is None
        assert services.rag_service is None
        assert services._initialized is False
    
    @patch('src.ui.app_services.get_engine')
    @patch('src.ui.app_services.get_session_local')
    @patch('src.ui.app_services.OllamaService')
    @patch('src.ui.app_services.EmbeddingService')
    @patch('src.ui.app_services.ChromaService')
    @patch('src.ui.app_services.SemanticSearch')
    @patch('src.ui.app_services.RAGService')
    @patch('src.ui.app_services.SenderAnalyzer')
    @patch('src.ui.app_services.ThreadAnalyzer')
    @patch('src.ui.app_services.SenderInsights')
    def test_initialize_success(
        self,
        mock_sender_insights,
        mock_thread_analyzer,
        mock_sender_analyzer,
        mock_rag_service,
        mock_semantic_search,
        mock_chroma_service,
        mock_embedding_service,
        mock_ollama_service,
        mock_get_session_local,
        mock_get_engine
    ):
        """Test successful service initialization"""
        # Setup mocks
        mock_engine = Mock()
        mock_get_engine.return_value = mock_engine
        mock_session_local = Mock()
        mock_get_session_local.return_value = mock_session_local
        mock_session = Mock()
        mock_session_local.return_value = mock_session
        
        mock_ollama = Mock()
        mock_ollama_service.return_value = mock_ollama
        
        mock_embedding = Mock()
        mock_embedding_service.return_value = mock_embedding
        
        mock_chroma = Mock()
        mock_chroma_service.return_value = mock_chroma
        
        mock_semantic = Mock()
        mock_semantic_search.return_value = mock_semantic
        
        mock_rag = Mock()
        mock_rag_service.return_value = mock_rag
        
        mock_sender = Mock()
        mock_sender_analyzer.return_value = mock_sender
        
        mock_thread = Mock()
        mock_thread_analyzer.return_value = mock_thread
        
        mock_insights = Mock()
        mock_sender_insights.return_value = mock_insights
        
        # Initialize services
        services = AppServices()
        services.initialize()
        
        # Verify initialization
        assert services._initialized is True
        assert services.db_session is not None
        assert services.ollama_service is not None
        assert services.rag_service is not None
    
    @patch('src.ui.app_services.get_engine')
    def test_initialize_database_failure(self, mock_get_engine):
        """Test initialization with database failure"""
        mock_get_engine.side_effect = Exception("Database error")
        
        services = AppServices()
        
        with pytest.raises(Exception):
            services.initialize()
        
        assert services._initialized is False
    
    @patch('src.ui.app_services.get_engine')
    @patch('src.ui.app_services.get_session_local')
    @patch('src.ui.app_services.OllamaService')
    def test_initialize_ollama_failure(
        self,
        mock_ollama_service,
        mock_get_session_local,
        mock_get_engine
    ):
        """Test initialization with Ollama failure"""
        mock_engine = Mock()
        mock_get_engine.return_value = mock_engine
        mock_session_local = Mock()
        mock_get_session_local.return_value = mock_session_local
        mock_session = Mock()
        mock_session_local.return_value = mock_session
        
        mock_ollama_service.side_effect = Exception("Ollama error")
        
        services = AppServices()
        services.initialize()
        
        # Should still initialize but without Ollama
        assert services._initialized is True
        assert services.db_session is not None
        assert services.ollama_service is None
    
    def test_cleanup(self):
        """Test cleanup of services"""
        services = AppServices()
        services.db_session = Mock()
        
        services.cleanup()
        
        assert services._initialized is False
        assert services.db_session is None
    
    def test_is_ready_false(self):
        """Test is_ready when services not ready"""
        services = AppServices()
        assert services.is_ready() is False
    
    def test_is_ready_true(self):
        """Test is_ready when services ready"""
        services = AppServices()
        services.db_session = Mock()
        services.semantic_search = Mock()
        services.rag_service = Mock()
        
        assert services.is_ready() is True
    
    def test_is_ready_partial(self):
        """Test is_ready with partial services"""
        services = AppServices()
        services.db_session = Mock()
        services.semantic_search = None
        services.rag_service = Mock()
        
        assert services.is_ready() is False
    
    @patch('src.ui.app_services.get_engine')
    @patch('src.ui.app_services.get_session_local')
    def test_initialize_twice(
        self,
        mock_get_session_local,
        mock_get_engine
    ):
        """Test initializing services twice"""
        mock_engine = Mock()
        mock_get_engine.return_value = mock_engine
        mock_session_local = Mock()
        mock_get_session_local.return_value = mock_session_local
        mock_session = Mock()
        mock_session_local.return_value = mock_session
        
        services = AppServices()
        services.initialize()
        
        # Should return early on second call
        services.initialize()
        
        assert services._initialized is True