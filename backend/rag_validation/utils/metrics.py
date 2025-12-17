from typing import List, Dict, Any
import numpy as np
from datetime import datetime


def calculate_similarity_score(text1: str, text2: str) -> float:
    """
    Calculate a basic similarity score between two texts using simple overlap.
    This is a simplified approach - in production, more sophisticated methods
    like cosine similarity on embeddings would be used.
    """
    if not text1 or not text2:
        return 0.0

    # Convert to sets of words for simple overlap calculation
    words1 = set(text1.lower().split())
    words2 = set(text2.lower().split())

    if not words1 and not words2:
        return 1.0  # Both empty, perfectly similar
    if not words1 or not words2:
        return 0.0  # One empty, not similar

    # Calculate Jaccard similarity
    intersection = words1.intersection(words2)
    union = words1.union(words2)
    jaccard_similarity = len(intersection) / len(union)

    return jaccard_similarity


def calculate_validation_metrics(
    total_tests: int,
    passed_tests: int,
    execution_time: float,
    confidence_scores: List[float] = None,
    discrepancies: List[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Calculate comprehensive validation metrics
    """
    failed_tests = total_tests - passed_tests if total_tests >= passed_tests else 0
    success_rate = passed_tests / total_tests if total_tests > 0 else 0

    metrics = {
        'total_tests': total_tests,
        'passed_tests': passed_tests,
        'failed_tests': failed_tests,
        'success_rate': success_rate,
        'execution_time': execution_time
    }

    if confidence_scores:
        metrics['avg_confidence_score'] = np.mean(confidence_scores) if confidence_scores else 0
        metrics['min_confidence_score'] = min(confidence_scores) if confidence_scores else 0
        metrics['max_confidence_score'] = max(confidence_scores) if confidence_scores else 0
        metrics['confidence_scores'] = confidence_scores

    if discrepancies:
        metrics['discrepancy_count'] = len(discrepancies)
        metrics['discrepancies'] = discrepancies

    return metrics


def calculate_checksum(text: str) -> str:
    """
    Calculate a simple checksum for text content to verify integrity
    """
    import hashlib
    return hashlib.md5(text.encode('utf-8')).hexdigest()


def validate_checksum(text: str, expected_checksum: str) -> bool:
    """
    Validate if the text matches the expected checksum
    """
    actual_checksum = calculate_checksum(text)
    return actual_checksum == expected_checksum


def calculate_execution_time(start_time: datetime, end_time: datetime) -> float:
    """
    Calculate execution time in seconds between two datetime objects
    """
    return (end_time - start_time).total_seconds()