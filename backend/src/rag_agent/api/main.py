from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from backend.src.rag_agent.config.settings import settings
import logging
import time
from typing import Callable
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
from starlette.requests import Request as StarletteRequest


# Custom middleware for request/response logging
class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: StarletteRequest, call_next: Callable):
        start_time = time.time()

        # Log incoming request
        logging.info(f"Request: {request.method} {request.url.path}")

        response = await call_next(request)

        # Calculate processing time
        process_time = time.time() - start_time

        # Add process time to response headers
        response.headers["X-Process-Time"] = str(process_time)

        # Log response
        logging.info(f"Response: {response.status_code} in {process_time:.3f}s")

        return response


# Set up logging
logging.basicConfig(level=settings.log_level)
logger = logging.getLogger(__name__)

# Create FastAPI app instance
app = FastAPI(
    title="RAG Agent API",
    description="API for RAG-enabled agent that answers questions about book content",
    version="1.0.0",
)

# Add security headers middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"]  # In production, specify allowed hosts
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add logging middleware
app.add_middleware(LoggingMiddleware)

# Import and include routers after app creation to avoid circular imports
from backend.src.rag_agent.api.endpoints import router as api_router, add_rate_limiting, set_agents
app.include_router(api_router, prefix="/api", tags=["api"])

# Add rate limiting
add_rate_limiting(app)


# Initialize components and set them in endpoints
@app.on_event("startup")
async def startup_event():
    """Perform startup procedures"""
    logger.info("Starting up RAG Agent API...")
    # Initialize the agent and retrieval tool
    from backend.src.rag_agent.agent import RAGAgent
    from backend.src.rag_agent.retrieval_tool import RetrievalTool

    rag_agent_instance = RAGAgent()
    retrieval_tool_instance = RetrievalTool()

    # Set the instances in the endpoints module
    set_agents(rag_agent_instance, retrieval_tool_instance)

    logger.info("RAG Agent API startup complete")

def verify_api_key(request: Request):
    """Verify API key from header or query parameter"""
    api_key_header = request.headers.get("X-API-Key")
    if not api_key_header:
        # If no header, check if we're in development mode
        if not settings.debug:
            raise HTTPException(status_code=401, detail="API key is required")
        return True  # Allow in debug mode
    # In a real implementation, you would verify the key against stored keys
    # For now, just check that it's not empty
    if not api_key_header.strip():
        raise HTTPException(status_code=401, detail="Invalid API key")
    return True

@app.get("/")
def read_root():
    return {"message": "RAG Agent API is running"}


@app.on_event("shutdown")
async def shutdown_event():
    """Perform shutdown procedures"""
    logger.info("Shutting down RAG Agent API...")
    # Add any cleanup procedures here
    # For example: close connections, save state, etc.
    logger.info("RAG Agent API shutdown complete")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.src.rag_agent.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )