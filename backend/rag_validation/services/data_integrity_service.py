from typing import List, Dict, Any
from datetime import datetime
import time
from rag_validation.models.book_content import BookContent
from rag_validation.models.validation_models import ValidationResult, ValidationRun, ValidationMetrics
from rag_validation.retrieval.qdrant_client import QdrantClientWrapper
from rag_validation.retrieval.content_source import ContentSourceRetriever
from rag_validation.utils.content_comparator import ContentComparator
from rag_validation.utils.metrics import calculate_validation_metrics, calculate_execution_time
from rag_validation.utils.logger import validation_logger
from rag_validation.config import Config


class DataIntegrityService:
    """Service for validating data integrity in the RAG pipeline"""

    def __init__(self):
        # Validate configuration before initializing services
        config_errors = Config.validate()
        if config_errors:
            raise ValueError(f"Configuration errors: {', '.join(config_errors)}")

        self.qdrant_client = QdrantClientWrapper()
        self.content_retriever = ContentSourceRetriever()
        self.comparator = ContentComparator()

    def validate_data_integrity(
        self,
        source_urls: List[str],
        threshold: float = 0.8
    ) -> ValidationResult:
        """
        Validate that the RAG ingestion pipeline correctly preserves book content
        from the Docusaurus site to the Qdrant vector database
        """
        # Input validation
        if not source_urls or not isinstance(source_urls, list):
            validation_logger.error("Invalid source_urls provided for data integrity validation")
            return ValidationResult(
                validation_id=f"integrity-{int(datetime.now().timestamp())}",
                validation_timestamp=datetime.now(),
                source_content_id="unknown",
                validation_type="integrity",
                result_status="failed",
                metrics={"error": "Invalid source_urls: must be a non-empty list of strings"},
                discrepancies=[{"type": "input_validation_error", "message": "source_urls must be a non-empty list of strings"}],
                confidence_score=0.0
            )

        # Sanitize and validate URLs
        sanitized_urls = []
        for url in source_urls:
            if isinstance(url, str) and url.strip():
                # Basic URL format validation
                if url.strip().startswith(('http://', 'https://')):
                    sanitized_urls.append(url.strip())
                else:
                    validation_logger.warning(f"Invalid URL format skipped: {url}")

        if not sanitized_urls:
            validation_logger.error("No valid URLs provided for data integrity validation")
            return ValidationResult(
                validation_id=f"integrity-{int(datetime.now().timestamp())}",
                validation_timestamp=datetime.now(),
                source_content_id="unknown",
                validation_type="integrity",
                result_status="failed",
                metrics={"error": "No valid URLs provided"},
                discrepancies=[{"type": "input_validation_error", "message": "No valid URLs provided"}],
                confidence_score=0.0
            )

        # Validate threshold
        if not isinstance(threshold, (int, float)) or not 0 <= threshold <= 1:
            validation_logger.error(f"Invalid threshold value: {threshold}")
            return ValidationResult(
                validation_id=f"integrity-{int(datetime.now().timestamp())}",
                validation_timestamp=datetime.now(),
                source_content_id="unknown",
                validation_type="integrity",
                result_status="failed",
                metrics={"error": "Invalid threshold: must be a number between 0 and 1"},
                discrepancies=[{"type": "input_validation_error", "message": "threshold must be between 0 and 1"}],
                confidence_score=0.0
            )

        start_time = datetime.now()
        validation_id = f"integrity-{int(start_time.timestamp())}"

        try:
            # Step 1: Retrieve content from source
            validation_logger.info(f"Starting data integrity validation: {validation_id}")
            source_contents = self.content_retriever.retrieve_content_from_urls(sanitized_urls)

            if not source_contents:
                validation_logger.error(f"No source content retrieved for validation {validation_id}")
                return ValidationResult(
                    validation_id=validation_id,
                    validation_timestamp=start_time,
                    source_content_id="unknown",
                    validation_type="integrity",
                    result_status="failed",
                    metrics={"error": "No source content retrieved"},
                    discrepancies=[{"type": "no_source_content", "message": "Failed to retrieve any source content"}],
                    confidence_score=0.0
                )

            # Step 2: Retrieve corresponding content from Qdrant
            source_ids = [content.content_id for content in source_contents]
            qdrant_contents = self.qdrant_client.retrieve_vectors(source_ids)

            # Step 3: Compare source and Qdrant content
            discrepancies = []
            passed_checks = 0
            total_checks = len(source_contents)

            for source_content in source_contents:
                # Find corresponding content in Qdrant
                qdrant_content = None
                for q_content in qdrant_contents:
                    if q_content['id'] == source_content.content_id:
                        qdrant_content = q_content
                        break

                if not qdrant_content:
                    discrepancies.append({
                        "type": "missing_in_qdrant",
                        "content_id": source_content.content_id,
                        "message": f"Content with ID {source_content.content_id} not found in Qdrant"
                    })
                    continue

                # Compare content texts
                is_match, similarity_score, content_discrepancies = self.comparator.compare_content_texts(
                    source_content.content_text,
                    qdrant_content['payload'].get('content_text', ''),
                    threshold
                )

                if content_discrepancies:
                    discrepancies.extend([
                        {**d, "content_id": source_content.content_id} for d in content_discrepancies
                    ])

                # Also check checksums if available
                expected_checksum = source_content.checksum
                qdrant_checksum = qdrant_content['payload'].get('checksum')
                if expected_checksum and qdrant_checksum:
                    if expected_checksum != qdrant_checksum:
                        discrepancies.append({
                            "type": "checksum_mismatch",
                            "content_id": source_content.content_id,
                            "expected_checksum": expected_checksum,
                            "actual_checksum": qdrant_checksum
                        })

                if is_match and not any(d for d in content_discrepancies if d['type'] == 'content_mismatch'):
                    passed_checks += 1

            # Calculate metrics
            execution_time = (datetime.now() - start_time).total_seconds()
            success_rate = passed_checks / total_checks if total_checks > 0 else 0

            # Determine overall status
            status = "passed" if success_rate >= threshold else "failed"

            # Create validation result
            result = ValidationResult(
                validation_id=validation_id,
                validation_timestamp=start_time,
                source_content_id=source_ids[0] if source_ids else "unknown",
                validation_type="integrity",
                result_status=status,
                metrics=calculate_validation_metrics(
                    total_tests=total_checks,
                    passed_tests=passed_checks,
                    execution_time=execution_time,
                    discrepancies=discrepancies
                ),
                discrepancies=discrepancies,
                confidence_score=success_rate
            )

            validation_logger.log_validation_result(
                validation_id, status, {
                    "total_checks": total_checks,
                    "passed_checks": passed_checks,
                    "discrepancies": len(discrepancies),
                    "execution_time": execution_time
                }
            )

            return result

        except Exception as e:
            error_time = datetime.now()
            validation_logger.error(f"Error during data integrity validation {validation_id}: {str(e)}")
            return ValidationResult(
                validation_id=validation_id,
                validation_timestamp=start_time,
                source_content_id="unknown",
                validation_type="integrity",
                result_status="failed",
                metrics={"error": str(e), "execution_time": (error_time - start_time).total_seconds()},
                discrepancies=[{"type": "validation_error", "message": str(e)}],
                confidence_score=0.0
            )

    def run_data_integrity_validation(self, source_urls: List[str], threshold: float = 0.8) -> ValidationRun:
        """
        Run a complete data integrity validation run
        """
        run_start_time = datetime.now()
        run_id = f"integrity-run-{int(run_start_time.timestamp())}"

        validation_logger.info(f"Starting data integrity validation run: {run_id}")

        # Perform the validation
        result = self.validate_data_integrity(source_urls, threshold)

        # Calculate run metrics
        total_validations = 1  # For this simple case, just one validation
        passed_validations = 1 if result.result_status == "passed" else 0
        failed_validations = 1 - passed_validations

        run = ValidationRun(
            run_id=run_id,
            run_timestamp=run_start_time,
            run_status=result.result_status,
            total_validations=total_validations,
            passed_validations=passed_validations,
            failed_validations=failed_validations,
            run_summary=f"Data integrity validation completed with status: {result.result_status}",
            execution_details={
                "source_urls_count": len(source_urls),
                "threshold": threshold,
                "validation_id": result.validation_id
            }
        )

        validation_logger.log_validation_run(
            run_id, result.result_status, {
                "total_validations": total_validations,
                "passed_validations": passed_validations,
                "failed_validations": failed_validations
            }
        )

        return run