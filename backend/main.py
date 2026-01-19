"""
FastAPI OAuth Server for MailU
Handles Google OAuth authentication flow
"""

import os
import sys
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse, HTMLResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from google_auth_oauthlib.flow import Flow
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add project root to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Setup centralized logging
from src.utils.logging_config import setup_logging
setup_logging()

import logging
logger = logging.getLogger(__name__)

# Allow insecure transport for localhost (required for OAuth on http://localhost)
# This is safe for local development only
os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(title="MailU OAuth Server")

# Add rate limiting middleware
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# OAuth scopes
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

# Get client config
CLIENT_CONFIG = {
    "web": {
        "client_id": os.getenv("GOOGLE_CLIENT_ID"),
        "client_secret": os.getenv("GOOGLE_CLIENT_SECRET"),
        "redirect_uris": [os.getenv("GOOGLE_REDIRECT_URI")],
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
    }
}

REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI")


def create_flow():
    """Create a new Flow instance for each request"""
    return Flow.from_client_config(
        CLIENT_CONFIG,
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI,
    )


@app.get("/")
@limiter.limit("10/minute")  # 10 requests per minute per IP
def login(request: Request):
    """
    Start OAuth flow - redirects to Google consent screen
    """
    flow = create_flow()
    auth_url, _ = flow.authorization_url(
        access_type="offline",
        prompt="consent",
        include_granted_scopes="true",
    )
    return RedirectResponse(auth_url)


@app.get("/callback")
@limiter.limit("20/minute")  # 20 requests per minute per IP
async def callback(request: Request):
    """
    Handle OAuth callback from Google
    """
    try:
        # Create new flow instance
        flow = create_flow()
        
        # Get the full callback URL
        callback_url = str(request.url)
        
        # Fetch token using the callback URL
        flow.fetch_token(authorization_response=callback_url)
        credentials = flow.credentials

        # Save token to encrypted file (in project root, not backend/)
        import sys
        from pathlib import Path
        from src.auth.token_encryption import encrypt_token
        project_root = Path(__file__).parent.parent
        token_path = project_root / "token.json"
        
        # Encrypt and save token
        token_json = credentials.to_json()
        if not encrypt_token(token_json, str(token_path)):
            raise Exception("Failed to encrypt and save token")

        return HTMLResponse(
            """
            <html>
                <head><title>OAuth Success</title></head>
                <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
                    <h2 style="color: green;">✅ OAuth Successful!</h2>
                    <p>Your Gmail access token has been saved to <code>token.json</code></p>
                    <p>You can close this tab now.</p>
                    <p><strong>Next steps:</strong></p>
                    <ul style="text-align: left; display: inline-block;">
                        <li>Verify token.json was created</li>
                        <li>Proceed with email extraction</li>
                    </ul>
                </body>
            </html>
            """
        )
    except Exception as e:
        return HTMLResponse(
            f"""
            <html>
                <head><title>OAuth Error</title></head>
                <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
                    <h2 style="color: red;">❌ OAuth Failed</h2>
                    <p>Error: {str(e)}</p>
                    <p>Please check:</p>
                    <ul style="text-align: left; display: inline-block;">
                        <li>Redirect URI matches: http://localhost:8080/callback</li>
                        <li>Client ID and Secret are correct in .env</li>
                        <li>OAuth consent screen is configured</li>
                    </ul>
                </body>
            </html>
            """,
            status_code=400,
        )


@app.get("/health")
@limiter.limit("30/minute")  # 30 requests per minute per IP (more lenient for monitoring)
def health(request: Request):
    """
    Health check endpoint with dependency checks.
    
    Returns:
        Dictionary with health status of all components
    """
    health_status = {
        "status": "ok",
        "message": "OAuth server is running",
        "checks": {
            "oauth_server": "ok",
            "database": "unknown",
            "ollama": "unknown",
            "chromadb": "unknown"
        }
    }
    
    # Check database connectivity
    try:
        from src.db.database import get_engine
        from sqlalchemy import text
        engine = get_engine()
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            result.fetchone()
        health_status["checks"]["database"] = "ok"
    except Exception as e:
        health_status["checks"]["database"] = f"error: {str(e)}"
        health_status["status"] = "degraded"
        logger.warning(f"Database health check failed: {e}")
    
    # Check Ollama
    try:
        from src.llm.ollama_service import OllamaService
        ollama = OllamaService()
        if ollama.is_available():
            health_status["checks"]["ollama"] = "ok"
        else:
            health_status["checks"]["ollama"] = "unavailable"
            health_status["status"] = "degraded"
    except Exception as e:
        health_status["checks"]["ollama"] = f"error: {str(e)}"
        health_status["status"] = "degraded"
    
    # Check ChromaDB
    try:
        from src.vector_db.chroma_service import ChromaService
        chroma = ChromaService(persist_directory="./data/chroma_data")
        health_status["checks"]["chromadb"] = "ok"
    except Exception as e:
        health_status["checks"]["chromadb"] = f"error: {str(e)}"
        health_status["status"] = "degraded"
    
    return health_status


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
