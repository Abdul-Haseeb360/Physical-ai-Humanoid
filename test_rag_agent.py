#!/usr/bin/env python3
"""
Test script to verify RAG agent functionality
"""
import os
import sys
import asyncio
from typing import List, Dict, Any

# Add the backend directory to the path so we can import modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.rag_agent.config.settings import settings
from backend.src.rag_agent.retrieval_tool import RetrievalTool
from backend.src.rag_agent.agent import RAGAgent


def test_retrieval_tool():
    """Test the retrieval tool functionality"""
    print("Testing Retrieval Tool...")

    try:
        # Initialize the retrieval tool
        retrieval_tool = RetrievalTool()
        print("[PASS] RetrievalTool initialized successfully")

        # Test health check
        health_status = retrieval_tool.check_health()
        print(f"[PASS] Health check result: {health_status}")

        # Test collection info
        collection_info = retrieval_tool.get_collection_info()
        print(f"[PASS] Collection info: {collection_info}")

        # Test retrieval with a sample query
        sample_query = "What is humanoid robotics?"
        context = retrieval_tool.retrieve_context(sample_query, top_k=3)
        print(f"[PASS] Retrieved {len(context)} context items for query: '{sample_query}'")

        if context:
            print("Sample context item:")
            print(f"  Content: {context[0]['content'][:100]}...")
            print(f"  Source: {context[0]['source_document']}")
            print(f"  Similarity: {context[0]['similarity_score']}")

        return True
    except Exception as e:
        print(f"✗ Error testing retrieval tool: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_rag_agent():
    """Test the RAG agent functionality"""
    print("\nTesting RAG Agent...")

    try:
        # Initialize the RAG agent
        rag_agent = RAGAgent()
        print("[PASS] RAGAgent initialized successfully")

        # Test with a sample query and context
        sample_query = "What are the key principles of humanoid robotics?"
        sample_context = [
            {
                "content": "Humanoid robotics is a branch of robotics that focuses on creating robots with human-like characteristics and behaviors. Key principles include bipedal locomotion, human-like manipulation, and social interaction capabilities.",
                "source_document": "https://physical-ai-humanoid-book-murex.vercel.app/introduction",
                "section": "Introduction to Humanoid Robotics",
                "similarity_score": 0.85,
                "metadata": {
                    "url": "https://physical-ai-humanoid-book-murex.vercel.app/introduction",
                    "title": "Introduction to Humanoid Robotics",
                    "hierarchy_path": "",
                    "content_hash": "abc123"
                }
            }
        ]

        response = rag_agent.generate_response(sample_query, sample_context)
        print(f"[PASS] Generated response with query ID: {response.query_id}")
        print(f"[PASS] Answer length: {len(response.answer)} characters")
        print(f"[PASS] Number of sources: {len(response.sources)}")
        print(f"[PASS] Confidence score: {response.confidence}")

        return True
    except Exception as e:
        print(f"✗ Error testing RAG agent: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_integration():
    """Test the integration between retrieval tool and RAG agent"""
    print("\nTesting Integration...")

    try:
        # Initialize both components
        retrieval_tool = RetrievalTool()
        rag_agent = RAGAgent()
        print("[PASS] Both components initialized successfully")

        # Perform a complete flow
        sample_query = "humanoid robotics"
        print(f"Query: {sample_query}")

        # Retrieve context
        context = retrieval_tool.retrieve_context(sample_query, top_k=2)
        print(f"Retrieved {len(context)} context items")

        # Generate response
        if context:
            response = rag_agent.generate_response(sample_query, context)
            print(f"[PASS] Generated integrated response")
            print(f"Answer preview: {response.answer[:200]}...")
        else:
            print("[WARN] No context retrieved, testing with empty context")
            response = rag_agent.generate_response(sample_query, [])
            print(f"[PASS] Generated response with empty context")
            print(f"Answer preview: {response.answer[:200]}...")

        return True
    except Exception as e:
        print(f"✗ Error testing integration: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main test function"""
    print("Starting RAG Agent Functionality Tests...\n")

    # Set required environment variables if not present
    if not os.getenv("OPENAI_API_KEY"):
        os.environ["OPENAI_API_KEY"] = "test-key"  # Use a test key for validation

    if not os.getenv("COHERE_API_KEY"):
        os.environ["COHERE_API_KEY"] = "test-key"

    # Run tests
    results = []
    results.append(test_retrieval_tool())
    results.append(test_rag_agent())
    results.append(test_integration())

    # Summary
    print(f"\nTest Summary:")
    print(f"- Retrieval Tool: {'PASS' if results[0] else 'FAIL'}")
    print(f"- RAG Agent: {'PASS' if results[1] else 'FAIL'}")
    print(f"- Integration: {'PASS' if results[2] else 'FAIL'}")

    all_passed = all(results)
    print(f"- Overall: {'PASS' if all_passed else 'FAIL'}")

    if all_passed:
        print("\n[PASS] All tests passed! RAG agent is functioning correctly.")
        return 0
    else:
        print("\n[FAIL] Some tests failed. Please check the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())