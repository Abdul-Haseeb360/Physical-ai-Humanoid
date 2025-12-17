#!/usr/bin/env python3
"""
Test script to run a mock backend for the RAG agent that returns predefined responses
"""
import os
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Set environment variables to use local settings
os.environ['QDRANT_URL'] = ''  # Empty to use host/port instead
os.environ['QDRANT_HOST'] = 'localhost'
os.environ['QDRANT_PORT'] = '6333'
os.environ['DEBUG'] = 'True'
os.environ['LOG_LEVEL'] = 'INFO'
os.environ['OPENAI_API_KEY'] = 'test-key'
os.environ['COHERE_API_KEY'] = 'test-key'

def run_mock_backend():
    from fastapi import FastAPI, HTTPException
    from pydantic import BaseModel
    from typing import List, Optional
    import uvicorn
    import logging
    from fastapi.middleware.cors import CORSMiddleware
    import random
    import time

    # Set up logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)

    app = FastAPI(title="Mock RAG Agent API", description="Mock API for testing chatbot frontend", version="1.0.0")

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Define Pydantic models to match the expected API
    class SourceReference(BaseModel):
        content: str
        source_document: str
        section: str
        similarity_score: float
        metadata: dict

    class AgentResponse(BaseModel):
        answer: str
        sources: List[SourceReference]
        query_id: str
        confidence: float
        timestamp: Optional[str] = None

    class QueryRequest(BaseModel):
        query: str
        context: Optional[str] = None  # Changed from dict to str to match real backend
        user_id: Optional[str] = None  # Changed from sessionId to user_id to match real backend
        metadata: Optional[dict] = None  # Added metadata field to match real backend

    class HealthStatus(BaseModel):
        status: str
        services: dict

    @app.get("/api/health", response_model=HealthStatus)
    async def health_check():
        """Mock health check endpoint"""
        return HealthStatus(
            status="healthy",
            services={
                "agent": True,
                "retrieval": True,
                "api": True
            }
        )

    @app.post("/api/query", response_model=AgentResponse)
    async def query_endpoint(query_request: QueryRequest):
        """Mock query endpoint that returns predefined responses based on keywords"""
        query = query_request.query.lower()

        # Define some sample responses based on common topics
        if "humanoid" in query or "robot" in query:
            answer = "Humanoid robotics is an interdisciplinary field that combines robotics, biomechanics, and AI to create robots with human-like characteristics. These robots typically have two legs, two arms, and a head, and are designed to interact with human environments."
        elif "ai" in query or "artificial intelligence" in query:
            answer = "Artificial Intelligence (AI) in robotics refers to the integration of intelligent algorithms that allow robots to perceive, reason, learn, and adapt to their environment. This enables robots to perform complex tasks autonomously."
        elif "physical" in query or "physics" in query:
            answer = "Physical AI combines principles of physics with artificial intelligence to create systems that understand and interact with the physical world. This includes understanding forces, motion, and material properties."
        elif "ethics" in query or "safety" in query:
            answer = "AI ethics and safety in robotics involves ensuring that robots behave in ways that are beneficial to humans and aligned with human values. This includes considerations of fairness, transparency, accountability, and safety."
        else:
            # Generic response for other queries
            generic_responses = [
                "Based on the book content, this topic covers fundamental concepts in AI and robotics. The key principles involve understanding how intelligent systems can interact with physical environments.",
                "The book discusses this topic in detail, focusing on the intersection of AI, robotics, and human interaction. For comprehensive information, I recommend referring to the relevant chapters.",
                "This is an important concept in the field. The book explains how these systems are designed, implemented, and evaluated for real-world applications."
            ]
            answer = random.choice(generic_responses)

        # Create mock sources
        sources = [
            {
                "content": "Relevant content from the book about this topic...",
                "source_document": "chapter_1_introduction.md",
                "section": "Introduction",
                "similarity_score": 0.85,
                "metadata": {
                    "url": "/docs/intro",
                    "title": "Introduction",
                    "hierarchy_path": "Tutorial > Introduction",
                    "content_hash": "abc123"
                }
            },
            {
                "content": "Additional context about this concept...",
                "source_document": "chapter_2_fundamentals.md",
                "section": "Fundamentals",
                "similarity_score": 0.72,
                "metadata": {
                    "url": "/docs/fundamentals",
                    "title": "Fundamentals",
                    "hierarchy_path": "Tutorial > Fundamentals",
                    "content_hash": "def456"
                }
            }
        ]

        response = AgentResponse(
            answer=answer,
            sources=sources,
            query_id=f"query_{int(time.time())}",
            confidence=random.uniform(0.7, 0.95)
        )

        logger.info(f"Processed query: {query_request.query[:50]}... -> Response ID: {response.query_id}")
        return response

    @app.get("/api/status")
    async def get_status():
        """Mock status endpoint"""
        return {
            "status": "operational",
            "timestamp": time.time(),
            "components": {
                "retrieval_tool": {
                    "name": "rag-chatbot",
                    "vectors_count": 100,
                    "indexed_vectors_count": 100
                },
                "settings": {
                    "log_level": "INFO",
                    "debug": True,
                    "max_concurrent_queries": 100
                }
            }
        }

    logger.info("Starting mock RAG Agent API server on http://localhost:8001...")
    logger.info("API endpoints:")
    logger.info("- Health check: GET /api/health")
    logger.info("- Query endpoint: POST /api/query")
    logger.info("- Status endpoint: GET /api/status")

    uvicorn.run(app, host="0.0.0.0", port=8001, reload=False)

if __name__ == "__main__":
    run_mock_backend()