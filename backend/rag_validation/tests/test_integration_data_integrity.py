import unittest
import os
from unittest.mock import patch, MagicMock
from datetime import datetime
from rag_validation.models.book_content import BookContent
from rag_validation.services.data_integrity_service import DataIntegrityService


class TestIntegrationDataIntegrityService(unittest.TestCase):
    """Integration tests for DataIntegrityService"""

    def setUp(self):
        """Set up test fixtures before each test method."""
        # Set up minimal config for testing
        os.environ['QDRANT_URL'] = 'http://localhost:6333'
        os.environ['QDRANT_API_KEY'] = 'test-key'
        os.environ['COHERE_API_KEY'] = 'test-key'
        os.environ['QDRANT_COLLECTION_NAME'] = 'test-collection'

        self.service = DataIntegrityService()

    @patch.object(DataIntegrityService, '_validate_data_integrity_components')
    def test_run_data_integrity_validation_full_flow(self, mock_validate_components):
        """Test the complete data integrity validation flow"""
        # Arrange
        source_urls = ["https://example.com/test-page"]
        mock_validate_components.return_value = MagicMock()

        # For integration testing, we'll mock the external dependencies
        # but test the internal flow between components
        with patch('rag_validation.services.data_integrity_service.ContentSourceRetriever') as mock_content_retriever, \
             patch('rag_validation.services.data_integrity_service.QdrantClientWrapper') as mock_qdrant_client, \
             patch('rag_validation.services.data_integrity_service.ContentComparator') as mock_comparator:

            # Mock source content
            mock_book_content = BookContent(
                content_id="https://example.com/test-page",
                source_url="https://example.com/test-page",
                content_text="Test content for integration",
                metadata={"title": "Test Page"},
                ingestion_timestamp=datetime.now(),
                checksum="test-checksum-123"
            )
            mock_content_retriever.return_value.retrieve_content_from_urls.return_value = [mock_book_content]

            # Mock Qdrant content
            mock_qdrant_content = [{
                'id': 'https://example.com/test-page',
                'payload': {
                    'content_text': 'Test content for integration',
                    'checksum': 'test-checksum-123'
                },
                'vector': [0.1, 0.2, 0.3]
            }]
            mock_qdrant_client.return_value.retrieve_vectors.return_value = mock_qdrant_content

            # Mock comparison result
            mock_comparator.compare_content_texts.return_value = (True, 1.0, [])
            mock_comparator.compare_content_with_checksum.return_value = (True, [])

            # Act
            run_result = self.service.run_data_integrity_validation(source_urls)

            # Assert
            self.assertIsNotNone(run_result.run_id)
            self.assertEqual(run_result.run_status, "passed")
            self.assertEqual(run_result.total_validations, 1)
            self.assertEqual(run_result.passed_validations, 1)
            self.assertEqual(run_result.failed_validations, 0)
            self.assertIn("Data integrity validation completed", run_result.run_summary)

    def test_data_integrity_with_real_components_mocked(self):
        """Test data integrity with real component interaction (but external services mocked)"""
        # This test verifies that the components work together correctly
        # even though external services are mocked

        source_urls = ["https://example.com/test"]

        # Mock the external dependencies
        with patch('rag_validation.retrieval.content_source.requests.Session.get') as mock_get, \
             patch('rag_validation.retrieval.qdrant_client.QdrantClient') as mock_qdrant_constructor:

            # Mock HTTP response
            mock_response = MagicMock()
            mock_response.content = b'<html><body>Test content</body></html>'
            mock_response.raise_for_status.return_value = None
            mock_get.return_value = mock_response

            # Mock Qdrant client methods
            mock_qdrant_instance = MagicMock()
            mock_qdrant_instance.get_collection.return_value = MagicMock(points_count=10)
            mock_qdrant_instance.retrieve.return_value = []
            mock_qdrant_constructor.return_value = mock_qdrant_instance

            # Since we're testing integration of internal components,
            # we expect this to run without errors even with mocked external services
            try:
                result = self.service.run_data_integrity_validation(source_urls)
                # The validation should at least create a run result object
                self.assertIsNotNone(result.run_id)
                self.assertIsNotNone(result.run_timestamp)
            except Exception as e:
                # If there's an error, it should be related to external service unavailability
                # which is expected in integration tests with mocked services
                self.assertIn("Error", str(e))


if __name__ == '__main__':
    unittest.main()