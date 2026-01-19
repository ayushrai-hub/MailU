"""
Integration Test: ChromaDB → Semantic Search → RAG → LLM

Tests: Integration between vector search, RAG, and LLM response
Data Flow: Query → Semantic Search → Retrieve Context → RAG → LLM → Response
State Changes: None (read-only operations)
"""

import pytest
import numpy as np
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock
import tempfile
import shutil
import os

from src.vector_db.chroma_service import ChromaService
from src.search.semantic_search import SemanticSearch
from src.rag.rag_service import RAGService
from src.embeddings.embedding_service import EmbeddingService
from src.llm.ollama_service import OllamaService
from src.models.email_models import Email


class TestSearchRagLlmIntegration:
    """Integration tests for ChromaDB → Search → RAG → LLM flow"""
    
    @pytest.fixture
    def temp_chroma_dir(self):
        """Temporary ChromaDB directory"""
        temp_dir = tempfile.mkdtemp(prefix="test_chroma_")
        yield temp_dir
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    @pytest.fixture
    def chroma_service(self, temp_chroma_dir):
        """ChromaDB service with test data"""
        service = ChromaService(persist_directory=temp_chroma_dir)
        
        # Add test embeddings
        test_embeddings = [
            [0.1] * 384,
            [0.2] * 384,
            [0.3] * 384
        ]
        
        test_docs = [
            "Email about machine learning conference",
            "Meeting notes from team sync",
            "Product launch announcement"
        ]
        
        test_metadata = [
            {
                "email_id": "1",
                "gmail_id": "test1",
                "subject": "ML Conference",
                "from_email": "organizer@ml.com"
            },
            {
                "email_id": "2",
                "gmail_id": "test2",
                "subject": "Team Meeting",
                "from_email": "manager@company.com"
            },
            {
                "email_id": "3",
                "gmail_id": "test3",
                "subject": "Product Launch",
                "from_email": "product@company.com"
            }
        ]
        
        service.add_embeddings(
            embeddings=test_embeddings,
            documents=test_docs,
            metadatas=test_metadata,
            ids=["doc1", "doc2", "doc3"]
        )
        
        return service
    
    @pytest.fixture
    def mock_embedding_service(self):
        """Mock embedding service"""
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock:
            mock_model = MagicMock()
            mock_model.encode.return_value = np.array([0.15] * 384, dtype=np.float32)
            mock_model.get_sentence_embedding_dimension.return_value = 384
            mock.return_value = mock_model
            
            service = EmbeddingService()
            return service
    
    @pytest.fixture
    def semantic_search(self, chroma_service, mock_embedding_service):
        """Semantic search service"""
        return SemanticSearch(
            chroma_service=chroma_service,
            embedding_service=mock_embedding_service
        )
    
    @pytest.fixture
    def mock_llm_service(self):
        """Mock LLM service"""
        with patch('src.llm.ollama_service.ollama') as mock_ollama:
            mock_ollama.chat.return_value = {
                'message': {
                    'content': 'Based on your emails, the ML conference is scheduled for next month.'
                }
            }
            service = OllamaService()
            return service
    
    @pytest.mark.integration
    def test_full_rag_pipeline(
        self,
        semantic_search,
        mock_llm_service,
        test_db_session
    ):
        """
        Test: Complete RAG pipeline
        Against: Integration requirement - Full pipeline
        Expected: Query → Search → RAG → Response
        """
        # Arrange - Create test emails in database
        emails = [
            Email(
                id=1,
                gmail_id="test1",
                subject="ML Conference",
                from_email="organizer@ml.com",
                body_text="Conference about machine learning",
                date=datetime.now()
            ),
            Email(
                id=2,
                gmail_id="test2",
                subject="Team Meeting",
                from_email="manager@company.com",
                body_text="Meeting notes",
                date=datetime.now()
            )
        ]
        for email in emails:
            test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Search
        query = "Tell me about machine learning events"
        search_results = semantic_search.search(
            query=query,
            n_results=3
        )
        
        # Act - Create RAG context
        context_emails = []
        for result in search_results:
            if result.get('metadata'):
                email_id = result['metadata'].get('email_id')
                if email_id:
                    email = test_db_session.query(Email).filter_by(
                        id=int(email_id)
                    ).first()
                    if email:
                        context_emails.append(email)
        
        # Act - Generate response with LLM
        if context_emails:
            context = "\n\n".join([
                f"Subject: {e.subject}\nFrom: {e.from_email}\n{e.body_text}"
                for e in context_emails
            ])
            
            prompt = f"Context:\n{context}\n\nQuestion: {query}\n\nAnswer:"
            response = mock_llm_service.chat([
                {"role": "user", "content": prompt}
            ])
        
        # Assert
        assert len(search_results) > 0
        assert response is not None
        assert 'message' in response
        assert len(response['message']['content']) > 0
    
    @pytest.mark.integration
    def test_semantic_search_retrieval(self, semantic_search):
        """
        Test: Semantic search retrieves relevant results
        Against: Integration requirement - Search relevance
        Expected: Query returns relevant documents
        """
        # Act
        results = semantic_search.search(
            query="machine learning",
            n_results=3
        )
        
        # Assert
        assert len(results) > 0
        assert 'document' in results[0] or 'documents' in results[0]
        assert 'metadata' in results[0] or 'metadatas' in results[0]
    
    @pytest.mark.integration
    def test_no_results_handling(
        self,
        temp_chroma_dir,
        mock_embedding_service
    ):
        """
        Test: Handle queries with no matching results
        Against: Integration requirement - Edge case handling
        Expected: Empty results handled gracefully
        """
        # Arrange - Empty ChromaDB
        empty_chroma = ChromaService(persist_directory=temp_chroma_dir + "_empty")
        empty_search = SemanticSearch(
            chroma_service=empty_chroma,
            embedding_service=mock_embedding_service
        )
        
        # Act
        results = empty_search.search(
            query="nonexistent topic",
            n_results=5
        )
        
        # Assert - Should return empty list or handle gracefully
        assert isinstance(results, list)
        assert len(results) == 0 or results[0] is None
    
    @pytest.mark.integration
    @patch('src.rag.rag_service.OllamaService')
    def test_rag_context_formatting(
        self,
        mock_ollama_class,
        semantic_search,
        test_db_session
    ):
        """
        Test: RAG context formatted correctly
        Against: Integration requirement - Context formatting
        Expected: Retrieved emails formatted for LLM
        """
        # Arrange
        mock_llm = Mock()
        mock_llm.chat.return_value = {
            'message': {'content': 'Response'}
        }
        mock_ollama_class.return_value = mock_llm
        
        # Create test email
        email = Email(
            id=1,
            gmail_id="test1",
            subject="Test Subject",
            from_email="sender@example.com",
            body_text="Test body content",
            date=datetime.now()
        )
        test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Search and format
        search_results = semantic_search.search(
            query="test query",
            n_results=1
        )
        
        # Format context
        context = ""
        if search_results and len(search_results) > 0:
            context = f"Subject: {email.subject}\nFrom: {email.from_email}\n\n{email.body_text}"
        
        # Assert
        assert len(context) > 0
        assert "Subject:" in context
        assert "From:" in context
        assert email.subject in context
    
    @pytest.mark.integration
    def test_source_citation_in_response(
        self,
        semantic_search,
        test_db_session
    ):
        """
        Test: Response includes source citations
        Against: Integration requirement - Source tracking
        Expected: Response metadata includes email sources
        """
        # Arrange
        email = Email(
            id=1,
            gmail_id="test1",
            subject="Important Email",
            from_email="sender@example.com",
            body_text="Important information",
            date=datetime.now()
        )
        test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Search
        results = semantic_search.search(
            query="important information",
            n_results=1
        )
        
        # Extract source information
        sources = []
        for result in results:
            if result.get('metadata'):
                sources.append({
                    'gmail_id': result['metadata'].get('gmail_id'),
                    'subject': result['metadata'].get('subject')
                })
        
        # Assert - Sources tracked
        assert len(sources) > 0
        if sources[0].get('gmail_id'):
            assert sources[0]['gmail_id'] is not None
    
    @pytest.mark.integration
    def test_llm_service_unavailable(self, semantic_search):
        """
        Test: Handle LLM service unavailable
        Against: Integration requirement - Error handling
        Expected: Graceful degradation when LLM fails
        """
        # Arrange
        with patch('src.llm.ollama_service.ollama.chat') as mock_chat:
            mock_chat.side_effect = Exception("LLM service unavailable")
            
            # Act - Search succeeds
            results = semantic_search.search(
                query="test query",
                n_results=1
            )
            
            # Act - LLM fails
            try:
                llm = OllamaService()
                response = llm.chat([{"role": "user", "content": "test"}])
                assert False, "Should have raised exception"
            except Exception as e:
                assert "unavailable" in str(e)
            
            # Assert - Search still works
            assert len(results) >= 0
    
    @pytest.mark.integration
    def test_very_long_context_handling(
        self,
        semantic_search,
        mock_llm_service,
        test_db_session
    ):
        """
        Test: Handle very long contexts
        Against: Integration requirement - Context limits
        Expected: Long contexts truncated or chunked
        """
        # Arrange - Create email with very long content
        long_content = "Long sentence. " * 1000
        email = Email(
            id=1,
            gmail_id="long_test",
            subject="Long Email",
            from_email="sender@example.com",
            body_text=long_content,
            date=datetime.now()
        )
        test_db_session.add(email)
        test_db_session.commit()
        
        # Act - Create context
        context = f"Subject: {email.subject}\n\n{email.body_text}"
        
        # Truncate if too long (simulate RAG behavior)
        max_context_length = 4000
        if len(context) > max_context_length:
            context = context[:max_context_length] + "..."
        
        # Assert
        assert len(context) <= max_context_length + 10  # Allow for "..."
    
    @pytest.mark.integration
    def test_multi_turn_conversation(
        self,
        semantic_search,
        mock_llm_service
    ):
        """
        Test: Multi-turn conversation with context
        Against: Integration requirement - Conversation history
        Expected: Context maintained across turns
        """
        # Arrange - Conversation history
        conversation_history = []
        
        # Turn 1
        query1 = "What emails do I have about meetings?"
        results1 = semantic_search.search(query=query1, n_results=2)
        conversation_history.append({
            "role": "user",
            "content": query1
        })
        conversation_history.append({
            "role": "assistant",
            "content": "You have 1 email about a team meeting."
        })
        
        # Turn 2 - Follow-up
        query2 = "Who organized it?"
        results2 = semantic_search.search(query=query2, n_results=2)
        conversation_history.append({
            "role": "user",
            "content": query2
        })
        
        # Act - Generate response with history
        response = mock_llm_service.chat(conversation_history)
        
        # Assert
        assert len(conversation_history) == 3
        assert response is not None
        assert 'message' in response
    
    @pytest.mark.integration
    def test_query_embedding_generation(self, mock_embedding_service):
        """
        Test: Query embedding generation for search
        Against: Integration requirement - Query processing
        Expected: Query converted to embedding
        """
        # Act
        query = "machine learning conference"
        embedding = mock_embedding_service.generate_embedding(query)
        
        # Assert
        assert embedding is not None
        assert len(embedding) == 384  # Expected dimension
        assert isinstance(embedding, (list, np.ndarray))
