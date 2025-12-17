import unittest
from unittest.mock import Mock, patch
from datetime import datetime
from rag_validation.services.semantic_relevance_service import SemanticRelevanceService
from rag_validation.utils.metrics import calculate_similarity_score


class TestSemanticRelevanceService(unittest.TestCase):
    """Unit tests for SemanticRelevanceService"""

    def setUp(self):
        """Set up test fixtures before each test method."""
        # Don't initialize the real service in setUp since it will try to connect to real services
        pass

    @patch('rag_validation.services.semantic_relevance_service.CohereEmbedder')
    @patch('rag_validation.services.semantic_relevance_service.QdrantClientWrapper')
    @patch('rag_validation.config.Config.validate')
    def test_validate_semantic_relevance_success(self, mock_config_validate, mock_qdrant_client, mock_cohere_embedder):
        """Test semantic relevance validation when results are relevant"""
        # Mock configuration validation to pass
        mock_config_validate.return_value = []

        # Create a new service instance with mocked config
        service = SemanticRelevanceService.__new__(SemanticRelevanceService)  # Create without calling __init__
        service.qdrant_client = mock_qdrant_client.return_value
        service.embedder = mock_cohere_embedder.return_value

        # Arrange
        query_text = "What is machine learning?"
        expected_topic = "machine learning"
        top_k = 3

        # Mock embedding generation
        mock_cohere_embedder.return_value.embed_query.return_value = [0.1, 0.2, 0.3, 0.4]

        # Mock search results with relevant content
        mock_search_results = [
            {
                'id': 'doc1',
                'score': 0.9,
                'payload': {'content_text': 'Machine learning is a subset of AI that focuses on algorithms...'}
            },
            {
                'id': 'doc2',
                'score': 0.8,
                'payload': {'content_text': 'Deep learning models are part of machine learning...'}
            },
            {
                'id': 'doc3',
                'score': 0.75,
                'payload': {'content_text': 'Supervised learning is a type of machine learning...'}
            }
        ]
        mock_qdrant_client.return_value.search_vectors.return_value = mock_search_results

        # Act
        result = service.validate_semantic_relevance(
            query_text=query_text,
            expected_topic=expected_topic,
            top_k=top_k,
            relevance_threshold=0.5
        )

        # Assert
        self.assertEqual(result.result_status, "passed")
        self.assertEqual(result.validation_type, "relevance")
        self.assertGreater(result.confidence_score, 0.5)  # Should have good relevance
        self.assertEqual(result.metrics['total_tests'], 3)  # 3 results
        self.assertGreater(result.metrics['passed_tests'], 0)  # At least some passed

    @patch('rag_validation.services.semantic_relevance_service.CohereEmbedder')
    @patch('rag_validation.services.semantic_relevance_service.QdrantClientWrapper')
    @patch('rag_validation.config.Config.validate')
    def test_validate_semantic_relevance_low_relevance(self, mock_config_validate, mock_qdrant_client, mock_cohere_embedder):
        """Test semantic relevance validation when results are not relevant"""
        # Mock configuration validation to pass
        mock_config_validate.return_value = []

        # Create a new service instance with mocked config
        service = SemanticRelevanceService.__new__(SemanticRelevanceService)  # Create without calling __init__
        service.qdrant_client = mock_qdrant_client.return_value
        service.embedder = mock_cohere_embedder.return_value

        # Arrange
        query_text = "What is quantum physics?"
        expected_topic = "quantum physics"
        top_k = 2

        # Mock embedding generation
        mock_cohere_embedder.return_value.embed_query.return_value = [0.1, 0.2, 0.3, 0.4]

        # Mock search results with irrelevant content
        mock_search_results = [
            {
                'id': 'doc1',
                'score': 0.9,
                'payload': {'content_text': 'This document is about cooking recipes...'}
            },
            {
                'id': 'doc2',
                'score': 0.8,
                'payload': {'content_text': 'How to plant a garden...'}
            }
        ]
        mock_qdrant_client.return_value.search_vectors.return_value = mock_search_results

        # Act
        result = service.validate_semantic_relevance(
            query_text=query_text,
            expected_topic=expected_topic,
            top_k=top_k,
            relevance_threshold=0.7
        )

        # Assert
        self.assertEqual(result.result_status, "failed")
        self.assertLess(result.confidence_score, 0.7)  # Should have low relevance
        self.assertTrue(len(result.discrepancies) > 0)
        # Check that discrepancies include low relevance issues
        low_relevance_found = any(d['type'] == 'low_relevance' for d in result.discrepancies)
        self.assertTrue(low_relevance_found)

    @patch('rag_validation.services.semantic_relevance_service.CohereEmbedder')
    @patch('rag_validation.services.semantic_relevance_service.QdrantClientWrapper')
    @patch('rag_validation.config.Config.validate')
    def test_validate_semantic_relevance_no_results(self, mock_config_validate, mock_qdrant_client, mock_cohere_embedder):
        """Test semantic relevance validation when no results are returned"""
        # Mock configuration validation to pass
        mock_config_validate.return_value = []

        # Create a new service instance with mocked config
        service = SemanticRelevanceService.__new__(SemanticRelevanceService)  # Create without calling __init__
        service.qdrant_client = mock_qdrant_client.return_value
        service.embedder = mock_cohere_embedder.return_value

        # Arrange
        query_text = "What is a non-existent topic?"
        expected_topic = "non-existent topic"

        # Mock embedding generation
        mock_cohere_embedder.return_value.embed_query.return_value = [0.1, 0.2, 0.3, 0.4]

        # Mock empty search results
        mock_qdrant_client.return_value.search_vectors.return_value = []

        # Act
        result = service.validate_semantic_relevance(
            query_text=query_text,
            expected_topic=expected_topic
        )

        # Assert
        self.assertEqual(result.result_status, "failed")
        self.assertEqual(result.confidence_score, 0.0)
        self.assertTrue(len(result.discrepancies) > 0)
        no_results_found = any(d['type'] == 'no_results' for d in result.discrepancies)
        self.assertTrue(no_results_found)

    @patch('rag_validation.services.semantic_relevance_service.CohereEmbedder')
    @patch('rag_validation.services.semantic_relevance_service.QdrantClientWrapper')
    @patch('rag_validation.config.Config.validate')
    def test_validate_semantic_relevance_embedding_failure(self, mock_config_validate, mock_qdrant_client, mock_cohere_embedder):
        """Test semantic relevance validation when embedding generation fails"""
        # Mock configuration validation to pass
        mock_config_validate.return_value = []

        # Create a new service instance with mocked config
        service = SemanticRelevanceService.__new__(SemanticRelevanceService)  # Create without calling __init__
        service.qdrant_client = mock_qdrant_client.return_value
        service.embedder = mock_cohere_embedder.return_value

        # Arrange
        query_text = "Test query"

        # Mock embedding generation failure
        mock_cohere_embedder.return_value.embed_query.return_value = []

        # Act
        result = service.validate_semantic_relevance(query_text=query_text)

        # Assert
        self.assertEqual(result.result_status, "failed")
        self.assertEqual(result.confidence_score, 0.0)
        self.assertTrue(len(result.discrepancies) > 0)
        embedding_error_found = any(d['type'] == 'embedding_error' for d in result.discrepancies)
        self.assertTrue(embedding_error_found)


if __name__ == '__main__':
    unittest.main()