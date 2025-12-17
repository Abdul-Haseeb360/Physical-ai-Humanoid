import pytest
from fastapi.testclient import TestClient
from backend.src.rag_agent.api.main import app
from backend.src.rag_agent.api.models import QueryRequest, AgentResponse, HealthStatus
import json
from unittest.mock import patch, MagicMock


@pytest.fixture
def client():
    """Create a test client for the API."""
    return TestClient(app)


class TestOpenAPIContract:
    def test_api_documentation_available(self, client):
        """Test that API documentation is available."""
        response = client.get("/docs")
        assert response.status_code == 200

        response = client.get("/redoc")
        assert response.status_code == 200

    def test_health_response_schema(self, client):
        """Test that health endpoint response matches schema."""
        response = client.get("/api/health")
        assert response.status_code == 200

        data = response.json()

        # Validate basic structure
        assert "status" in data
        assert "timestamp" in data
        assert "services" in data

        # Validate types
        assert isinstance(data["status"], str)
        assert isinstance(data["timestamp"], str)
        assert isinstance(data["services"], dict)

        # Validate status values
        assert data["status"] in ["healthy", "degraded", "unhealthy"]

    def test_query_request_validation(self, client):
        """Test query request validation against schema."""
        # Valid request
        valid_request = {
            "query": "What are the principles of robotics?"
        }

        # Mock the retrieval tool and agent to avoid external dependencies
        with patch('backend.src.rag_agent.api.endpoints.retrieval_tool'), \
             patch('backend.src.rag_agent.api.endpoints.rag_agent') as mock_agent:

            # Mock agent response
            mock_response = MagicMock()
            mock_response.answer = "Robotics combines principles of engineering."
            mock_response.sources = []
            mock_response.confidence = 0.9
            mock_response.query_id = "test_query_123"
            mock_agent.generate_response.return_value = mock_response

            response = client.post("/api/query", json=valid_request)
            assert response.status_code == 200

    def test_query_response_schema(self, client):
        """Test that query response matches schema."""
        query_data = {
            "query": "What are the principles of robotics?"
        }

        # Mock the retrieval tool and agent
        with patch('backend.src.rag_agent.api.endpoints.retrieval_tool'), \
             patch('backend.src.rag_agent.api.endpoints.rag_agent') as mock_agent:

            # Mock agent response
            mock_response = MagicMock()
            mock_response.answer = "Robotics combines principles of engineering."
            mock_response.sources = []
            mock_response.confidence = 0.9
            mock_response.query_id = "test_query_123"
            mock_agent.generate_response.return_value = mock_response

            response = client.post("/api/query", json=query_data)
            assert response.status_code == 200

            data = response.json()

            # Validate required fields in response
            assert "answer" in data
            assert "sources" in data
            assert "query_id" in data
            assert isinstance(data["answer"], str)
            assert isinstance(data["sources"], list)
            if "confidence" in data:
                assert 0.0 <= data["confidence"] <= 1.0

    def test_error_responses(self, client):
        """Test that error responses follow expected format."""
        # Test validation error for empty query
        invalid_request = {"query": ""}
        response = client.post("/api/query", json=invalid_request)
        assert response.status_code in [400, 422]

    def test_openapi_spec_available(self, client):
        """Test that OpenAPI specification is available."""
        response = client.get("/openapi.json")
        assert response.status_code == 200

        spec = response.json()
        assert "openapi" in spec
        assert "info" in spec
        assert "paths" in spec
        assert "/api/query" in spec["paths"]
        assert "/api/health" in spec["paths"]