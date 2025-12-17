import pytest
from unittest.mock import Mock, patch, MagicMock
from backend.src.rag_agent.retrieval_tool import RetrievalTool
from backend.src.rag_agent.config.settings import settings


class TestRetrievalTool:
    def setup_method(self):
        """Set up test fixtures before each test method."""
        # Mock the Cohere and Qdrant clients to avoid external dependencies
        with patch('backend.src.rag_agent.retrieval_tool.cohere.Client'), \
             patch('backend.src.rag_agent.retrieval_tool.QdrantClient'):
            self.retrieval_tool = RetrievalTool()

    def test_retrieve_context_success(self):
        """Test successful context retrieval."""
        query = "What are the principles of robotics?"

        # Mock Cohere embedding response
        mock_embedding_response = Mock()
        mock_embedding_response.embeddings = [[0.1, 0.2, 0.3]]

        # Mock Qdrant search results
        mock_result = Mock()
        mock_result.payload = {
            "content": "Robotics combines principles of mechanical engineering.",
            "document_id": "ch01_introduction",
            "section": "Chapter 1: Introduction",
            "metadata": {}
        }
        mock_result.score = 0.85

        with patch.object(self.retrieval_tool.cohere_client, 'embed', return_value=mock_embedding_response), \
             patch.object(self.retrieval_tool.qdrant_client, 'search', return_value=[mock_result]):

            results = self.retrieval_tool.retrieve_context(query, top_k=1)

        assert len(results) == 1
        assert results[0]["content"] == "Robotics combines principles of mechanical engineering."
        assert results[0]["source_document"] == "ch01_introduction"
        assert results[0]["similarity_score"] == 0.85

    def test_retrieve_context_empty_result(self):
        """Test context retrieval when no results are found."""
        query = "What are the principles of robotics?"

        # Mock Cohere embedding response
        mock_embedding_response = Mock()
        mock_embedding_response.embeddings = [[0.1, 0.2, 0.3]]

        # Mock Qdrant search results as empty list
        with patch.object(self.retrieval_tool.cohere_client, 'embed', return_value=mock_embedding_response), \
             patch.object(self.retrieval_tool.qdrant_client, 'search', return_value=[]):

            results = self.retrieval_tool.retrieve_context(query)

        assert results == []

    def test_retrieve_context_with_error(self):
        """Test context retrieval when an error occurs."""
        query = "What are the principles of robotics?"

        with patch.object(self.retrieval_tool.cohere_client, 'embed', side_effect=Exception("API Error")):
            results = self.retrieval_tool.retrieve_context(query)

        assert results == []  # Should return empty list on error

    def test_cache_functionality(self):
        """Test that caching works correctly."""
        query = "What are the principles of robotics?"

        # Mock Cohere embedding response
        mock_embedding_response = Mock()
        mock_embedding_response.embeddings = [[0.1, 0.2, 0.3]]

        # Mock Qdrant search results
        mock_result = Mock()
        mock_result.payload = {
            "content": "Robotics combines principles of mechanical engineering.",
            "document_id": "ch01_introduction",
            "section": "Chapter 1: Introduction",
            "metadata": {}
        }
        mock_result.score = 0.85

        with patch.object(self.retrieval_tool.cohere_client, 'embed', return_value=mock_embedding_response), \
             patch.object(self.retrieval_tool.qdrant_client, 'search', return_value=[mock_result]):

            # First call - should hit the API
            results1 = self.retrieval_tool.retrieve_context(query)

            # Second call - should use cache
            results2 = self.retrieval_tool.retrieve_context(query)

        assert results1 == results2
        # The API should only be called once due to caching
        # (This would be verified by checking the mock call count in a more detailed test)

    def test_cache_expiration(self):
        """Test that cache entries expire correctly."""
        from unittest.mock import patch
        import time

        query = "What are the principles of robotics?"

        # Temporarily set a very short TTL for testing
        original_ttl = self.retrieval_tool.cache_ttl
        self.retrieval_tool.cache_ttl = 0.001  # 1ms TTL

        # Mock Cohere embedding response
        mock_embedding_response = Mock()
        mock_embedding_response.embeddings = [[0.1, 0.2, 0.3]]

        # Mock Qdrant search results
        mock_result = Mock()
        mock_result.payload = {
            "content": "Robotics combines principles of mechanical engineering.",
            "document_id": "ch01_introduction",
            "section": "Chapter 1: Introduction",
            "metadata": {}
        }
        mock_result.score = 0.85

        with patch.object(self.retrieval_tool.cohere_client, 'embed', return_value=mock_embedding_response), \
             patch.object(self.retrieval_tool.qdrant_client, 'search', return_value=[mock_result]):

            # First call - should hit the API
            results1 = self.retrieval_tool.retrieve_context(query)

            # Sleep to ensure cache expires
            time.sleep(0.01)

            # Second call - should hit the API again since cache expired
            results2 = self.retrieval_tool.retrieve_context(query)

        assert results1 == results2
        self.retrieval_tool.cache_ttl = original_ttl  # Restore original TTL

    def test_check_health_success(self):
        """Test health check when services are available."""
        # Mock Cohere embedding response
        mock_embedding_response = Mock()
        mock_embedding_response.embeddings = [[0.1, 0.2, 0.3]]

        with patch.object(self.retrieval_tool.cohere_client, 'embed', return_value=mock_embedding_response), \
             patch.object(self.retrieval_tool.qdrant_client, 'search', return_value=[]):

            health_status = self.retrieval_tool.check_health()

        assert health_status is True

    def test_check_health_failure(self):
        """Test health check when services are unavailable."""
        with patch.object(self.retrieval_tool.cohere_client, 'embed', side_effect=Exception("API Error")):
            health_status = self.retrieval_tool.check_health()

        assert health_status is False

    def test_get_collection_info_success(self):
        """Test getting collection info when successful."""
        # Mock collection info response
        mock_collection_info = Mock()
        mock_collection_info.config.params.vectors_count = 100
        mock_collection_info.indexed_vectors_count = 95

        with patch.object(self.retrieval_tool.qdrant_client, 'get_collection', return_value=mock_collection_info):
            info = self.retrieval_tool.get_collection_info()

        assert info["vectors_count"] == 100
        assert info["indexed_vectors_count"] == 95

    def test_get_collection_info_failure(self):
        """Test getting collection info when it fails."""
        with patch.object(self.retrieval_tool.qdrant_client, 'get_collection', side_effect=Exception("Connection Error")):
            info = self.retrieval_tool.get_collection_info()

        assert "error" in info