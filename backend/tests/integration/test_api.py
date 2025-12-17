import pytest
from fastapi.testclient import TestClient
from backend.src.rag_agent.api.main import app
from backend.src.rag_agent.config.settings import settings
from unittest.mock import patch, MagicMock


@pytest.fixture
def client():
    """Create a test client for the API."""
    return TestClient(app)


class TestAPIIntegration:
    def test_health_endpoint(self, client):
        """Test the health check endpoint."""
        response = client.get("/api/health")
        assert response.status_code == 200

        data = response.json()
        assert "status" in data
        assert "timestamp" in data
        assert "services" in data
        assert isinstance(data["services"], dict)

    def test_query_endpoint_success(self, client):
        """Test the query endpoint with a successful request."""
        query_data = {
            "query": "What are the principles of robotics?"
        }

        # Mock the retrieval tool and agent to avoid external dependencies
        with patch('backend.src.rag_agent.api.endpoints.retrieval_tool') as mock_retrieval, \
             patch('backend.src.rag_agent.api.endpoints.rag_agent') as mock_agent:

            # Mock retrieval tool response
            mock_retrieval.retrieve_context.return_value = [
                {
                    "content": "Robotics combines principles of mechanical engineering, electrical engineering, and computer science.",
                    "source_document": "ch01_introduction",
                    "section": "Chapter 1: Introduction",
                    "similarity_score": 0.85
                }
            ]

            # Mock agent response
            mock_response = MagicMock()
            mock_response.answer = "Robotics combines principles of mechanical engineering, electrical engineering, and computer science."
            mock_response.sources = []
            mock_response.confidence = 0.9
            mock_response.query_id = "test_query_123"
            mock_agent.generate_response.return_value = mock_response

            response = client.post("/api/query", json=query_data)
            assert response.status_code == 200

            data = response.json()
            assert "answer" in data
            assert "sources" in data
            assert "query_id" in data

    def test_query_endpoint_validation_error(self, client):
        """Test the query endpoint with validation errors."""
        # Query too short (empty)
        query_data = {
            "query": ""
        }

        response = client.post("/api/query", json=query_data)
        assert response.status_code == 422  # Validation error from Pydantic

        # Query too long
        long_query = "x" * 1001
        query_data = {
            "query": long_query
        }

        response = client.post("/api/query", json=query_data)
        assert response.status_code == 422  # Validation error from Pydantic

    def test_query_endpoint_with_context(self, client):
        """Test the query endpoint with additional context."""
        query_data = {
            "query": "What are the principles of robotics?",
            "context": "I'm studying for my robotics exam"
        }

        # Mock the retrieval tool and agent
        with patch('backend.src.rag_agent.api.endpoints.retrieval_tool') as mock_retrieval, \
             patch('backend.src.rag_agent.api.endpoints.rag_agent') as mock_agent:

            mock_retrieval.retrieve_context.return_value = [
                {
                    "content": "Robotics combines principles of mechanical engineering.",
                    "source_document": "ch01_introduction",
                    "section": "Chapter 1: Introduction",
                    "similarity_score": 0.8
                }
            ]

            mock_response = MagicMock()
            mock_response.answer = "Robotics combines principles of mechanical engineering."
            mock_response.sources = []
            mock_response.confidence = 0.85
            mock_response.query_id = "test_query_456"
            mock_agent.generate_response.return_value = mock_response

            response = client.post("/api/query", json=query_data)
            assert response.status_code == 200

            data = response.json()
            assert "answer" in data
            assert data["query_id"] == "test_query_456"

    def test_status_endpoint(self, client):
        """Test the status endpoint."""
        # Mock the retrieval tool
        with patch('backend.src.rag_agent.api.endpoints.retrieval_tool') as mock_retrieval:
            mock_retrieval.get_collection_info.return_value = {
                "name": "book_content",
                "vectors_count": 100,
                "indexed_vectors_count": 100
            }

            response = client.get("/api/status")
            assert response.status_code == 200

            data = response.json()
            assert "status" in data
            assert data["status"] == "operational"
            assert "components" in data