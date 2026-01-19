"""
Test Module: RAGService

Tests against: Day 5 Phase 2 - RAG Pipeline Requirements
Coverage Target: >90%
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

# Mock ChromaDB before importing (to avoid Python 3.14 compatibility issues)
import sys
mock_chromadb = MagicMock()
sys.modules['chromadb'] = mock_chromadb
sys.modules['chromadb.api'] = MagicMock()
sys.modules['chromadb.api.types'] = MagicMock()
sys.modules['chromadb.config'] = MagicMock()

from src.rag.rag_service import RAGService
from src.search.semantic_search import SemanticSearch
from src.llm.ollama_service import OllamaService


class TestRAGService:
    """Test suite for RAGService"""
    
    @pytest.fixture
    def mock_semantic_search(self):
        """Create a mock SemanticSearch instance"""
        return Mock(spec=SemanticSearch)
    
    @pytest.fixture
    def mock_ollama_service(self):
        """Create a mock OllamaService instance"""
        return Mock(spec=OllamaService)
    
    @pytest.fixture
    def rag_service(self, mock_semantic_search, mock_ollama_service):
        """Create a RAGService instance with mocked dependencies"""
        return RAGService(
            semantic_search=mock_semantic_search,
            ollama_service=mock_ollama_service
        )
    
    @pytest.fixture
    def sample_email(self):
        """Create a sample email object"""
        email = Mock()
        email.id = 1
        email.subject = "Test Email"
        email.from_email = "test@example.com"
        email.from_name = "Test User"
        email.date = datetime.now()
        email.body_text = "This is a test email body"
        return email
    
    @pytest.fixture
    def sample_context_emails(self, sample_email):
        """Create sample context emails"""
        return [
            {
                "email": sample_email,
                "similarity_score": 0.85,
                "chunk_text": "This is a test email body",
                "chunk_index": 0
            }
        ]
    
    def test_init_normal_case(self, mock_semantic_search, mock_ollama_service):
        """
        Test: RAGService.__init__ - Normal initialization
        Against: Requirement - Service initialization
        Expected: Service initializes with dependencies
        """
        # Act
        service = RAGService(
            semantic_search=mock_semantic_search,
            ollama_service=mock_ollama_service
        )
        
        # Assert
        assert service.semantic_search == mock_semantic_search
        assert service.ollama_service == mock_ollama_service
        assert service.prompt_templates is not None
    
    def test_retrieve_context_normal_case(self, rag_service, sample_context_emails):
        """
        Test: RAGService.retrieve_context - Normal operation
        Against: Requirement - Context retrieval
        Expected: Returns context emails
        """
        # Arrange
        rag_service.semantic_search.search.return_value = sample_context_emails
        
        # Act
        results = rag_service.retrieve_context("test query", k=5)
        
        # Assert
        assert results == sample_context_emails
        rag_service.semantic_search.search.assert_called_once_with(
            query="test query",
            k=5,
            filters=None
        )
    
    def test_retrieve_context_with_filters(self, rag_service, sample_context_emails):
        """
        Test: RAGService.retrieve_context - With filters
        Against: Requirement - Filtered retrieval
        Expected: Returns filtered results
        """
        # Arrange
        rag_service.semantic_search.search.return_value = sample_context_emails
        filters = {"category": "academic"}
        
        # Act
        results = rag_service.retrieve_context("test query", k=5, filters=filters)
        
        # Assert
        rag_service.semantic_search.search.assert_called_once_with(
            query="test query",
            k=5,
            filters=filters
        )
    
    def test_retrieve_context_search_failure(self, rag_service):
        """
        Test: RAGService.retrieve_context - Search failure
        Against: Error handling requirement
        Expected: Returns empty list
        """
        # Arrange
        rag_service.semantic_search.search.side_effect = Exception("Search failed")
        
        # Act
        results = rag_service.retrieve_context("test query", k=5)
        
        # Assert
        assert results == []
    
    def test_query_with_context_normal_case(
        self, rag_service, sample_context_emails, mock_ollama_service
    ):
        """
        Test: RAGService.query_with_context - Normal operation
        Against: Requirement - Answer generation
        Expected: Returns generated answer
        """
        # Arrange
        mock_ollama_service.chat.return_value = "This is the answer"
        
        # Act
        answer = rag_service.query_with_context(
            user_query="What is this about?",
            context_emails=sample_context_emails
        )
        
        # Assert
        assert answer == "This is the answer"
        mock_ollama_service.chat.assert_called_once()
        call_args = mock_ollama_service.chat.call_args
        messages = call_args[1]['messages']
        assert len(messages) >= 2  # System + user messages
        assert messages[0]['role'] == 'system'
        assert messages[-1]['role'] == 'user'
    
    def test_query_with_context_summary_query(
        self, rag_service, sample_context_emails, mock_ollama_service
    ):
        """
        Test: RAGService.query_with_context - Summary query
        Against: Requirement - Summary prompt template
        Expected: Uses summary template
        """
        # Arrange
        mock_ollama_service.chat.return_value = "Summary of emails"
        
        # Act
        answer = rag_service.query_with_context(
            user_query="Summarize these emails",
            context_emails=sample_context_emails
        )
        
        # Assert
        assert answer == "Summary of emails"
        mock_ollama_service.chat.assert_called_once()
    
    def test_query_with_context_conversation_history(
        self, rag_service, sample_context_emails, mock_ollama_service
    ):
        """
        Test: RAGService.query_with_context - With conversation history
        Against: Requirement - Conversation context
        Expected: Includes history in prompt
        """
        # Arrange
        mock_ollama_service.chat.return_value = "Answer"
        history = [
            {"role": "user", "content": "Previous question"},
            {"role": "assistant", "content": "Previous answer"}
        ]
        
        # Act
        answer = rag_service.query_with_context(
            user_query="Follow-up question",
            context_emails=sample_context_emails,
            conversation_history=history
        )
        
        # Assert
        mock_ollama_service.chat.assert_called_once()
        call_args = mock_ollama_service.chat.call_args
        messages = call_args[1]['messages']
        # Should include system, history, and user messages
        assert len(messages) >= 3
    
    def test_query_with_context_empty_emails(self, rag_service):
        """
        Test: RAGService.query_with_context - Empty context
        Against: Error handling requirement
        Expected: Returns appropriate message
        """
        # Act
        answer = rag_service.query_with_context(
            user_query="Test query",
            context_emails=[]
        )
        
        # Assert
        assert "don't have any relevant emails" in answer.lower()
    
    def test_query_with_context_generation_failure(
        self, rag_service, sample_context_emails, mock_ollama_service
    ):
        """
        Test: RAGService.query_with_context - Generation failure
        Against: Error handling requirement
        Expected: Raises RuntimeError
        """
        # Arrange
        mock_ollama_service.chat.side_effect = Exception("Generation failed")
        
        # Act & Assert
        with pytest.raises(RuntimeError) as exc_info:
            rag_service.query_with_context(
                user_query="Test query",
                context_emails=sample_context_emails
            )
        
        assert "Failed to generate answer" in str(exc_info.value)
    
    def test_query_normal_case(
        self, rag_service, sample_context_emails, mock_ollama_service
    ):
        """
        Test: RAGService.query - Normal operation
        Against: Requirement - Main query method
        Expected: Returns complete RAG response
        """
        # Arrange
        rag_service.semantic_search.search.return_value = sample_context_emails
        mock_ollama_service.chat.return_value = "This is the answer"
        
        # Act
        response = rag_service.query("What is this about?")
        
        # Assert
        assert response['answer'] == "This is the answer"
        assert 'sources' in response
        assert 'context_emails' in response
        assert 'query' in response
        assert len(response['sources']) > 0
    
    def test_query_empty_query(self, rag_service):
        """
        Test: RAGService.query - Empty query
        Against: Error handling requirement
        Expected: Returns error message
        """
        # Act
        response = rag_service.query("")
        
        # Assert
        assert "valid question" in response['answer'].lower()
        assert response['sources'] == []
    
    def test_query_no_results(self, rag_service):
        """
        Test: RAGService.query - No search results
        Against: Error handling requirement
        Expected: Returns appropriate message
        """
        # Arrange
        rag_service.semantic_search.search.return_value = []
        
        # Act
        response = rag_service.query("Random query")
        
        # Assert
        assert "don't have any relevant emails" in response['answer'].lower()
        assert response['sources'] == []
    
    def test_query_search_failure(self, rag_service):
        """
        Test: RAGService.query - Search failure
        Against: Error handling requirement
        Expected: Returns graceful error message
        """
        # Arrange
        rag_service.semantic_search.search.side_effect = Exception("Search failed")
        
        # Act
        response = rag_service.query("Test query")
        
        # Assert - Should handle gracefully with friendly message
        assert "don't have any relevant emails" in response['answer'].lower() or "error" in response['answer'].lower()
        assert response['sources'] == []
    
    def test_query_with_filters(
        self, rag_service, sample_context_emails, mock_ollama_service
    ):
        """
        Test: RAGService.query - With filters
        Against: Requirement - Filtered queries
        Expected: Applies filters to search
        """
        # Arrange
        rag_service.semantic_search.search.return_value = sample_context_emails
        mock_ollama_service.chat.return_value = "Answer"
        filters = {"category": "academic"}
        
        # Act
        response = rag_service.query("Test query", k=5, filters=filters)
        
        # Assert
        rag_service.semantic_search.search.assert_called_once_with(
            query="Test query",
            k=5,
            filters=filters
        )
    
    def test_search_by_category(
        self, rag_service, sample_context_emails, mock_ollama_service
    ):
        """
        Test: RAGService.search_by_category - Normal operation
        Against: Requirement - Category-specific search
        Expected: Filters by category
        """
        # Arrange
        rag_service.semantic_search.search.return_value = sample_context_emails
        mock_ollama_service.chat.return_value = "Answer"
        
        # Act
        response = rag_service.search_by_category(
            query="Test query",
            category="academic"
        )
        
        # Assert
        rag_service.semantic_search.search.assert_called_once_with(
            query="Test query",
            k=5,
            filters={"category": "academic"}
        )
        assert response['answer'] == "Answer"
    
    def test_search_by_date_range(
        self, rag_service, sample_context_emails, mock_ollama_service
    ):
        """
        Test: RAGService.search_by_date_range - Normal operation
        Against: Requirement - Date range search
        Expected: Filters by date range
        """
        # Arrange
        rag_service.semantic_search.search_by_date_range.return_value = sample_context_emails
        mock_ollama_service.chat.return_value = "Answer"
        start_date = datetime(2024, 1, 1)
        end_date = datetime(2024, 12, 31)
        
        # Act
        response = rag_service.search_by_date_range(
            query="Test query",
            start_date=start_date,
            end_date=end_date
        )
        
        # Assert
        rag_service.semantic_search.search_by_date_range.assert_called_once_with(
            query="Test query",
            start_date=start_date,
            end_date=end_date,
            k=5
        )
        assert response['answer'] == "Answer"
    
    def test_search_by_date_range_no_results(self, rag_service):
        """
        Test: RAGService.search_by_date_range - No results
        Against: Error handling requirement
        Expected: Returns appropriate message
        """
        # Arrange
        rag_service.semantic_search.search_by_date_range.return_value = []
        start_date = datetime(2024, 1, 1)
        end_date = datetime(2024, 12, 31)
        
        # Act
        response = rag_service.search_by_date_range(
            query="Test query",
            start_date=start_date,
            end_date=end_date
        )
        
        # Assert
        assert "don't have any relevant emails" in response['answer'].lower()
    
    def test_repr(self, rag_service):
        """
        Test: RAGService.__repr__ - String representation
        Against: Code quality requirement
        Expected: Returns informative string
        """
        # Act
        repr_str = repr(rag_service)
        
        # Assert
        assert "RAGService" in repr_str
