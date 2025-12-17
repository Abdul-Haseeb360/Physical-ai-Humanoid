from typing import List, Dict, Any
from datetime import datetime
import time
from rag_validation.models.validation_models import ValidationResult
from rag_validation.retrieval.qdrant_client import QdrantClientWrapper
from rag_validation.embedding.cohere_embedder import CohereEmbedder
from rag_validation.utils.metrics import calculate_validation_metrics, calculate_similarity_score
from rag_validation.utils.logger import validation_logger
from rag_validation.config import Config


class SemanticRelevanceService:
    """Service for validating semantic relevance of retrieved content"""

    def __init__(self):
        # Validate configuration before initializing services
        config_errors = Config.validate()
        if config_errors:
            raise ValueError(f"Configuration errors: {', '.join(config_errors)}")

        self.qdrant_client = QdrantClientWrapper()
        self.embedder = CohereEmbedder()

    def validate_semantic_relevance(
        self,
        query_text: str,
        expected_topic: str = None,
        top_k: int = 5,
        relevance_threshold: float = 0.7
    ) -> ValidationResult:
        """
        Validate that when querying the vector database with specific book content,
        the system retrieves semantically relevant chunks that match the query context
        """
        # Input validation
        if not query_text or not isinstance(query_text, str) or not query_text.strip():
            validation_logger.error("Invalid query_text provided for semantic relevance validation")
            return ValidationResult(
                validation_id=f"relevance-{int(datetime.now().timestamp())}",
                validation_timestamp=datetime.now(),
                source_content_id="unknown",
                validation_type="relevance",
                result_status="failed",
                metrics={"error": "Invalid query_text: must be a non-empty string"},
                discrepancies=[{"type": "input_validation_error", "message": "query_text must be a non-empty string"}],
                confidence_score=0.0
            )

        # Sanitize query text
        query_text = query_text.strip()

        # Validate top_k
        if not isinstance(top_k, int) or top_k <= 0:
            validation_logger.error(f"Invalid top_k value: {top_k}")
            return ValidationResult(
                validation_id=f"relevance-{int(datetime.now().timestamp())}",
                validation_timestamp=datetime.now(),
                source_content_id="unknown",
                validation_type="relevance",
                result_status="failed",
                metrics={"error": "Invalid top_k: must be a positive integer"},
                discrepancies=[{"type": "input_validation_error", "message": "top_k must be a positive integer"}],
                confidence_score=0.0
            )

        # Validate relevance_threshold
        if not isinstance(relevance_threshold, (int, float)) or not 0 <= relevance_threshold <= 1:
            validation_logger.error(f"Invalid relevance_threshold value: {relevance_threshold}")
            return ValidationResult(
                validation_id=f"relevance-{int(datetime.now().timestamp())}",
                validation_timestamp=datetime.now(),
                source_content_id="unknown",
                validation_type="relevance",
                result_status="failed",
                metrics={"error": "Invalid relevance_threshold: must be a number between 0 and 1"},
                discrepancies=[{"type": "input_validation_error", "message": "relevance_threshold must be between 0 and 1"}],
                confidence_score=0.0
            )

        start_time = datetime.now()
        validation_id = f"relevance-{int(start_time.timestamp())}"

        try:
            validation_logger.info(f"Starting semantic relevance validation: {validation_id}")

            # Step 1: Generate embedding for the query
            query_embedding = self.embedder.embed_query(query_text)
            if not query_embedding:
                validation_logger.error(f"Failed to generate query embedding for validation {validation_id}")
                return ValidationResult(
                    validation_id=validation_id,
                    validation_timestamp=start_time,
                    source_content_id="unknown",
                    validation_type="relevance",
                    result_status="failed",
                    metrics={"error": "Failed to generate query embedding"},
                    discrepancies=[{"type": "embedding_error", "message": "Failed to generate query embedding"}],
                    confidence_score=0.0
                )

            # Step 2: Perform similarity search in Qdrant
            search_results = self.qdrant_client.search_vectors(query_embedding, top_k)
            if not search_results:
                validation_logger.warning(f"No results returned for query in validation {validation_id}")
                return ValidationResult(
                    validation_id=validation_id,
                    validation_timestamp=start_time,
                    source_content_id="unknown",
                    validation_type="relevance",
                    result_status="failed",
                    metrics={"error": "No search results returned"},
                    discrepancies=[{"type": "no_results", "message": "No search results returned for query"}],
                    confidence_score=0.0
                )

            # Step 3: Evaluate relevance of retrieved results
            discrepancies = []
            relevant_results = 0
            total_results = len(search_results)
            confidence_scores = []

            for result in search_results:
                retrieved_content = result['payload'].get('content_text', '')

                # Calculate relevance score (similarity between query and retrieved content)
                relevance_score = calculate_similarity_score(query_text, retrieved_content)
                confidence_scores.append(relevance_score)

                # Check if result meets relevance threshold
                if relevance_score >= relevance_threshold:
                    relevant_results += 1
                else:
                    discrepancies.append({
                        "type": "low_relevance",
                        "result_id": result['id'],
                        "relevance_score": relevance_score,
                        "relevance_threshold": relevance_threshold,
                        "query_sample": query_text[:100] + "..." if len(query_text) > 100 else query_text,
                        "content_sample": retrieved_content[:100] + "..." if len(retrieved_content) > 100 else retrieved_content
                    })

                # If expected topic is provided, check topic relevance
                if expected_topic:
                    topic_relevance = calculate_similarity_score(expected_topic, retrieved_content)
                    if topic_relevance < relevance_threshold:
                        discrepancies.append({
                            "type": "topic_mismatch",
                            "result_id": result['id'],
                            "topic_relevance_score": topic_relevance,
                            "expected_topic": expected_topic,
                            "retrieved_content_sample": retrieved_content[:100] + "..." if len(retrieved_content) > 100 else retrieved_content
                        })

            # Calculate metrics
            execution_time = (datetime.now() - start_time).total_seconds()
            relevance_rate = relevant_results / total_results if total_results > 0 else 0

            # Determine overall status based on relevance rate
            status = "passed" if relevance_rate >= 0.7 else "failed"  # 70% of results should be relevant

            # Create validation result
            result = ValidationResult(
                validation_id=validation_id,
                validation_timestamp=start_time,
                source_content_id="query_based",  # Using query as the "source"
                validation_type="relevance",
                result_status=status,
                metrics=calculate_validation_metrics(
                    total_tests=total_results,
                    passed_tests=relevant_results,
                    execution_time=execution_time,
                    confidence_scores=confidence_scores,
                    discrepancies=discrepancies
                ),
                discrepancies=discrepancies,
                confidence_score=relevance_rate
            )

            validation_logger.log_validation_result(
                validation_id, status, {
                    "total_results": total_results,
                    "relevant_results": relevant_results,
                    "relevance_rate": relevance_rate,
                    "execution_time": execution_time
                }
            )

            return result

        except Exception as e:
            error_time = datetime.now()
            validation_logger.error(f"Error during semantic relevance validation {validation_id}: {str(e)}")
            return ValidationResult(
                validation_id=validation_id,
                validation_timestamp=start_time,
                source_content_id="unknown",
                validation_type="relevance",
                result_status="failed",
                metrics={"error": str(e), "execution_time": (error_time - start_time).total_seconds()},
                discrepancies=[{"type": "validation_error", "message": str(e)}],
                confidence_score=0.0
            )

    def run_semantic_relevance_validation(
        self,
        query_text: str,
        expected_topic: str = None,
        top_k: int = 5,
        relevance_threshold: float = 0.7
    ) -> ValidationResult:
        """
        Run a complete semantic relevance validation
        """
        return self.validate_semantic_relevance(query_text, expected_topic, top_k, relevance_threshold)