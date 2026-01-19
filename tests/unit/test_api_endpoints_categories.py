"""
Comprehensive test suite for src/api/endpoints/categories.py.

Tests all category API endpoints with error handling, input validation, and edge cases.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from fastapi import HTTPException
from sqlalchemy.orm import Session

from src.api.endpoints.categories import router
from src.models.email_models import Category
from src.api.schemas.requests import CategoryCreate, CategoryUpdate
from src.api.schemas.responses import CategoryResponse


class TestListCategories:
    """Test suite for list_categories endpoint."""
    
    @pytest.fixture
    def mock_db_session(self):
        """Create mock database session."""
        return Mock(spec=Session)
    
    @pytest.fixture
    def mock_user(self):
        """Create mock user credentials."""
        return Mock()
    
    @pytest.fixture
    def sample_categories(self):
        """Create sample category data."""
        return [
            Category(
                id=1,
                name="academic",
                keywords=["university", "course"],
                sender_domains=["edu"],
                patterns=[],
                color="#FF5733",
                icon="book",
                email_count=50,
                created_at=None
            ),
            Category(
                id=2,
                name="work",
                keywords=["meeting", "project"],
                sender_domains=["company.com"],
                patterns=[],
                color="#33FF57",
                icon="briefcase",
                email_count=100,
                created_at=None
            )
        ]
    
    @pytest.mark.asyncio
    async def test_list_categories_success(self, mock_db_session, mock_user, sample_categories):
        """Test successful category listing."""
        mock_db_session.query.return_value.all.return_value = sample_categories
        
        from src.api.endpoints.categories import list_categories
        
        with patch('src.api.endpoints.categories.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.categories.get_current_user', return_value=mock_user):
                result = await list_categories(
                    db=mock_db_session,
                    current_user=mock_user
                )
        
        assert isinstance(result, list)
        assert len(result) == 2
        assert all(isinstance(cat, CategoryResponse) for cat in result)
    
    @pytest.mark.asyncio
    async def test_list_categories_empty(self, mock_db_session, mock_user):
        """Test listing categories when none exist."""
        mock_db_session.query.return_value.all.return_value = []
        
        from src.api.endpoints.categories import list_categories
        
        with patch('src.api.endpoints.categories.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.categories.get_current_user', return_value=mock_user):
                result = await list_categories(
                    db=mock_db_session,
                    current_user=mock_user
                )
        
        assert isinstance(result, list)
        assert len(result) == 0
    
    @pytest.mark.asyncio
    async def test_list_categories_database_error(self, mock_db_session, mock_user):
        """Test list_categories handles database errors."""
        mock_db_session.query.side_effect = Exception("Database error")
        
        from src.api.endpoints.categories import list_categories
        
        with patch('src.api.endpoints.categories.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.categories.get_current_user', return_value=mock_user):
                with pytest.raises(HTTPException) as exc_info:
                    await list_categories(
                        db=mock_db_session,
                        current_user=mock_user
                    )
                assert exc_info.value.status_code == 500


class TestCreateCategory:
    """Test suite for create_category endpoint."""
    
    @pytest.fixture
    def mock_db_session(self):
        """Create mock database session."""
        return Mock(spec=Session)
    
    @pytest.fixture
    def mock_user(self):
        """Create mock user credentials."""
        return Mock()
    
    @pytest.fixture
    def category_create_data(self):
        """Create sample category create data."""
        return CategoryCreate(
            name="test_category",
            keywords=["test", "keyword"],
            sender_domains=["test.com"],
            patterns=[],
            color="#FF5733",
            icon="test"
        )
    
    @pytest.mark.asyncio
    async def test_create_category_success(self, mock_db_session, mock_user, category_create_data):
        """Test successful category creation."""
        mock_db_session.query.return_value.filter.return_value.first.return_value = None
        mock_db_session.add = Mock()
        mock_db_session.commit = Mock()
        mock_db_session.refresh = Mock()
        
        # Mock the created category
        created_category = Category(
            id=1,
            name=category_create_data.name,
            keywords=category_create_data.keywords,
            sender_domains=category_create_data.sender_domains,
            patterns=category_create_data.patterns,
            color=category_create_data.color,
            icon=category_create_data.icon,
            email_count=0
        )
        mock_db_session.refresh.side_effect = lambda obj: setattr(obj, 'id', 1)
        
        from src.api.endpoints.categories import create_category
        
        with patch('src.api.endpoints.categories.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.categories.get_current_user', return_value=mock_user):
                with patch('src.api.endpoints.categories.Category', return_value=created_category):
                    result = await create_category(
                        category_data=category_create_data,
                        db=mock_db_session,
                        current_user=mock_user
                    )
        
        assert isinstance(result, CategoryResponse)
        mock_db_session.add.assert_called_once()
        mock_db_session.commit.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_category_already_exists(self, mock_db_session, mock_user, category_create_data):
        """Test create_category when category already exists."""
        existing_category = Category(id=1, name=category_create_data.name)
        mock_db_session.query.return_value.filter.return_value.first.return_value = existing_category
        
        from src.api.endpoints.categories import create_category
        
        with patch('src.api.endpoints.categories.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.categories.get_current_user', return_value=mock_user):
                with pytest.raises(HTTPException) as exc_info:
                    await create_category(
                        category_data=category_create_data,
                        db=mock_db_session,
                        current_user=mock_user
                    )
                assert exc_info.value.status_code == 400
                assert "already exists" in str(exc_info.value.detail)


class TestGetCategory:
    """Test suite for get_category endpoint."""
    
    @pytest.fixture
    def mock_db_session(self):
        """Create mock database session."""
        return Mock(spec=Session)
    
    @pytest.fixture
    def mock_user(self):
        """Create mock user credentials."""
        return Mock()
    
    @pytest.mark.asyncio
    async def test_get_category_success(self, mock_db_session, mock_user):
        """Test successful category retrieval."""
        category = Category(
            id=1,
            name="test",
            keywords=[],
            sender_domains=[],
            patterns=[],
            color="#FF5733",
            icon="test",
            email_count=0
        )
        mock_db_session.query.return_value.filter.return_value.first.return_value = category
        
        from src.api.endpoints.categories import get_category
        
        with patch('src.api.endpoints.categories.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.categories.get_current_user', return_value=mock_user):
                result = await get_category(
                    category_id=1,
                    db=mock_db_session,
                    current_user=mock_user
                )
        
        assert isinstance(result, CategoryResponse)
    
    @pytest.mark.asyncio
    async def test_get_category_not_found(self, mock_db_session, mock_user):
        """Test get_category when category doesn't exist."""
        mock_db_session.query.return_value.filter.return_value.first.return_value = None
        
        from src.api.endpoints.categories import get_category
        
        with patch('src.api.endpoints.categories.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.categories.get_current_user', return_value=mock_user):
                with pytest.raises(HTTPException) as exc_info:
                    await get_category(
                        category_id=999,
                        db=mock_db_session,
                        current_user=mock_user
                    )
                assert exc_info.value.status_code == 404


class TestUpdateCategory:
    """Test suite for update_category endpoint."""
    
    @pytest.fixture
    def mock_db_session(self):
        """Create mock database session."""
        return Mock(spec=Session)
    
    @pytest.fixture
    def mock_user(self):
        """Create mock user credentials."""
        return Mock()
    
    @pytest.mark.asyncio
    async def test_update_category_success(self, mock_db_session, mock_user):
        """Test successful category update."""
        category = Category(
            id=1,
            name="test",
            keywords=[],
            sender_domains=[],
            patterns=[],
            color="#FF5733",
            icon="test",
            email_count=0
        )
        mock_db_session.query.return_value.filter.return_value.first.return_value = category
        mock_db_session.commit = Mock()
        
        update_data = CategoryUpdate(
            name="updated_test",
            keywords=["new"],
            color="#00FF00"
        )
        
        from src.api.endpoints.categories import update_category
        
        with patch('src.api.endpoints.categories.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.categories.get_current_user', return_value=mock_user):
                result = await update_category(
                    category_id=1,
                    category_data=update_data,
                    db=mock_db_session,
                    current_user=mock_user
                )
        
        assert isinstance(result, CategoryResponse)
        mock_db_session.commit.assert_called_once()


class TestDeleteCategory:
    """Test suite for delete_category endpoint."""
    
    @pytest.fixture
    def mock_db_session(self):
        """Create mock database session."""
        return Mock(spec=Session)
    
    @pytest.fixture
    def mock_user(self):
        """Create mock user credentials."""
        return Mock()
    
    @pytest.mark.asyncio
    async def test_delete_category_success(self, mock_db_session, mock_user):
        """Test successful category deletion."""
        category = Category(id=1, name="test")
        mock_db_session.query.return_value.filter.return_value.first.return_value = category
        mock_db_session.delete = Mock()
        mock_db_session.commit = Mock()
        
        from src.api.endpoints.categories import delete_category
        
        with patch('src.api.endpoints.categories.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.categories.get_current_user', return_value=mock_user):
                result = await delete_category(
                    category_id=1,
                    db=mock_db_session,
                    current_user=mock_user
                )
        
        assert result["message"] == "Category deleted successfully"
        mock_db_session.delete.assert_called_once()
        mock_db_session.commit.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_delete_category_not_found(self, mock_db_session, mock_user):
        """Test delete_category when category doesn't exist."""
        mock_db_session.query.return_value.filter.return_value.first.return_value = None
        
        from src.api.endpoints.categories import delete_category
        
        with patch('src.api.endpoints.categories.get_db_session', return_value=mock_db_session):
            with patch('src.api.endpoints.categories.get_current_user', return_value=mock_user):
                with pytest.raises(HTTPException) as exc_info:
                    await delete_category(
                        category_id=999,
                        db=mock_db_session,
                        current_user=mock_user
                    )
                assert exc_info.value.status_code == 404
