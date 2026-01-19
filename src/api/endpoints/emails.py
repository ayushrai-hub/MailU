"""
Email management API endpoints.
"""

import logging
from datetime import datetime
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, or_, and_

from src.api.dependencies import get_current_user, get_db_session
from src.api.schemas.requests import EmailSearchRequest
from src.api.schemas.responses import EmailResponse, EmailListResponse, SourceEmail
from src.api.exceptions import NotFoundError, ValidationError
from src.models.email_models import Email
from google.oauth2.credentials import Credentials

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/emails", tags=["emails"])


@router.get("", response_model=EmailListResponse)
async def list_emails(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(50, ge=1, le=100, description="Items per page"),
    category: Optional[str] = Query(None, description="Filter by category"),
    search: Optional[str] = Query(None, description="Search in subject/body/sender"),
    date_from: Optional[datetime] = Query(None, description="Start date filter"),
    date_to: Optional[datetime] = Query(None, description="End date filter"),
    read: Optional[bool] = Query(None, description="Filter by read status"),
    starred: Optional[bool] = Query(None, description="Filter by starred status"),
    sort_by: str = Query("date", description="Sort field (date, subject, from_email)"),
    sort_order: str = Query("desc", description="Sort order (asc, desc)"),
    db: Session = Depends(get_db_session),
    current_user: Credentials = Depends(get_current_user)
) -> EmailListResponse:
    """
    List emails with pagination, filtering, and sorting.
    
    - **page**: Page number (starts at 1)
    - **limit**: Number of items per page (max 100)
    - **category**: Filter by category name
    - **search**: Search in subject, body, or sender email
    - **date_from**: Filter emails from this date onwards
    - **date_to**: Filter emails up to this date
    - **read**: Filter by read status
    - **starred**: Filter by starred status
    - **sort_by**: Field to sort by
    - **sort_order**: Sort direction (asc or desc)
    
    Returns paginated email list with metadata.
    """
    try:
        # Build query
        query = db.query(Email)
        
        # Apply filters
        if category:
            query = query.filter(Email.category == category)
        
        if date_from:
            query = query.filter(Email.date >= date_from)
        
        if date_to:
            query = query.filter(Email.date <= date_to)
        
        if read is not None:
            query = query.filter(Email.read == read)
        
        if starred is not None:
            query = query.filter(Email.starred == starred)
        
        # Search filter
        if search:
            search_pattern = f"%{search}%"
            query = query.filter(
                or_(
                    Email.subject.ilike(search_pattern),
                    Email.body_text.ilike(search_pattern),
                    Email.from_email.ilike(search_pattern)
                )
            )
        
        # Get total count before pagination
        total = query.count()
        
        # Apply sorting
        if sort_by == "date":
            sort_field = Email.date
        elif sort_by == "subject":
            sort_field = Email.subject
        elif sort_by == "from_email":
            sort_field = Email.from_email
        else:
            sort_field = Email.date
        
        if sort_order.lower() == "asc":
            query = query.order_by(sort_field)
        else:
            query = query.order_by(desc(sort_field))
        
        # Apply pagination
        offset = (page - 1) * limit
        emails = query.offset(offset).limit(limit).all()
        
        # Convert to response models
        email_responses = [
            EmailResponse.model_validate(email.to_dict()) for email in emails
        ]
        
        return EmailListResponse(
            emails=email_responses,
            total=total,
            page=page,
            limit=limit,
            has_more=(offset + limit) < total
        )
        
    except Exception as e:
        logger.error(f"Error listing emails: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to list emails: {str(e)}")


@router.get("/{email_id}", response_model=EmailResponse)
async def get_email(
    email_id: int,
    db: Session = Depends(get_db_session),
    current_user: Credentials = Depends(get_current_user)
) -> EmailResponse:
    """
    Get single email by ID.
    
    - **email_id**: Email database ID
    
    Returns full email object.
    """
    try:
        email = db.query(Email).filter(Email.id == email_id).first()
        
        if not email:
            raise NotFoundError("Email", str(email_id))
        
        return EmailResponse.model_validate(email.to_dict())
        
    except NotFoundError:
        raise
    except Exception as e:
        logger.error(f"Error getting email {email_id}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get email: {str(e)}")


@router.post("/search", response_model=EmailListResponse)
async def search_emails(
    search_request: EmailSearchRequest,
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db_session),
    current_user: Credentials = Depends(get_current_user)
) -> EmailListResponse:
    """
    Search emails by keyword.
    
    - **query**: Search query string
    - **limit**: Maximum number of results
    
    Returns matching emails with relevance.
    """
    try:
        query_pattern = f"%{search_request.query}%"
        
        # Build search query
        query = db.query(Email).filter(
            or_(
                Email.subject.ilike(query_pattern),
                Email.body_text.ilike(query_pattern),
                Email.from_email.ilike(query_pattern)
            )
        )
        
        total = query.count()
        
        # Apply pagination
        offset = (page - 1) * limit
        emails = query.order_by(desc(Email.date)).offset(offset).limit(limit).all()
        
        email_responses = [
            EmailResponse.model_validate(email.to_dict()) for email in emails
        ]
        
        return EmailListResponse(
            emails=email_responses,
            total=total,
            page=page,
            limit=limit,
            has_more=(offset + limit) < total
        )
        
    except Exception as e:
        logger.error(f"Error searching emails: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to search emails: {str(e)}")