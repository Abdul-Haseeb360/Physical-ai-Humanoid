import sys
import os
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Set the working directory to project root
os.chdir(project_root)

# Now import and run the backend
if __name__ == "__main__":
    import uvicorn

    print("Starting RAG Agent API server...")
    print("API endpoints:")
    print("- Health check: GET /api/health")
    print("- Query endpoint: POST /api/query")
    print("- Server running on http://0.0.0.0:8000")

    # Run with the module string to enable reload
    uvicorn.run(
        "backend.src.rag_agent.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        reload_dirs=["backend"]
    )