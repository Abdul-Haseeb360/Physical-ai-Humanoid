from typing import List, Dict, Any
from datetime import datetime
import time
from rag_validation.models.validation_models import ValidationRun, ValidationResult
from rag_validation.services.data_integrity_service import DataIntegrityService
from rag_validation.services.semantic_relevance_service import SemanticRelevanceService
from rag_validation.utils.metrics import calculate_validation_metrics
from rag_validation.utils.logger import validation_logger
from rag_validation.config import Config


class ValidationOrchestrator:
    """Service for orchestrating end-to-end validation of the RAG pipeline"""

    def __init__(self):
        # Validate configuration before initializing services
        config_errors = Config.validate()
        if config_errors:
            raise ValueError(f"Configuration errors: {', '.join(config_errors)}")

        self.data_integrity_service = DataIntegrityService()
        self.semantic_relevance_service = SemanticRelevanceService()

    def run_end_to_end_validation(
        self,
        source_urls: List[str],
        query_texts: List[str],
        expected_topics: List[str] = None,
        integrity_threshold: float = 0.8,
        relevance_threshold: float = 0.7
    ) -> ValidationRun:
        """
        Run complete end-to-end validation of the RAG pipeline
        """
        run_start_time = datetime.now()
        run_id = f"e2e-run-{int(run_start_time.timestamp())}"

        validation_logger.info(f"Starting end-to-end validation run: {run_id}")

        try:
            # Initialize validation results tracking
            all_validation_results = []
            total_validations = 0
            passed_validations = 0
            failed_validations = 0

            # Step 1: Run data integrity validation
            validation_logger.info(f"Running data integrity validation for run {run_id}")
            integrity_result = self.data_integrity_service.run_data_integrity_validation(
                source_urls=source_urls,
                threshold=integrity_threshold
            )
            all_validation_results.append(integrity_result)
            total_validations += 1
            if integrity_result.run_status == "passed":
                passed_validations += 1
            else:
                failed_validations += 1

            # Step 2: Run semantic relevance validation for each query
            if expected_topics is None:
                expected_topics = [None] * len(query_texts)

            for i, query_text in enumerate(query_texts):
                expected_topic = expected_topics[i] if i < len(expected_topics) else None

                validation_logger.info(f"Running semantic relevance validation for query {i+1}/{len(query_texts)} in run {run_id}")
                relevance_result = self.semantic_relevance_service.run_semantic_relevance_validation(
                    query_text=query_text,
                    expected_topic=expected_topic,
                    relevance_threshold=relevance_threshold
                )
                all_validation_results.append(relevance_result)
                total_validations += 1
                if relevance_result.result_status == "passed":
                    passed_validations += 1
                else:
                    failed_validations += 1

            # Step 3: Aggregate results and calculate overall metrics
            run_execution_time = (datetime.now() - run_start_time).total_seconds()

            # Determine overall run status
            # For end-to-end validation, we'll consider it passed only if all validations pass
            overall_status = "completed" if failed_validations == 0 else "partial"
            if passed_validations == 0:
                overall_status = "failed"

            # Compile all discrepancies
            all_discrepancies = []
            for result in all_validation_results:
                if hasattr(result, 'discrepancies') and result.discrepancies:
                    all_discrepancies.extend(result.discrepancies)

            # Create run summary
            run_summary = (
                f"End-to-end validation completed with {total_validations} total validations, "
                f"{passed_validations} passed, {failed_validations} failed. "
                f"Execution time: {run_execution_time:.2f} seconds."
            )

            # Create execution details
            execution_details = {
                "start_time": run_start_time.isoformat(),
                "end_time": datetime.now().isoformat(),
                "execution_time": run_execution_time,
                "total_validations": total_validations,
                "source_urls_count": len(source_urls),
                "query_texts_count": len(query_texts),
                "integrity_threshold": integrity_threshold,
                "relevance_threshold": relevance_threshold
            }

            # Create validation run object
            validation_run = ValidationRun(
                run_id=run_id,
                run_timestamp=run_start_time,
                run_status=overall_status,
                total_validations=total_validations,
                passed_validations=passed_validations,
                failed_validations=failed_validations,
                run_summary=run_summary,
                execution_details=execution_details
            )

            validation_logger.log_validation_run(
                run_id, overall_status, {
                    "total_validations": total_validations,
                    "passed_validations": passed_validations,
                    "failed_validations": failed_validations,
                    "execution_time": run_execution_time
                }
            )

            return validation_run

        except Exception as e:
            error_time = datetime.now()
            validation_logger.error(f"Error during end-to-end validation run {run_id}: {str(e)}")

            validation_run = ValidationRun(
                run_id=run_id,
                run_timestamp=run_start_time,
                run_status="failed",
                total_validations=0,
                passed_validations=0,
                failed_validations=0,
                run_summary=f"End-to-end validation failed due to error: {str(e)}",
                execution_details={
                    "start_time": run_start_time.isoformat(),
                    "end_time": error_time.isoformat(),
                    "execution_time": (error_time - run_start_time).total_seconds(),
                    "error": str(e)
                }
            )

            return validation_run

    def run_comprehensive_validation(
        self,
        source_urls: List[str],
        query_texts: List[str],
        expected_topics: List[str] = None,
        integrity_threshold: float = 0.8,
        relevance_threshold: float = 0.7
    ) -> Dict[str, Any]:
        """
        Run comprehensive validation and return detailed results
        """
        validation_run = self.run_end_to_end_validation(
            source_urls=source_urls,
            query_texts=query_texts,
            expected_topics=expected_topics,
            integrity_threshold=integrity_threshold,
            relevance_threshold=relevance_threshold
        )

        # Additional metrics aggregation for comprehensive reporting
        # This could include more detailed metrics, performance analysis, etc.
        comprehensive_results = {
            "validation_run": validation_run,
            "detailed_metrics": {
                # This would include more detailed metrics in a real implementation
                "comprehensive_analysis": "Detailed analysis would be included here in a full implementation"
            }
        }

        return comprehensive_results