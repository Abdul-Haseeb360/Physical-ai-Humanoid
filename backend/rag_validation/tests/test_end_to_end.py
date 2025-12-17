import unittest
from unittest.mock import Mock, patch
from rag_validation.services.validation_orchestrator import ValidationOrchestrator


class TestEndToEndValidationService(unittest.TestCase):
    """Unit tests for ValidationOrchestrator (End-to-End Validation)"""

    def setUp(self):
        """Set up test fixtures before each test method."""
        self.orchestrator = ValidationOrchestrator()

    @patch('rag_validation.services.validation_orchestrator.DataIntegrityService')
    @patch('rag_validation.services.validation_orchestrator.SemanticRelevanceService')
    def test_run_end_to_end_validation_success(self, mock_relevance_service, mock_integrity_service):
        """Test end-to-end validation when all components succeed"""
        # Arrange
        source_urls = ["https://example.com/page1"]
        query_texts = ["What is this about?"]

        # Mock data integrity service result
        mock_integrity_result = Mock()
        mock_integrity_result.run_status = "passed"
        mock_integrity_result.run_id = "integrity-test-123"
        mock_integrity_service.return_value.run_data_integrity_validation.return_value = mock_integrity_result

        # Mock semantic relevance service result
        mock_relevance_result = Mock()
        mock_relevance_result.result_status = "passed"
        mock_relevance_result.validation_id = "relevance-test-456"
        mock_relevance_service.return_value.run_semantic_relevance_validation.return_value = mock_relevance_result

        # Act
        result = self.orchestrator.run_end_to_end_validation(
            source_urls=source_urls,
            query_texts=query_texts
        )

        # Assert
        self.assertIsNotNone(result.run_id)
        self.assertIn("completed", result.run_status)  # Could be "completed" or "partial" but not "failed"
        self.assertEqual(result.total_validations, 2)  # 1 integrity + 1 relevance
        self.assertGreaterEqual(result.passed_validations, 1)

    @patch('rag_validation.services.validation_orchestrator.DataIntegrityService')
    @patch('rag_validation.services.validation_orchestrator.SemanticRelevanceService')
    def test_run_end_to_end_validation_with_failures(self, mock_relevance_service, mock_integrity_service):
        """Test end-to-end validation when some components fail"""
        # Arrange
        source_urls = ["https://example.com/page1"]
        query_texts = ["What is this about?"]

        # Mock data integrity service result (failure)
        mock_integrity_result = Mock()
        mock_integrity_result.run_status = "failed"
        mock_integrity_result.run_id = "integrity-test-123"
        mock_integrity_service.return_value.run_data_integrity_validation.return_value = mock_integrity_result

        # Mock semantic relevance service result (success)
        mock_relevance_result = Mock()
        mock_relevance_result.result_status = "passed"
        mock_relevance_result.validation_id = "relevance-test-456"
        mock_relevance_service.return_value.run_semantic_relevance_validation.return_value = mock_relevance_result

        # Act
        result = self.orchestrator.run_end_to_end_validation(
            source_urls=source_urls,
            query_texts=query_texts
        )

        # Assert
        self.assertIsNotNone(result.run_id)
        # With one failure, the status should be "partial" not "completed"
        self.assertIn(result.run_status, ["partial", "failed"])
        self.assertEqual(result.total_validations, 2)  # 1 integrity + 1 relevance
        self.assertEqual(result.passed_validations, 1)  # Only relevance passed
        self.assertEqual(result.failed_validations, 1)  # Integrity failed

    @patch('rag_validation.services.validation_orchestrator.DataIntegrityService')
    @patch('rag_validation.services.validation_orchestrator.SemanticRelevanceService')
    def test_run_end_to_end_validation_all_failures(self, mock_relevance_service, mock_integrity_service):
        """Test end-to-end validation when all components fail"""
        # Arrange
        source_urls = ["https://example.com/page1"]
        query_texts = ["What is this about?"]

        # Mock both services to return failures
        mock_integrity_result = Mock()
        mock_integrity_result.run_status = "failed"
        mock_integrity_result.run_id = "integrity-test-123"
        mock_integrity_service.return_value.run_data_integrity_validation.return_value = mock_integrity_result

        mock_relevance_result = Mock()
        mock_relevance_result.result_status = "failed"
        mock_relevance_result.validation_id = "relevance-test-456"
        mock_relevance_service.return_value.run_semantic_relevance_validation.return_value = mock_relevance_result

        # Act
        result = self.orchestrator.run_end_to_end_validation(
            source_urls=source_urls,
            query_texts=query_texts
        )

        # Assert
        self.assertIsNotNone(result.run_id)
        self.assertEqual(result.total_validations, 2)
        self.assertEqual(result.passed_validations, 0)
        self.assertEqual(result.failed_validations, 2)
        # If all validations fail, the overall status should be "failed"
        self.assertEqual(result.run_status, "failed")

    @patch('rag_validation.services.validation_orchestrator.DataIntegrityService')
    @patch('rag_validation.services.validation_orchestrator.SemanticRelevanceService')
    def test_run_end_to_end_validation_exception_handling(self, mock_relevance_service, mock_integrity_service):
        """Test end-to-end validation handles exceptions properly"""
        # Arrange
        source_urls = ["https://example.com/page1"]
        query_texts = ["What is this about?"]

        # Make one service throw an exception
        mock_integrity_service.return_value.run_data_integrity_validation.side_effect = Exception("Service error")

        # Act
        result = self.orchestrator.run_end_to_end_validation(
            source_urls=source_urls,
            query_texts=query_texts
        )

        # Assert
        self.assertIsNotNone(result.run_id)
        self.assertEqual(result.run_status, "failed")
        self.assertIn("error", result.run_summary.lower())


if __name__ == '__main__':
    unittest.main()