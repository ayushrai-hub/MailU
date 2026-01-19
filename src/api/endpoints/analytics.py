"""
Analytics API endpoints.
"""

import logging
from datetime import datetime, timedelta, timezone
from typing import Dict
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from src.api.dependencies import get_current_user, get_db_session
from src.api.schemas.responses import AnalyticsSummaryResponse, SenderAnalyticsResponse, SenderStats
from src.models.email_models import Email
from src.ui.app_services import AppServices
from google.oauth2.credentials import Credentials

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])


@router.get("/summary", response_model=AnalyticsSummaryResponse)
async def get_analytics_summary(
    db: Session = Depends(get_db_session),
    current_user: Credentials = Depends(get_current_user)
) -> AnalyticsSummaryResponse:
    """
    Get email statistics summary.
    
    Returns:
    - Total emails count
    - Unread emails count
    - Category distribution
    - Recent emails count (last 7 days)
    - Read percentage
    """
    try:
        # Total emails
        total_emails = db.query(Email).count()
        
        # Unread emails
        unread_emails = db.query(Email).filter(Email.read == False).count()
        
        # Category distribution
        category_counts = db.query(
            Email.category,
            func.count(Email.id).label('count')
        ).filter(
            Email.category.isnot(None)
        ).group_by(Email.category).all()
        
        categories = {cat: count for cat, count in category_counts if cat}
        
        # Recent emails (last 7 days)
        seven_days_ago = datetime.now(timezone.utc) - timedelta(days=7)
        recent_count = db.query(Email).filter(
            Email.date >= seven_days_ago
        ).count()
        
        # Read percentage
        read_percentage = (total_emails - unread_emails) / total_emails * 100 if total_emails > 0 else 0
        
        return AnalyticsSummaryResponse(
            total_emails=total_emails,
            unread_emails=unread_emails,
            categories=categories,
            recent_count=recent_count,
            read_percentage=round(read_percentage, 2)
        )
        
    except Exception as e:
        logger.error(f"Error getting analytics summary: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get analytics summary: {str(e)}")


@router.get("/senders", response_model=SenderAnalyticsResponse)
async def get_sender_analytics(
    limit: int = 20,
    db: Session = Depends(get_db_session),
    current_user: Credentials = Depends(get_current_user)
) -> SenderAnalyticsResponse:
    """
    Get sender analytics and statistics.
    
    - **limit**: Number of top senders to return (default: 20)
    
    Returns sender statistics and insights.
    """
    try:
        # Try to use sender analyzer if available
        services = AppServices()
        services.db_session = db
        
        if services.sender_analyzer:
            try:
                analysis = services.sender_analyzer.analyze_all_senders()
                
                # Get frequent senders
                frequent_senders_data = analysis.get("frequent_senders", [])[:limit]
                frequent_senders = [
                    SenderStats(
                        email=sender["email"],
                        email_count=sender["email_count"],
                        percentage=sender["percentage"]
                    )
                    for sender in frequent_senders_data
                ]
                
                return SenderAnalyticsResponse(
                    total_senders=analysis.get("total_senders", 0),
                    total_emails=analysis.get("total_emails", 0),
                    frequent_senders=frequent_senders,
                    sender_categories=analysis.get("sender_categories", {})
                )
            except Exception as e:
                logger.warning(f"Sender analyzer failed, falling back to basic stats: {e}")
        
        # Fallback: Basic sender statistics
        # Count emails by sender
        sender_counts = db.query(
            Email.from_email,
            func.count(Email.id).label('count')
        ).filter(
            Email.from_email.isnot(None)
        ).group_by(Email.from_email).order_by(
            func.count(Email.id).desc()
        ).limit(limit).all()
        
        # Calculate totals
        total_emails = db.query(Email).count()
        total_senders = db.query(Email.from_email).distinct().count()
        
        # Build frequent senders list
        frequent_senders = []
        for sender_email, count in sender_counts:
            percentage = (count / total_emails * 100) if total_emails > 0 else 0
            frequent_senders.append(SenderStats(
                email=sender_email,
                email_count=count,
                percentage=round(percentage, 2)
            ))
        
        # Category distribution by sender (basic)
        sender_categories = {}
        category_counts = db.query(
            Email.category,
            func.count(Email.id).label('count')
        ).filter(
            Email.category.isnot(None)
        ).group_by(Email.category).all()
        
        sender_categories = {cat: count for cat, count in category_counts if cat}
        
        return SenderAnalyticsResponse(
            total_senders=total_senders,
            total_emails=total_emails,
            frequent_senders=frequent_senders,
            sender_categories=sender_categories
        )
        
    except Exception as e:
        logger.error(f"Error getting sender analytics: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get sender analytics: {str(e)}")