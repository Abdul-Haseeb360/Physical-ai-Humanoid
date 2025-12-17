from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from datetime import datetime


@dataclass
class ValidationResult:
    """Represents the output of validation processes containing metrics and discrepancies"""

    validation_id: str
    validation_timestamp: datetime
    source_content_id: str
    validation_type: str  # 'integrity', 'relevance', 'end-to-end'
    result_status: str  # 'passed', 'failed', 'partial'
    metrics: Dict[str, Any]
    discrepancies: List[Dict[str, Any]]
    confidence_score: float


@dataclass
class ValidationRun:
    """Represents a complete validation execution"""

    run_id: str
    run_timestamp: datetime
    run_status: str  # 'in-progress', 'completed', 'failed'
    total_validations: int
    passed_validations: int
    failed_validations: int
    run_summary: str
    execution_details: Dict[str, Any]


@dataclass
class ValidationMetrics:
    """Container for validation metrics"""

    total_tests: int
    passed_tests: int
    failed_tests: int
    success_rate: float
    execution_time: float  # in seconds
    confidence_scores: List[float]
    discrepancies: List[Dict[str, Any]]