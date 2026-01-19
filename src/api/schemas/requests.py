"""
Request schemas for API endpoints.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, EmailStr


class EmailSearchRequest(BaseModel):
    """Request schema for email search."""
    
    query: str = Field(..., description="Search query string")
    limit: int = Field(default=10, ge=1, le=100, description="Maximum number of results")


class ChatRequest(BaseModel):
    """Request schema for RAG chat."""
    
    message: str = Field(..., description="User message/query")
    context: Optional[List[Dict[str, Any]]] = Field(default=None, description="Additional context")
    k: int = Field(default=5, ge=1, le=20, description="Number of relevant emails to retrieve")


class SemanticSearchRequest(BaseModel):
    """Request schema for semantic search."""
    
    query: str = Field(..., description="Semantic search query")
    top_k: int = Field(default=5, ge=1, le=50, description="Number of top results to return")


class CategoryCreate(BaseModel):
    """Request schema for creating a category."""
    
    name: str = Field(..., min_length=1, max_length=50, description="Category name")
    keywords: Optional[List[str]] = Field(default=None, description="Category keywords")
    sender_domains: Optional[List[str]] = Field(default=None, description="Sender domain patterns")
    patterns: Optional[List[str]] = Field(default=None, description="Regex patterns")
    color: Optional[str] = Field(default=None, pattern=r"^#[0-9A-Fa-f]{6}$", description="Hex color code")
    icon: Optional[str] = Field(default=None, max_length=50, description="Icon name")


class CategoryUpdate(BaseModel):
    """Request schema for updating a category."""
    
    name: Optional[str] = Field(default=None, min_length=1, max_length=50)
    keywords: Optional[List[str]] = None
    sender_domains: Optional[List[str]] = None
    patterns: Optional[List[str]] = None
    color: Optional[str] = Field(default=None, pattern=r"^#[0-9A-Fa-f]{6}$")
    icon: Optional[str] = Field(default=None, max_length=50)