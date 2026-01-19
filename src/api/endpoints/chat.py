"""
RAG & Chat API endpoints.
"""

import os
import logging
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.api.dependencies import get_current_user, get_db_session
from src.api.schemas.requests import ChatRequest, SemanticSearchRequest
from src.api.schemas.responses import ChatResponse, SemanticSearchResponse, SourceEmail
from src.api.exceptions import NotFoundError
from src.ui.app_services import AppServices
from google.oauth2.credentials import Credentials

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["chat"])


def get_app_services(db: Session) -> AppServices:
    """Get initialized AppServices instance."""
    database_url = os.getenv("DATABASE_URL", "sqlite:///./mailu.db")
    ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    chroma_persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
    
    services = AppServices()
    services.db_session = db  # Use provided session
    services.initialize(
        database_url=database_url,
        ollama_base_url=ollama_base_url,
        chroma_persist_dir=chroma_persist_dir
    )
    return services


@router.post("/chat", response_model=ChatResponse)
async def chat(
    chat_request: ChatRequest,
    db: Session = Depends(get_db_session),
    current_user: Credentials = Depends(get_current_user)
) -> ChatResponse:
    """
    Chat with email data using RAG (Retrieval-Augmented Generation).
    
    - **message**: User message/query
    - **context**: Optional conversation history
    - **k**: Number of relevant emails to retrieve (default: 5)
    
    Returns AI-generated response with source emails.
    """
    try:
        if not chat_request.message or not chat_request.message.strip():
            raise HTTPException(status_code=400, detail="Message cannot be empty")
        
        # Get services
        services = get_app_services(db)
        
        if not services.rag_service:
            raise HTTPException(
                status_code=503,
                detail="RAG service not available. Please ensure Ollama is running."
            )
        
        # Prepare conversation history
        conversation_history = None
        if chat_request.context:
            conversation_history = [
                {"role": msg.get("role", "user"), "content": msg.get("content", "")}
                for msg in chat_request.context
                if msg.get("role") in ["user", "assistant"]
            ]
        
        # Query RAG service
        result = services.rag_service.query(
            user_query=chat_request.message,
            k=chat_request.k,
            conversation_history=conversation_history
        )
        
        # Convert sources to response format
        sources = []
        if result.get("sources"):
            for source in result["sources"]:
                email = source.get("email")
                if email:
                    sources.append(SourceEmail(
                        id=email.id if hasattr(email, "id") else source.get("id", 0),
                        subject=getattr(email, "subject", None) or source.get("subject"),
                        from_email=getattr(email, "from_email", None) or source.get("from_email", ""),
                        date=getattr(email, "date", None) or source.get("date"),
                        similarity_score=source.get("similarity_score")
                    ))
        
        return ChatResponse(
            answer=result.get("answer", ""),
            sources=sources,
            query=chat_request.message
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Chat query failed: {str(e)}")


@router.post("/search/semantic", response_model=SemanticSearchResponse)
async def semantic_search(
    search_request: SemanticSearchRequest,
    db: Session = Depends(get_db_session),
    current_user: Credentials = Depends(get_current_user)
) -> SemanticSearchResponse:
    """
    Semantic search using vector embeddings.
    
    - **query**: Semantic search query
    - **top_k**: Number of top results to return (default: 5)
    
    Returns relevant emails with similarity scores.
    """
    try:
        if not search_request.query or not search_request.query.strip():
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        # Get services
        services = get_app_services(db)
        
        if not services.semantic_search:
            raise HTTPException(
                status_code=503,
                detail="Semantic search not available. Please ensure embeddings are generated."
            )
        
        # Perform semantic search
        results = services.semantic_search.search(
            query=search_request.query,
            k=search_request.top_k
        )
        
        # Convert to response format
        source_emails = []
        for result in results:
            email = result.get("email")
            if email:
                source_emails.append(SourceEmail(
                    id=email.id if hasattr(email, "id") else result.get("id", 0),
                    subject=getattr(email, "subject", None) or result.get("subject"),
                    from_email=getattr(email, "from_email", None) or result.get("from_email", ""),
                    date=getattr(email, "date", None) or result.get("date"),
                    similarity_score=result.get("similarity_score")
                ))
        
        return SemanticSearchResponse(
            query=search_request.query,
            results=source_emails,
            total_results=len(source_emails)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in semantic search: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Semantic search failed: {str(e)}")