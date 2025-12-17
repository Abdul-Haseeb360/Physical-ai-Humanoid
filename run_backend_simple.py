import os
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Set environment variables
os.environ.setdefault('OPENAI_API_KEY', 'test-key')
os.environ.setdefault('COHERE_API_KEY', 'UWJNpw21Lc9gvpVnKjS7grmef2ar7OWohZpdtQju')
os.environ.setdefault('QDRANT_API_KEY', 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.n0nqBgTElObFVecN5hF_XsYiJrzpy60T8ASjCwIa9Rg')
os.environ.setdefault('QDRANT_URL', 'https://4cfc92d2-862c-4944-8360-f7c05bbb6edf.us-east4-0.gcp.cloud.qdrant.io:6333')
os.environ.setdefault('DEBUG', 'True')

# Now run the application
if __name__ == "__main__":
    import uvicorn

    # Use the module path directly
    print("Starting RAG Agent API server on port 8001...")
    print("API endpoints:")
    print("- Health check: GET /api/health")
    print("- Query endpoint: POST /api/query")
    print("- Server running on http://0.0.0.0:8001")

    uvicorn.run(
        "backend.src.rag_agent.api.main:app",
        host="0.0.0.0",
        port=8001,  # Use a different port to avoid conflicts
        reload=False
    )