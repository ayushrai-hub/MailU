"""
Category management API endpoints.
"""

import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.api.dependencies import get_current_user, get_db_session
from src.api.schemas.requests import CategoryCreate, CategoryUpdate
from src.api.schemas.responses import CategoryResponse
from src.api.exceptions import NotFoundError
from src.models.email_models import Category
from google.oauth2.credentials import Credentials

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/categories", tags=["categories"])


@router.get("", response_model=List[CategoryResponse])
async def list_categories(
    db: Session = Depends(get_db_session),
    current_user: Credentials = Depends(get_current_user)
) -> List[CategoryResponse]:
    """
    List all categories.
    
    Returns list of all categories with their rules and metadata.
    """
    try:
        categories = db.query(Category).all()
        return [
            CategoryResponse.model_validate({
                "id": cat.id,
                "name": cat.name,
                "keywords": cat.keywords or [],
                "sender_domains": cat.sender_domains or [],
                "patterns": cat.patterns or [],
                "color": cat.color,
                "icon": cat.icon,
                "email_count": cat.email_count,
                "created_at": cat.created_at
            })
            for cat in categories
        ]
    except Exception as e:
        logger.error(f"Error listing categories: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to list categories: {str(e)}")


@router.post("", response_model=CategoryResponse, status_code=201)
async def create_category(
    category_data: CategoryCreate,
    db: Session = Depends(get_db_session),
    current_user: Credentials = Depends(get_current_user)
) -> CategoryResponse:
    """
    Create a new category.
    
    - **name**: Category name (required, unique)
    - **keywords**: List of keywords for categorization
    - **sender_domains**: List of sender domain patterns
    - **patterns**: List of regex patterns
    - **color**: Hex color code
    - **icon**: Icon name
    
    Returns created category.
    """
    try:
        # Check if category already exists
        existing = db.query(Category).filter(Category.name == category_data.name).first()
        if existing:
            raise HTTPException(status_code=400, detail=f"Category '{category_data.name}' already exists")
        
        # Create new category
        category = Category(
            name=category_data.name,
            keywords=category_data.keywords,
            sender_domains=category_data.sender_domains,
            patterns=category_data.patterns,
            color=category_data.color,
            icon=category_data.icon,
            email_count=0
        )
        
        db.add(category)
        db.commit()
        db.refresh(category)
        
        return CategoryResponse.model_validate({
            "id": category.id,
            "name": category.name,
            "keywords": category.keywords or [],
            "sender_domains": category.sender_domains or [],
            "patterns": category.patterns or [],
            "color": category.color,
            "icon": category.icon,
            "email_count": category.email_count,
            "created_at": category.created_at
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating category: {e}", exc_info=True)
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create category: {str(e)}")


@router.put("/{category_id}", response_model=CategoryResponse)
async def update_category(
    category_id: int,
    category_data: CategoryUpdate,
    db: Session = Depends(get_db_session),
    current_user: Credentials = Depends(get_current_user)
) -> CategoryResponse:
    """
    Update a category.
    
    - **category_id**: Category database ID
    - **category_data**: Updated category data (all fields optional)
    
    Returns updated category.
    """
    try:
        category = db.query(Category).filter(Category.id == category_id).first()
        
        if not category:
            raise NotFoundError("Category", str(category_id))
        
        # Update fields
        if category_data.name is not None:
            # Check if new name conflicts with existing category
            existing = db.query(Category).filter(
                Category.name == category_data.name,
                Category.id != category_id
            ).first()
            if existing:
                raise HTTPException(status_code=400, detail=f"Category '{category_data.name}' already exists")
            category.name = category_data.name
        
        if category_data.keywords is not None:
            category.keywords = category_data.keywords
        
        if category_data.sender_domains is not None:
            category.sender_domains = category_data.sender_domains
        
        if category_data.patterns is not None:
            category.patterns = category_data.patterns
        
        if category_data.color is not None:
            category.color = category_data.color
        
        if category_data.icon is not None:
            category.icon = category_data.icon
        
        db.commit()
        db.refresh(category)
        
        return CategoryResponse.model_validate({
            "id": category.id,
            "name": category.name,
            "keywords": category.keywords or [],
            "sender_domains": category.sender_domains or [],
            "patterns": category.patterns or [],
            "color": category.color,
            "icon": category.icon,
            "email_count": category.email_count,
            "created_at": category.created_at
        })
        
    except (NotFoundError, HTTPException):
        raise
    except Exception as e:
        logger.error(f"Error updating category {category_id}: {e}", exc_info=True)
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to update category: {str(e)}")