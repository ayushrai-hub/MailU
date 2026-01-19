"""
Unit Tests: Privacy Service Module

Tests against: Privacy/GDPR Compliance Requirements
Coverage Target: >90%

This test suite implements comprehensive testing of data deletion
and privacy features for GDPR compliance.
"""

import pytest
import json
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

from src.services.privacy_service import PrivacyService
from src.models.email_models import Email, Attachment, Thread, Category, SearchHistory, SavedSearch


class TestPrivacyServiceInit:
    """Test suite for PrivacyService initialization"""
    
    def test_init_success(self):
        """
        Test: __init__ - Successful initialization
        Against: Requirement - Service initialization
        Expected: Creates service with all parameters
        """
        # Act
        service = PrivacyService(
            database_url="sqlite:///./test.db",
            chroma_persist_dir="test_chroma",
            attachments_dir="test_attachments"
        )
        
        # Assert
        assert service.database_url == "sqlite:///./test.db"
        assert service.chroma_persist_dir == Path("test_chroma")
        assert service.attachments_dir == Path("test_attachments")
        assert service.engine is not None
    
    def test_init_default_parameters(self):
        """
        Test: __init__ - Default parameters
        Against: Requirement - Default paths
        Expected: Uses default paths
        """
        # Act
        service = PrivacyService()
        
        # Assert
        assert "mailu.db" in service.database_url
        assert service.chroma_persist_dir == Path("data/chroma_data")
        assert service.attachments_dir == Path("data/attachments")


class TestDeleteAllData:
    """Test suite for delete_all_data method"""
    
    @patch('src.services.privacy_service.ChromaService')
    def test_delete_all_data_success(self, mock_chroma_service, test_db_session):
        """
        Test: delete_all_data - Successful deletion
        Against: Requirement - Delete all user data
        Expected: Returns deletion counts for all data types
        """
        # Arrange
        with tempfile.TemporaryDirectory() as tmp_dir:
            service = PrivacyService(
                database_url="sqlite:///./test_mailu.db",
                chroma_persist_dir=tmp_dir,
                attachments_dir=tmp_dir
            )
            
            # Mock ChromaDB
            mock_chroma = Mock()
            mock_chroma.get_collection_count.return_value = 10
            mock_chroma.reset_collection.return_value = None
            mock_chroma_service.return_value = mock_chroma
            
            # Add test data
            session = service.SessionLocal()
            email = Email(
                gmail_id="test1",
                thread_id="thread1",
                from_email="test@example.com",
                date=datetime.now(),
                gmail_link="https://test.com"
            )
            session.add(email)
            session.commit()
            session.close()
            
            # Act
            result = service.delete_all_data(
                include_attachments=False,
                include_vectors=True
            )
            
            # Assert
            assert "emails" in result
            assert "threads" in result
            assert "vectors" in result
            assert result["emails"] == 1
    
    @patch('src.services.privacy_service.ChromaService')
    def test_delete_all_data_with_attachments(self, mock_chroma_service, test_db_session):
        """
        Test: delete_all_data - Deletes attachment files
        Against: Requirement - Delete attachment files from disk
        Expected: Deletes files from attachments directory
        """
        # Arrange
        with tempfile.TemporaryDirectory() as tmp_dir:
            attachments_dir = Path(tmp_dir) / "attachments"
            attachments_dir.mkdir()
            
            # Create test attachment files
            test_file1 = attachments_dir / "test1.pdf"
            test_file2 = attachments_dir / "test2.jpg"
            test_file1.write_text("test content 1")
            test_file2.write_text("test content 2")
            
            service = PrivacyService(
                database_url="sqlite:///./test_mailu.db",
                chroma_persist_dir=tmp_dir,
                attachments_dir=str(attachments_dir)
            )
            
            # Mock ChromaDB
            mock_chroma = Mock()
            mock_chroma.get_collection_count.return_value = 0
            mock_chroma.reset_collection.return_value = None
            mock_chroma_service.return_value = mock_chroma
            
            # Act
            result = service.delete_all_data(
                include_attachments=True,
                include_vectors=False
            )
            
            # Assert
            assert result["attachment_files"] == 2
            assert not test_file1.exists()
            assert not test_file2.exists()
    
    @patch('src.services.privacy_service.ChromaService')
    def test_delete_all_data_keeps_categories(self, mock_chroma_service, test_db_session):
        """
        Test: delete_all_data - Keeps categories, resets counts
        Against: Requirement - Preserve system categories
        Expected: Categories remain but email counts reset
        """
        # Arrange
        service = PrivacyService(database_url="sqlite:///./test_mailu.db")
        
        # Add test category
        session = service.SessionLocal()
        category = Category(name="test_category", email_count=100)
        session.add(category)
        session.commit()
        category_id = category.id
        session.close()
        
        # Mock ChromaDB
        mock_chroma = Mock()
        mock_chroma.get_collection_count.return_value = 0
        mock_chroma.reset_collection.return_value = None
        mock_chroma_service.return_value = mock_chroma
        
        # Act
        result = service.delete_all_data(
            include_attachments=False,
            include_vectors=False
        )
        
        # Assert
        session = service.SessionLocal()
        category = session.query(Category).filter_by(id=category_id).first()
        assert category is not None
        assert category.email_count == 0
        session.close()
    
    @patch('src.services.privacy_service.ChromaService')
    def test_delete_all_data_cascades_attachments(self, mock_chroma_service, test_db_session):
        """
        Test: delete_all_data - Cascades to delete attachments
        Against: Requirement - Foreign key cascade deletion
        Expected: Attachments deleted when email deleted
        """
        # Arrange
        service = PrivacyService(database_url="sqlite:///./test_mailu.db")
        
        # Add test data with attachments
        session = service.SessionLocal()
        email = Email(
            gmail_id="test1",
            thread_id="thread1",
            from_email="test@example.com",
            date=datetime.now(),
            gmail_link="https://test.com"
        )
        session.add(email)
        session.commit()
        
        attachment = Attachment(
            email_id=email.id,
            filename="test.pdf",
            size=1024,
            mime_type="application/pdf",
            gmail_attachment_id="att123"
        )
        session.add(attachment)
        session.commit()
        session.close()
        
        # Mock ChromaDB
        mock_chroma = Mock()
        mock_chroma.get_collection_count.return_value = 0
        mock_chroma.reset_collection.return_value = None
        mock_chroma_service.return_value = mock_chroma
        
        # Act
        result = service.delete_all_data(
            include_attachments=False,
            include_vectors=False
        )
        
        # Assert
        session = service.SessionLocal()
        attachments = session.query(Attachment).all()
        assert len(attachments) == 0
        session.close()
    
    @patch('src.services.privacy_service.ChromaService')
    def test_delete_all_data_error_handling(self, mock_chroma_service, test_db_session):
        """
        Test: delete_all_data - Database error handling
        Against: Error handling requirement
        Expected: Rolls back transaction on error
        """
        # Arrange
        service = PrivacyService(database_url="sqlite:///./test_mailu.db")
        
        # Mock ChromaDB to raise error
        mock_chroma = Mock()
        mock_chroma.get_collection_count.side_effect = Exception("ChromaDB error")
        mock_chroma_service.return_value = mock_chroma
        
        # Act
        result = service.delete_all_data(
            include_attachments=False,
            include_vectors=True
        )
        
        # Assert - Should complete database deletion even if ChromaDB fails
        assert "emails" in result
        assert "threads" in result
    
    @patch('src.services.privacy_service.ChromaService')
    def test_delete_all_data_empty_database(self, mock_chroma_service, test_db_session):
        """
        Test: delete_all_data - Empty database
        Against: Edge case - No data to delete
        Expected: Returns zero counts
        """
        # Arrange
        service = PrivacyService(database_url="sqlite:///./test_mailu.db")
        
        # Mock ChromaDB
        mock_chroma = Mock()
        mock_chroma.get_collection_count.return_value = 0
        mock_chroma.reset_collection.return_value = None
        mock_chroma_service.return_value = mock_chroma
        
        # Act
        result = service.delete_all_data()
        
        # Assert
        assert result["emails"] == 0
        assert result["threads"] == 0
        assert result["attachments"] == 0


class TestDeleteUserDataByEmail:
    """Test suite for delete_user_data_by_email method"""
    
    def test_delete_user_data_success(self, test_db_session):
        """
        Test: delete_user_data_by_email - Successful deletion
        Against: Requirement - Delete data for specific user
        Expected: Deletes emails from/to specific address
        """
        # Arrange
        service = PrivacyService(database_url="sqlite:///./test_mailu.db")
        
        # Add test data
        session = service.SessionLocal()
        email1 = Email(
            gmail_id="test1",
            thread_id="thread1",
            from_email="user@example.com",
            date=datetime.now(),
            gmail_link="https://test.com"
        )
        email2 = Email(
            gmail_id="test2",
            thread_id="thread2",
            from_email="other@example.com",
            date=datetime.now(),
            gmail_link="https://test.com"
        )
        session.add(email1)
        session.add(email2)
        session.commit()
        session.close()
        
        # Act
        result = service.delete_user_data_by_email("user@example.com")
        
        # Assert
        assert result["emails"] >= 1
        
        # Verify user email deleted
        session = service.SessionLocal()
        remaining = session.query(Email).filter_by(from_email="user@example.com").all()
        assert len(remaining) == 0
        
        # Verify other email still exists
        other_email = session.query(Email).filter_by(from_email="other@example.com").first()
        assert other_email is not None
        session.close()
    
    def test_delete_user_data_nonexistent_user(self, test_db_session):
        """
        Test: delete_user_data_by_email - User doesn't exist
        Against: Edge case - No data for user
        Expected: Returns zero counts
        """
        # Arrange
        service = PrivacyService(database_url="sqlite:///./test_mailu.db")
        
        # Act
        result = service.delete_user_data_by_email("nonexistent@example.com")
        
        # Assert
        assert result["emails"] == 0
    
    def test_delete_user_data_error_handling(self, test_db_session):
        """
        Test: delete_user_data_by_email - Database error
        Against: Error handling requirement
        Expected: Raises exception and rolls back
        """
        # Arrange
        service = PrivacyService(database_url="sqlite:///./invalid_db.db")
        
        # Act & Assert
        with pytest.raises(Exception):
            service.delete_user_data_by_email("test@example.com")
    
    def test_delete_user_data_with_attachments(self, test_db_session):
        """
        Test: delete_user_data_by_email - Cascades to attachments
        Against: Requirement - Cascade deletion
        Expected: Deletes associated attachments
        """
        # Arrange
        service = PrivacyService(database_url="sqlite:///./test_mailu.db")
        
        # Add test data
        session = service.SessionLocal()
        email = Email(
            gmail_id="test1",
            thread_id="thread1",
            from_email="user@example.com",
            date=datetime.now(),
            gmail_link="https://test.com"
        )
        session.add(email)
        session.commit()
        
        attachment = Attachment(
            email_id=email.id,
            filename="test.pdf",
            size=1024,
            mime_type="application/pdf",
            gmail_attachment_id="att123"
        )
        session.add(attachment)
        session.commit()
        attachment_id = attachment.id
        session.close()
        
        # Act
        result = service.delete_user_data_by_email("user@example.com")
        
        # Assert
        session = service.SessionLocal()
        attachment = session.query(Attachment).filter_by(id=attachment_id).first()
        assert attachment is None
        session.close()


class TestExportUserData:
    """Test suite for export_user_data method"""
    
    def test_export_user_data_success(self, test_db_session):
        """
        Test: export_user_data - Successful export
        Against: Requirement - GDPR data portability
        Expected: Exports all data to JSON file
        """
        # Arrange
        service = PrivacyService(database_url="sqlite:///./test_mailu.db")
        
        # Add test data
        session = service.SessionLocal()
        email = Email(
            gmail_id="test1",
            thread_id="thread1",
            from_email="test@example.com",
            subject="Test Email",
            date=datetime.now(),
            gmail_link="https://test.com"
        )
        session.add(email)
        session.commit()
        session.close()
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as tmp_file:
            output_file = tmp_file.name
        
        try:
            # Act
            result = service.export_user_data(output_file)
            
            # Assert
            assert "emails" in result
            assert "threads" in result
            assert "export_date" in result
            assert len(result["emails"]) >= 1
            
            # Verify file created
            assert Path(output_file).exists()
            
            # Verify file content
            with open(output_file, 'r') as f:
                file_data = json.load(f)
            assert "emails" in file_data
            assert len(file_data["emails"]) >= 1
        finally:
            # Cleanup
            if Path(output_file).exists():
                Path(output_file).unlink()
    
    def test_export_user_data_empty_database(self, test_db_session):
        """
        Test: export_user_data - Empty database
        Against: Edge case - No data to export
        Expected: Exports empty lists
        """
        # Arrange
        service = PrivacyService(database_url="sqlite:///./test_mailu.db")
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as tmp_file:
            output_file = tmp_file.name
        
        try:
            # Act
            result = service.export_user_data(output_file)
            
            # Assert
            assert result["emails"] == []
            assert result["threads"] == []
            assert "export_date" in result
        finally:
            # Cleanup
            if Path(output_file).exists():
                Path(output_file).unlink()
    
    def test_export_user_data_unicode_content(self, test_db_session):
        """
        Test: export_user_data - Unicode characters
        Against: Edge case - Unicode support
        Expected: Properly exports Unicode content
        """
        # Arrange
        service = PrivacyService(database_url="sqlite:///./test_mailu.db")
        
        # Add test data with Unicode
        session = service.SessionLocal()
        email = Email(
            gmail_id="unicode_test",
            thread_id="thread1",
            from_email="test@example.com",
            subject="Test 日本語 Email 🎉",
            body_text="Unicode: 中文, العربية",
            date=datetime.now(),
            gmail_link="https://test.com"
        )
        session.add(email)
        session.commit()
        session.close()
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as tmp_file:
            output_file = tmp_file.name
        
        try:
            # Act
            result = service.export_user_data(output_file)
            
            # Assert
            with open(output_file, 'r', encoding='utf-8') as f:
                file_content = f.read()
            assert "日本語" in file_content
            assert "🎉" in file_content
            assert "中文" in file_content
        finally:
            # Cleanup
            if Path(output_file).exists():
                Path(output_file).unlink()
    
    def test_export_user_data_all_models(self, test_db_session):
        """
        Test: export_user_data - Exports all model types
        Against: Requirement - Complete data export
        Expected: Includes emails, threads, categories, searches
        """
        # Arrange
        service = PrivacyService(database_url="sqlite:///./test_mailu.db")
        
        # Add various data types
        session = service.SessionLocal()
        
        email = Email(
            gmail_id="test1",
            thread_id="thread1",
            from_email="test@example.com",
            date=datetime.now(),
            gmail_link="https://test.com"
        )
        thread = Thread(
            gmail_thread_id="thread1",
            subject="Test Thread",
            participants=["test@example.com"],
            message_count=1,
            last_message_date=datetime.now(),
            first_date=datetime.now()
        )
        search = SearchHistory(query="test search", results_count=5)
        saved_search = SavedSearch(name="My Search", query_params={"test": "value"})
        
        session.add(email)
        session.add(thread)
        session.add(search)
        session.add(saved_search)
        session.commit()
        session.close()
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as tmp_file:
            output_file = tmp_file.name
        
        try:
            # Act
            result = service.export_user_data(output_file)
            
            # Assert
            assert len(result["emails"]) >= 1
            assert len(result["threads"]) >= 1
            assert len(result["search_history"]) >= 1
            assert len(result["saved_searches"]) >= 1
        finally:
            # Cleanup
            if Path(output_file).exists():
                Path(output_file).unlink()
    
    def test_export_user_data_file_write_error(self, test_db_session):
        """
        Test: export_user_data - File write error
        Against: Error handling requirement
        Expected: Raises exception
        """
        # Arrange
        service = PrivacyService(database_url="sqlite:///./test_mailu.db")
        
        # Use invalid path
        invalid_path = "/invalid/path/that/does/not/exist/export.json"
        
        # Act & Assert
        with pytest.raises(Exception):
            service.export_user_data(invalid_path)
