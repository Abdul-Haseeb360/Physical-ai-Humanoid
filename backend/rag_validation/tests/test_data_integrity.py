import unittest
from unittest.mock import Mock, patch
from datetime import datetime
from rag_validation.models.book_content import BookContent
from rag_validation.services.data_integrity_service import DataIntegrityService
from rag_validation.utils.content_comparator import ContentComparator


class TestDataIntegrityService(unittest.TestCase):
    """Unit tests for DataIntegrityService"""

    def setUp(self):
        """Set up test fixtures before each test method."""
        # Don't initialize the real service in setUp since it will try to connect to real services
        pass

    @patch('rag_validation.services.data_integrity_service.ContentSourceRetriever')
    @patch('rag_validation.services.data_integrity_service.QdrantClientWrapper')
    @patch('rag_validation.config.Config.validate')
    def test_validate_data_integrity_success(self, mock_config_validate, mock_qdrant_client, mock_content_retriever):
        """Test data integrity validation when content matches"""
        # Mock configuration validation to pass
        mock_config_validate.return_value = []

        # Create a new service instance with mocked config
        service = DataIntegrityService.__new__(DataIntegrityService)  # Create without calling __init__
        service.qdrant_client = mock_qdrant_client.return_value
        service.content_retriever = mock_content_retriever.return_value
        service.comparator = ContentComparator()

        # Arrange
        source_urls = ["https://example.com/page1"]

        # Mock source content
        mock_book_content = BookContent(
            content_id="https://example.com/page1",
            source_url="https://example.com/page1",
            content_text="Sample content for testing",
            metadata={"title": "Test Page"},
            ingestion_timestamp=datetime.now(),
            checksum="abc123"
        )
        mock_content_retriever.return_value.retrieve_content_from_urls.return_value = [mock_book_content]

        # Mock Qdrant content
        mock_qdrant_content = [{
            'id': 'https://example.com/page1',
            'payload': {
                'content_text': 'Sample content for testing',
                'checksum': 'abc123'
            }
        }]
        mock_qdrant_client.return_value.retrieve_vectors.return_value = mock_qdrant_content

        # Act
        result = service.validate_data_integrity(source_urls)

        # Assert
        self.assertEqual(result.result_status, "passed")
        self.assertEqual(result.validation_type, "integrity")
        self.assertGreater(result.confidence_score, 0.8)  # Should be high for matching content

    @patch('rag_validation.services.data_integrity_service.ContentSourceRetriever')
    @patch('rag_validation.services.data_integrity_service.QdrantClientWrapper')
    @patch('rag_validation.config.Config.validate')
    def test_validate_data_integrity_content_mismatch(self, mock_config_validate, mock_qdrant_client, mock_content_retriever):
        """Test data integrity validation when content doesn't match"""
        # Mock configuration validation to pass
        mock_config_validate.return_value = []

        # Create a new service instance with mocked config
        service = DataIntegrityService.__new__(DataIntegrityService)  # Create without calling __init__
        service.qdrant_client = mock_qdrant_client.return_value
        service.content_retriever = mock_content_retriever.return_value
        service.comparator = ContentComparator()

        # Arrange
        source_urls = ["https://example.com/page1"]

        # Mock source content
        mock_book_content = BookContent(
            content_id="https://example.com/page1",
            source_url="https://example.com/page1",
            content_text="Original content",
            metadata={"title": "Test Page"},
            ingestion_timestamp=datetime.now(),
            checksum="abc123"
        )
        mock_content_retriever.return_value.retrieve_content_from_urls.return_value = [mock_book_content]

        # Mock Qdrant content with different text
        mock_qdrant_content = [{
            'id': 'https://example.com/page1',
            'payload': {
                'content_text': 'Different content',
                'checksum': 'def456'
            }
        }]
        mock_qdrant_client.return_value.retrieve_vectors.return_value = mock_qdrant_content

        # Act
        result = service.validate_data_integrity(source_urls)

        # Assert
        self.assertEqual(result.result_status, "failed")
        self.assertLess(result.confidence_score, 0.8)  # Should be low for mismatched content
        self.assertTrue(len(result.discrepancies) > 0)
        # Check that discrepancies include content mismatch
        content_mismatch_found = any(d['type'] == 'content_mismatch' for d in result.discrepancies)
        self.assertTrue(content_mismatch_found)

    @patch('rag_validation.services.data_integrity_service.ContentSourceRetriever')
    @patch('rag_validation.services.data_integrity_service.QdrantClientWrapper')
    @patch('rag_validation.config.Config.validate')
    def test_validate_data_integrity_missing_in_qdrant(self, mock_config_validate, mock_qdrant_client, mock_content_retriever):
        """Test data integrity validation when content is missing in Qdrant"""
        # Mock configuration validation to pass
        mock_config_validate.return_value = []

        # Create a new service instance with mocked config
        service = DataIntegrityService.__new__(DataIntegrityService)  # Create without calling __init__
        service.qdrant_client = mock_qdrant_client.return_value
        service.content_retriever = mock_content_retriever.return_value
        service.comparator = ContentComparator()

        # Arrange
        source_urls = ["https://example.com/page1"]

        # Mock source content
        mock_book_content = BookContent(
            content_id="https://example.com/page1",
            source_url="https://example.com/page1",
            content_text="Sample content for testing",
            metadata={"title": "Test Page"},
            ingestion_timestamp=datetime.now(),
            checksum="abc123"
        )
        mock_content_retriever.return_value.retrieve_content_from_urls.return_value = [mock_book_content]

        # Mock empty Qdrant content (content not found)
        mock_qdrant_client.return_value.retrieve_vectors.return_value = []

        # Act
        result = service.validate_data_integrity(source_urls)

        # Assert
        self.assertEqual(result.result_status, "failed")
        self.assertEqual(result.confidence_score, 0.0)
        self.assertTrue(len(result.discrepancies) > 0)
        # Check that discrepancies include missing content
        missing_found = any(d['type'] == 'missing_in_qdrant' for d in result.discrepancies)
        self.assertTrue(missing_found)

    @patch('rag_validation.config.Config.validate')
    def test_validate_data_integrity_no_source_content(self, mock_config_validate):
        """Test data integrity validation when no source content is retrieved"""
        # Mock configuration validation to pass
        mock_config_validate.return_value = []

        # Create a new service instance with mocked config
        service = DataIntegrityService.__new__(DataIntegrityService)  # Create without calling __init__
        service.qdrant_client = Mock()
        service.content_retriever = Mock()
        service.comparator = ContentComparator()

        # Arrange
        source_urls = []

        # Act
        result = service.validate_data_integrity(source_urls)

        # Assert
        self.assertEqual(result.result_status, "failed")
        self.assertEqual(result.confidence_score, 0.0)
        self.assertTrue(len(result.discrepancies) > 0)
        error_found = any(d['type'] == 'input_validation_error' for d in result.discrepancies)
        self.assertTrue(error_found)


if __name__ == '__main__':
    unittest.main()