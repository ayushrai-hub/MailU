"""
Response schemas for API endpoints.
"""

from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class EmailResponse(BaseModel):
    """Response schema for email object."""
    
    id: int
    gmail_id: str
    thread_id: Optional[str]
    subject: Optional[str]
    from_name: Optional[str]
    from_email: str
    to_emails: Optional[List[Dict[str, str]]]
    cc_emails: Optional[List[Dict[str, str]]]
    date: datetime
    category: Optional[str]
    category_confidence: Optional[int]
    summary: Optional[str]
    body_text: Optional[str] = Field(None, description="Email body text (truncated for API)")
    body_html: Optional[str] = None
    gmail_link: Optional[str]
    has_attachments: bool
    read: bool
    starred: bool
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


class EmailListResponse(BaseModel):
    """Response schema for paginated email list."""
    
    emails: List[EmailResponse]
    total: int
    page: int
    limit: int
    has_more: bool


class SourceEmail(BaseModel):
    """Email source in chat/semantic search response."""
    
    id: int
    subject: Optional[str]
    from_email: str
    date: datetime
    similarity_score: Optional[float] = None


class ChatResponse(BaseModel):
    """Response schema for chat endpoint."""
    
    answer: str = Field(..., description="AI-generated response")
    sources: List[SourceEmail] = Field(default_factory=list, description="Source emails used for context")
    query: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SemanticSearchResponse(BaseModel):
    """Response schema for semantic search."""
    
    query: str
    results: List[SourceEmail] = Field(..., description="Matching emails with similarity scores")
    total_results: int
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class CategoryResponse(BaseModel):
    """Response schema for category."""
    
    id: int
    name: str
    keywords: Optional[List[str]]
    sender_domains: Optional[List[str]]
    patterns: Optional[List[str]]
    color: Optional[str]
    icon: Optional[str]
    email_count: int
    created_at: datetime
    
    model_config = {"from_attributes": True}


class AnalyticsSummaryResponse(BaseModel):
    """Response schema for analytics summary."""
    
    total_emails: int
    unread_emails: int
    categories: Dict[str, int] = Field(..., description="Category distribution")
    recent_count: int = Field(..., description="Emails from last 7 days")
    read_percentage: float = Field(..., description="Percentage of read emails")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SenderStats(BaseModel):
    """Sender statistics."""
    
    email: str
    email_count: int
    percentage: float


class SenderAnalyticsResponse(BaseModel):
    """Response schema for sender analytics."""
    
    total_senders: int
    total_emails: int
    frequent_senders: List[SenderStats]
    sender_categories: Dict[str, int] = Field(..., description="Category distribution by senders")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))