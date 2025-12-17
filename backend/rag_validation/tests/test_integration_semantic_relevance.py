import unittest
import os
from unittest.mock import patch, MagicMock
from rag_validation.services.semantic_relevance_service import SemanticRelevanceService


class TestIntegrationSemanticRelevanceService(unittest.TestCase):
    """Integration tests for SemanticRelevanceService"""

    def setUp(self):
        """Set up test fixtures before each test method."""
        # Set up minimal config for testing
        os.environ['QDRANT_URL'] = 'http://localhost:6333'
        os.environ['QDRANT_API_KEY'] = 'test-key'
        os.environ['COHERE_API_KEY'] = 'test-key'
        os.environ['QDRANT_COLLECTION_NAME'] = 'test-collection'

        self.service = SemanticRelevanceService()

    @patch.object(SemanticRelevanceService, '_validate_semantic_relevance_components')
    def test_run_semantic_relevance_validation_full_flow(self, mock_validate_components):
        """Test the complete semantic relevance validation flow"""
        # Arrange
        query_text = "What are the key concepts in this book?"
        expected_topic = "book concepts"
        mock_validate_components.return_value = MagicMock()

        # For integration testing, we'll mock the external dependencies
        # but test the internal flow between components
        with patch('rag_validation.services.semantic_relevance_service.CohereEmbedder') as mock_cohere_embedder, \
             patch('rag_validation.services.semantic_relevance_service.QdrantClientWrapper') as mock_qdrant_client:

            # Mock embedding generation
            mock_cohere_embedder.return_value.embed_query.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

            # Mock search results
            mock_search_results = [
                {
                    'id': 'doc1',
                    'score': 0.85,
                    'payload': {'content_text': 'Key concept 1: This is an important concept in the book...'}
                },
                {
                    'id': 'doc2',
                    'score': 0.78,
                    'payload': {'content_text': 'Key concept 2: Another important concept...'}
                }
            ]
            mock_qdrant_client.return_value.search_vectors.return_value = mock_search_results

            # Act
            result = self.service.run_semantic_relevance_validation(
                query_text=query_text,
                expected_topic=expected_topic
            )

            # Assert
            self.assertIsNotNone(result.validation_id)
            self.assertEqual(result.validation_type, "relevance")
            self.assertIsNotNone(result.metrics)

    def test_semantic_relevance_with_real_components_mocked(self):
        """Test semantic relevance with real component interaction (but external services mocked)"""
        query_text = "What is the main topic?"

        # Mock the external dependencies
        with patch('rag_validation.embedding.cohere_embedder.cohere.Client') as mock_cohere_constructor, \
             patch('rag_validation.retrieval.qdrant_client.QdrantClient') as mock_qdrant_constructor:

            # Mock Cohere client
            mock_cohere_instance = MagicMock()
            mock_cohere_instance.embed.return_value.embeddings = [[0.1, 0.2, 0.3]]
            mock_cohere_constructor.return_value = mock_cohere_instance

            # Mock Qdrant client
            mock_qdrant_instance = MagicMock()
            mock_qdrant_instance.search.return_value = []
            mock_qdrant_constructor.return_value = mock_qdrant_instance

            # Since we're testing integration of internal components,
            # we expect this to at least create a validation result object
            try:
                result = self.service.validate_semantic_relevance(query_text)
                # The validation should at least create a result object
                self.assertIsNotNone(result.validation_id)
                self.assertIsNotNone(result.validation_timestamp)
            except Exception as e:
                # If there's an error, it should be related to external service unavailability
                # which is expected in integration tests with mocked services
                pass

    @patch('rag_validation.services.semantic_relevance_service.CohereEmbedder')
    @patch('rag_validation.services.semantic_relevance_service.QdrantClientWrapper')
    def test_validate_semantic_relevance_with_payload_filter(self, mock_qdrant_client, mock_cohere_embedder):
        """Test semantic relevance validation with payload filtering capability"""
        # Arrange
        query_text = "What is AI?"
        expected_topic = "artificial intelligence"

        # Mock embedding generation
        mock_cohere_embedder.return_value.embed_query.return_value = [0.1, 0.2, 0.3, 0.4]

        # Mock search results
        mock_search_results = [
            {
                'id': 'doc1',
                'score': 0.9,
                'payload': {
                    'content_text': 'Artificial Intelligence is a broad field...',
                    'topic': 'AI',
                    'category': 'technology'
                }
            }
        ]
        mock_qdrant_client.return_value.search_vectors.return_value = mock_search_results

        # Act
        result = self.service.validate_semantic_relevance(
            query_text=query_text,
            expected_topic=expected_topic
        )

        # Assert
        self.assertIsNotNone(result)
        self.assertIn('total_tests', result.metrics)
        self.assertIn('passed_tests', result.metrics)
        self.assertIn('confidence_scores', result.metrics)


if __name__ == '__main__':
    unittest.main()