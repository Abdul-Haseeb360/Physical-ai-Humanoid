#!/usr/bin/env python3
"""
Test script to run the RAG agent backend with local settings
"""
import os
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Set local Qdrant settings as environment variables
os.environ['QDRANT_URL'] = ''  # Empty to use host/port instead
os.environ['QDRANT_HOST'] = 'localhost'
os.environ['QDRANT_PORT'] = '6333'
os.environ['DEBUG'] = 'True'
os.environ['LOG_LEVEL'] = 'DEBUG'

def test_backend():
    print("Testing backend with local Qdrant settings...")

    try:
        # Import the components
        from backend.src.rag_agent.agent import RAGAgent
        print("[OK] Successfully imported RAGAgent")

        from backend.src.rag_agent.retrieval_tool import RetrievalTool
        print("[OK] Successfully imported RetrievalTool")

        # Create retrieval tool instance - this will test the connection
        try:
            retrieval_tool = RetrievalTool()
            print("[OK] Successfully created RetrievalTool instance")

            # Test health check
            is_healthy = retrieval_tool.check_health()
            print(f"[INFO] Health check result: {is_healthy}")

        except Exception as e:
            print(f"[ERROR] Error creating RetrievalTool: {e}")
            print("[INFO] This is expected if Qdrant is not running locally")

        # Import the FastAPI app
        from backend.src.rag_agent.api.main import app
        print("[OK] Successfully imported FastAPI app")

        print("\nAll imports successful! The backend can run with local settings.")
        print("However, it will fail to connect to Qdrant if it's not running.")
        print("\nTo run the full backend, you need to:")
        print("1. Start a local Qdrant instance: docker run -p 6333:6333 qdrant/qdrant")
        print("2. Or update the .env to use your Qdrant instance")
        print("3. Run: uvicorn backend.src.rag_agent.api.main:app --host 0.0.0.0 --port 8000")

        return True

    except Exception as e:
        print(f"[ERROR] Error during backend test: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_backend()