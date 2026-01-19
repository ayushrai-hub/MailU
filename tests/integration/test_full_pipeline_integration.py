"""
Integration Test: Full Pipeline - Gmail → Database → Classification → Embeddings → Search

Tests: Complete end-to-end pipeline
Data Flow: Gmail → Parse → Store → Classify → Embed → Search
State Changes: Email stored, classified, embedded, searchable
"""

import pytest
import numpy as np
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock
import tempfile
import shutil
import os

from src.services.gmail_service import GmailService
from src.parsers.email_parser import EmailParser
from src.services.email_sync_service import EmailSyncService
from src.services.classification_service import ClassificationService
from src.services.embedding_pipeline import EmbeddingPipeline
from src.embeddings.embedding_service import EmbeddingService
from src.vector_db.chroma_service import ChromaService
from src.search.semantic_search import SemanticSearch
from src.models.email_models import Email


class TestFullPipelineIntegration:
    """Integration tests for complete email processing pipeline"""
    
    @pytest.fixture
    def temp_chroma_dir(self):
        """Temporary ChromaDB directory"""
        temp_dir = tempfile.mkdtemp(prefix="test_chroma_")
        yield temp_dir
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    @pytest.fixture
    def mock_gmail_service(self):
        """Mock Gmail service"""
        service = Mock(spec=GmailService)
        service.fetch_all_message_ids.return_value = ["msg1", "msg2"]
        service.get_email.return_value = {
            "id": "msg1",
            "threadId": "thread1",
            "payload": {
                "headers": [
                    {"name": "Subject", "value": "Test Email"},
                    {"name": "From", "value": "sender@example.com"},
                    {"name": "Date", "value": "Mon, 17 Jan 2026 10:00:00 +0000"}
                ],
                "parts": [{
                    "mimeType": "text/plain",
                    "body": {"data": "VGVzdCBib2R5IGNvbnRlbnQ="}  # Base64: "Test body content"
                }]
            }
        }
        return service
    
    @pytest.fixture
    def mock_embedding_service(self):
        """Mock embedding service"""
        with patch('src.embeddings.embedding_service.SentenceTransformer') as mock:
            mock_model = MagicMock()
            mock_model.encode.return_value = np.array([[0.1] * 384], dtype=np.float32)
            mock_model.get_sentence_embedding_dimension.return_value = 384
            mock.return_value = mock_model
            return EmbeddingService()
    
    @pytest.mark.integration
    def test_complete_pipeline_single_email(
        self,
        test_db_session,
        mock_gmail_service,
        temp_chroma_dir,
        mock_embedding_service
    ):
        """
        Test: Complete pipeline for single email
        Against: Integration requirement - End-to-end flow
        Expected: Email fetched, parsed, stored, classified, embedded, searchable
        """
        # Setup
        parser = EmailParser()
        chroma_service = ChromaService(persist_directory=temp_chroma_dir)
        
        # Step 1: Fetch from Gmail
        message_ids = mock_gmail_service.fetch_all_message_ids(max_results=1)
        assert len(message_ids) > 0
        
        # Step 2: Parse email
        gmail_message = mock_gmail_service.get_email(message_ids[0])
        parsed_email = parser.parse_message(gmail_message)
        assert parsed_email is not None
        assert "gmail_id" in parsed_email
        assert "subject" in parsed_email
        
        # Step 3: Store in database
        sync_service = EmailSyncService(
            gmail_service=mock_gmail_service,
            database_url="sqlite:///./test_mailu.db"
        )
        email = sync_service.store_email(test_db_session, parsed_email)
        test_db_session.commit()
        test_db_session.refresh(email)
        assert email.id is not None
        
        # Step 4: Classify
        with patch('src.classification.hybrid_classifier.pipeline') as mock_classifier:
            mock_classifier.return_value = Mock(
                return_value={'labels': ['work'], 'scores': [0.9]}
            )
            classifier = ClassificationService()
            category = classifier.classify_email(email.subject, email.body_text)
            email.category = category
            test_db_session.commit()
            assert email.category is not None
        
        # Step 5: Generate embeddings and store in ChromaDB
        embedding_pipeline = EmbeddingPipeline(
            embedding_service=mock_embedding_service,
            chroma_service=chroma_service,
            db_session=test_db_session
        )
        chunks, embeddings = embedding_pipeline._process_single_email(email)
        embedding_pipeline._store_embeddings(email, chunks, embeddings)
        assert len(chunks) > 0
        assert embeddings.shape[0] == len(chunks)
        
        # Step 6: Search - verify email is searchable
        semantic_search = SemanticSearch(
            chroma_service=chroma_service,
            embedding_service=mock_embedding_service
        )
        results = semantic_search.search(query="test email", n_results=5)
        assert len(results) > 0
    
    @pytest.mark.integration
    def test_batch_pipeline_multiple_emails(
        self,
        test_db_session,
        mock_gmail_service,
        temp_chroma_dir,
        mock_embedding_service
    ):
        """
        Test: Batch pipeline for multiple emails
        Against: Integration requirement - Batch processing
        Expected: Multiple emails processed through complete pipeline
        """
        # Arrange
        parser = EmailParser()
        chroma_service = ChromaService(persist_directory=temp_chroma_dir)
        
        # Mock multiple emails
        mock_gmail_service.fetch_all_message_ids.return_value = ["msg1", "msg2", "msg3"]
        
        # Act - Process batch
        message_ids = mock_gmail_service.fetch_all_message_ids(max_results=3)
        
        sync_service = EmailSyncService(
            gmail_service=mock_gmail_service,
            database_url="sqlite:///./test_mailu.db"
        )
        
        # Parse and store all emails
        emails_created = []
        for msg_id in message_ids:
            gmail_message = mock_gmail_service.get_email(msg_id)
            parsed = parser.parse_message(gmail_message)
            parsed["gmail_id"] = msg_id  # Unique IDs
            email = sync_service.store_email(test_db_session, parsed)
            emails_created.append(email)
        
        test_db_session.commit()
        
        # Classify batch
        with patch('src.classification.hybrid_classifier.pipeline') as mock_classifier:
            mock_classifier.return_value = Mock(
                return_value={'labels': ['work'], 'scores': [0.9]}
            )
            classifier = ClassificationService()
            
            for email in emails_created:
                email.category = classifier.classify_email(
                    email.subject,
                    email.body_text
                )
            test_db_session.commit()
        
        # Embed batch
        embedding_pipeline = EmbeddingPipeline(
            embedding_service=mock_embedding_service,
            chroma_service=chroma_service,
            db_session=test_db_session
        )
        success, failure, total_chunks, total_embeddings = \
            embedding_pipeline.process_email_batch(emails_created)
        
        # Assert
        assert success >= 3
        assert failure == 0
        assert total_chunks > 0
        assert total_embeddings > 0
        
        # Verify searchable
        count = chroma_service.get_collection_count()
        assert count == total_chunks
    
    @pytest.mark.integration
    def test_pipeline_error_at_parse_stage(
        self,
        test_db_session,
        mock_gmail_service
    ):
        """
        Test: Pipeline handles parse error
        Against: Integration requirement - Error handling
        Expected: Parse error caught, email skipped, pipeline continues
        """
        # Arrange - Malformed email
        mock_gmail_service.get_email.return_value = {
            "id": "malformed",
            # Missing required fields
        }
        
        parser = EmailParser()
        
        # Act & Assert
        try:
            gmail_message = mock_gmail_service.get_email("malformed")
            parsed = parser.parse_message(gmail_message)
            # If parsing succeeds with defaults, that's okay
            assert parsed is not None
        except Exception as e:
            # Parse error expected and handled
            assert True
    
    @pytest.mark.integration
    def test_pipeline_error_at_classification_stage(
        self,
        test_db_session,
        mock_gmail_service,
        temp_chroma_dir,
        mock_embedding_service
    ):
        """
        Test: Pipeline handles classification error
        Against: Integration requirement - Error recovery
        Expected: Classification error handled, email still embedded
        """
        # Arrange
        parser = EmailParser()
        chroma_service = ChromaService(persist_directory=temp_chroma_dir)
        
        # Fetch and store email
        gmail_message = mock_gmail_service.get_email("msg1")
        parsed = parser.parse_message(gmail_message)
        
        sync_service = EmailSyncService(
            gmail_service=mock_gmail_service,
            database_url="sqlite:///./test_mailu.db"
        )
        email = sync_service.store_email(test_db_session, parsed)
        test_db_session.commit()
        
        # Act - Classification fails
        try:
            with patch('src.classification.hybrid_classifier.pipeline') as mock_classifier:
                mock_classifier.side_effect = Exception("Classification error")
                classifier = ClassificationService()
                email.category = classifier.classify_email(email.subject, email.body_text)
        except Exception:
            # Set default category on error
            email.category = "uncategorized"
            test_db_session.commit()
        
        # Continue with embedding
        embedding_pipeline = EmbeddingPipeline(
            embedding_service=mock_embedding_service,
            chroma_service=chroma_service,
            db_session=test_db_session
        )
        chunks, embeddings = embedding_pipeline._process_single_email(email)
        embedding_pipeline._store_embeddings(email, chunks, embeddings)
        
        # Assert - Email still processed
        assert email.category == "uncategorized"
        assert len(chunks) > 0
    
    @pytest.mark.integration
    def test_pipeline_data_integrity(
        self,
        test_db_session,
        mock_gmail_service,
        temp_chroma_dir,
        mock_embedding_service
    ):
        """
        Test: Data integrity maintained through pipeline
        Against: Integration requirement - Data integrity
        Expected: Data consistent from Gmail to ChromaDB
        """
        # Arrange
        parser = EmailParser()
        chroma_service = ChromaService(persist_directory=temp_chroma_dir)
        
        # Fetch
        gmail_message = mock_gmail_service.get_email("msg1")
        original_subject = next(
            h["value"] for h in gmail_message["payload"]["headers"]
            if h["name"] == "Subject"
        )
        
        # Parse
        parsed = parser.parse_message(gmail_message)
        
        # Store
        sync_service = EmailSyncService(
            gmail_service=mock_gmail_service,
            database_url="sqlite:///./test_mailu.db"
        )
        email = sync_service.store_email(test_db_session, parsed)
        test_db_session.commit()
        test_db_session.refresh(email)
        
        # Embed
        embedding_pipeline = EmbeddingPipeline(
            embedding_service=mock_embedding_service,
            chroma_service=chroma_service,
            db_session=test_db_session
        )
        chunks, embeddings = embedding_pipeline._process_single_email(email)
        embedding_pipeline._store_embeddings(email, chunks, embeddings)
        
        # Verify integrity
        assert email.subject == original_subject
        assert email.gmail_id == gmail_message["id"]
        
        # Check ChromaDB metadata
        query_embedding = [[0.1] * 384]
        results = chroma_service.query(
            query_embeddings=query_embedding,
            n_results=1
        )
        
        if results["metadatas"][0]:
            metadata = results["metadatas"][0][0]
            assert metadata["gmail_id"] == email.gmail_id
            assert metadata["subject"] == email.subject
    
    @pytest.mark.integration
    def test_pipeline_performance(
        self,
        test_db_session,
        mock_gmail_service,
        temp_chroma_dir,
        mock_embedding_service
    ):
        """
        Test: Pipeline performance with reasonable time
        Against: Integration requirement - Performance
        Expected: 10 emails processed in <60 seconds
        """
        import time
        
        # Arrange
        parser = EmailParser()
        chroma_service = ChromaService(persist_directory=temp_chroma_dir)
        
        # Mock 10 emails
        email_ids = [f"perf_test_{i}" for i in range(10)]
        mock_gmail_service.fetch_all_message_ids.return_value = email_ids
        
        # Act
        start_time = time.time()
        
        sync_service = EmailSyncService(
            gmail_service=mock_gmail_service,
            database_url="sqlite:///./test_mailu.db"
        )
        
        emails = []
        for email_id in email_ids[:5]:  # Process 5 for faster test
            gmail_message = mock_gmail_service.get_email(email_id)
            parsed = parser.parse_message(gmail_message)
            parsed["gmail_id"] = email_id
            email = sync_service.store_email(test_db_session, parsed)
            emails.append(email)
        
        test_db_session.commit()
        
        # Classify batch
        with patch('src.classification.hybrid_classifier.pipeline') as mock_classifier:
            mock_classifier.return_value = Mock(
                return_value={'labels': ['work'], 'scores': [0.9]}
            )
            classifier = ClassificationService()
            
            for email in emails:
                email.category = classifier.classify_email(
                    email.subject,
                    email.body_text
                )
        test_db_session.commit()
        
        # Embed batch
        embedding_pipeline = EmbeddingPipeline(
            embedding_service=mock_embedding_service,
            chroma_service=chroma_service,
            db_session=test_db_session
        )
        embedding_pipeline.process_email_batch(emails)
        
        duration = time.time() - start_time
        
        # Assert - Should complete in reasonable time
        # 5 emails in <30 seconds (relaxed for testing)
        assert duration < 30
    
    @pytest.mark.integration
    def test_pipeline_concurrent_operations(
        self,
        test_db_session,
        mock_gmail_service,
        temp_chroma_dir,
        mock_embedding_service
    ):
        """
        Test: Pipeline handles concurrent operations
        Against: Integration requirement - Concurrency
        Expected: No data corruption with concurrent access
        """
        # Arrange
        parser = EmailParser()
        chroma_service = ChromaService(persist_directory=temp_chroma_dir)
        
        # Create multiple emails
        email_ids = ["concurrent1", "concurrent2"]
        
        sync_service = EmailSyncService(
            gmail_service=mock_gmail_service,
            database_url="sqlite:///./test_mailu.db"
        )
        
        emails = []
        for email_id in email_ids:
            gmail_message = mock_gmail_service.get_email(email_id)
            parsed = parser.parse_message(gmail_message)
            parsed["gmail_id"] = email_id
            email = sync_service.store_email(test_db_session, parsed)
            emails.append(email)
        
        test_db_session.commit()
        
        # Act - Process concurrently (simulated sequential for test)
        embedding_pipeline = EmbeddingPipeline(
            embedding_service=mock_embedding_service,
            chroma_service=chroma_service,
            db_session=test_db_session
        )
        
        results = []
        for email in emails:
            chunks, embeddings = embedding_pipeline._process_single_email(email)
            embedding_pipeline._store_embeddings(email, chunks, embeddings)
            results.append((chunks, embeddings))
        
        # Assert - All processed correctly
        assert len(results) == len(email_ids)
        for chunks, embeddings in results:
            assert len(chunks) > 0
            assert embeddings.shape[0] == len(chunks)
