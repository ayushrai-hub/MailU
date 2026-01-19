"""
API schemas for request/response validation.
"""

from src.api.schemas.requests import *
from src.api.schemas.responses import *

__all__ = [
    # Request schemas
    "EmailSearchRequest",
    "ChatRequest",
    "SemanticSearchRequest",
    "CategoryCreate",
    "CategoryUpdate",
    # Response schemas
    "EmailResponse",
    "EmailListResponse",
    "ChatResponse",
    "SemanticSearchResponse",
    "CategoryResponse",
    "AnalyticsSummaryResponse",
    "SenderAnalyticsResponse",
]