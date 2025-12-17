from fastapi import APIRouter, HTTPException, BackgroundTasks
from starlette.requests import Request
from typing import Optional
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import asyncio
import logging

from backend.src.rag_agent.api.models import QueryRequest, AgentResponse, HealthStatus
from backend.src.rag_agent.agent import RAGAgent
from backend.src.rag_agent.retrieval_tool import RetrievalTool
from backend.src.rag_agent.config.settings import settings
from backend.src.rag_agent.utils.helpers import setup_logger

# Set up logger
logger = setup_logger(__name__, settings.log_level)

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)
# Create API router
router = APIRouter()
router._rate_limiter = limiter

# Initialize global instances - will be set by the main app
rag_agent = None
retrieval_tool = None


def set_agents(agent, tool):
    """Set the agent and retrieval tool instances"""
    global rag_agent, retrieval_tool
    rag_agent = agent
    retrieval_tool = tool


# Add rate limiting exception handler
def add_rate_limiting(app):
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


@router.get("/health", response_model=HealthStatus)
async def health_check():
    """
    Check the health status of the RAG agent service
    """
    try:
        # Check individual services
        agent_healthy = True  # Agent is initialized, so it's healthy
        retrieval_healthy = retrieval_tool.check_health()
        api_healthy = True  # If this endpoint is accessible, API is healthy

        # Determine overall status
        all_healthy = agent_healthy and retrieval_healthy and api_healthy
        status = "healthy" if all_healthy else "degraded"

        health_status = HealthStatus(
            status=status,
            services={
                "agent": agent_healthy,
                "retrieval": retrieval_healthy,
                "api": api_healthy
            }
        )

        logger.info(f"Health check completed with status: {status}")
        return health_status

    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return HealthStatus(
            status="unhealthy",
            services={
                "agent": False,
                "retrieval": False,
                "api": False
            }
        )


@router.post("/query", response_model=AgentResponse)
@limiter.limit("100/minute")  # Rate limit to 100 requests per minute per IP
async def query_endpoint(request: Request, query_request: QueryRequest):
    """
    Submit a natural language query about book content and receive a response grounded in the source material
    """
    # Verify API key if not in debug mode
    api_key_verified = True  # We'll implement this in main.py as a dependency if needed
    # For now, we'll assume the API key is verified at the app level in debug mode

    # Check if agents are initialized
    if rag_agent is None or retrieval_tool is None:
        logger.error("RAG Agent or Retrieval Tool not initialized")
        raise HTTPException(status_code=500, detail="Service not properly initialized")

    try:
        logger.info(f"Processing query: {query_request.query[:50]}...")

        # Validate query using Pydantic model validation
        # Additional custom validation can be added here if needed
        if query_request.context and len(query_request.context) > 5000:
            raise HTTPException(status_code=422, detail="Context must be less than 5000 characters")

        # Retrieve relevant context from vector database
        context = retrieval_tool.retrieve_context(query_request.query, top_k=5)

        if not context:
            logger.warning("No context retrieved for query, proceeding with empty context")
            # We'll still let the agent respond even if no context is found

        # Generate response using the RAG agent
        agent_response = rag_agent.generate_response(
            query=query_request.query,
            context=context,
            user_context=query_request.context
        )

        logger.info(f"Query processed successfully, response ID: {agent_response.query_id}")
        return agent_response

    except HTTPException as he:
        # Re-raise HTTP exceptions as they are
        logger.warning(f"HTTP error in query processing: {he.detail}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/status")
async def get_status():
    """
    Get detailed status information about the system
    """
    try:
        collection_info = retrieval_tool.get_collection_info()
        return {
            "status": "operational",
            "timestamp": asyncio.get_event_loop().time(),
            "components": {
                "retrieval_tool": collection_info,
                "settings": {
                    "log_level": settings.log_level,
                    "debug": settings.debug,
                    "max_concurrent_queries": settings.max_concurrent_queries
                }
            }
        }
    except Exception as e:
        logger.error(f"Status check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Status check failed: {str(e)}")