"""
Main API router for MailU REST API.

This module combines all API routers and provides the main FastAPI application
for the REST API endpoints.
"""

import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.api.endpoints import emails, categories, chat, analytics
from src.api.exceptions import (
    MailUException,
    EmailNotFoundError,
    AuthenticationError,
    RateLimitError,
    ValidationError,
    APIException
)
from src.api.middleware.rate_limit import GmailAPIRateLimitMiddleware, gmail_rate_limiter
from backend.middleware import LoggingMiddleware
from src.utils.logging_config import setup_logging

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)


def create_api_app() -> FastAPI:
    """
    Create and configure FastAPI application for REST API.
    
    Returns:
        Configured FastAPI application
    """
    app = FastAPI(
        title="MailU API",
        description="REST API for MailU - Intelligent Email Management System",
        version="1.0.0",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json"
    )
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Logging middleware (first to log all requests)
    app.add_middleware(LoggingMiddleware)
    
    # Rate limiting middleware for Gmail API calls
    app.add_middleware(GmailAPIRateLimitMiddleware, rate_limiter=gmail_rate_limiter)
    
    # Global exception handlers
    @app.exception_handler(MailUException)
    async def mailu_exception_handler(request: Request, exc: MailUException):
        """Handle custom MailU exceptions."""
        status_code = 400
        if isinstance(exc, EmailNotFoundError):
            status_code = 404
        elif isinstance(exc, AuthenticationError):
            status_code = 401
        elif isinstance(exc, RateLimitError):
            status_code = 429
        elif isinstance(exc, ValidationError):
            status_code = 422
        
        return JSONResponse(
            status_code=status_code,
            content={"error": str(exc), "type": exc.__class__.__name__}
        )
    
    @app.exception_handler(APIException)
    async def api_exception_handler(request: Request, exc: APIException):
        """Handle API exceptions (FastAPI-compatible)."""
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail},
            headers=exc.headers or {}
        )
    
    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        """Handle general exceptions."""
        logger.error(f"Unhandled exception: {exc}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={"error": "Internal server error", "type": exc.__class__.__name__}
        )
    
    # Include routers
    app.include_router(emails.router)
    app.include_router(categories.router)
    app.include_router(chat.router)
    app.include_router(analytics.router)
    
    # Health check endpoint
    @app.get("/api/health")
    async def health_check():
        """Health check endpoint."""
        return {"status": "ok", "service": "MailU API"}
    
    logger.info("API application created successfully")
    return app


# Create app instance
api_app = create_api_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(api_app, host="0.0.0.0", port=8000)