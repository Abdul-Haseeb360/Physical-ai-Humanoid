import logging
from typing import Any, Dict, List, Optional
from datetime import datetime
import uuid


def setup_logger(name: str, level: str = "INFO") -> logging.Logger:
    """
    Set up a logger with the specified name and level
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))

    # Avoid adding multiple handlers to the same logger
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger


def generate_query_id() -> str:
    """
    Generate a unique identifier for a query
    """
    return f"query_{uuid.uuid4().hex[:8]}"


def validate_query_length(query: str, min_length: int = 1, max_length: int = 1000) -> bool:
    """
    Validate that query length is within acceptable bounds
    """
    return min_length <= len(query) <= max_length


def format_timestamp(dt: datetime) -> str:
    """
    Format datetime as ISO 8601 string
    """
    return dt.isoformat()


def sanitize_input(text: str) -> str:
    """
    Basic input sanitization to prevent injection attacks
    """
    # Remove null bytes and other potentially dangerous characters
    sanitized = text.replace('\x00', '')
    return sanitized


def calculate_similarity_threshold(score: float, threshold: float = 0.3) -> bool:
    """
    Determine if similarity score meets minimum threshold
    """
    return score >= threshold


def extract_keywords(text: str, max_keywords: int = 10) -> List[str]:
    """
    Extract keywords from text (simple implementation, can be enhanced)
    """
    # Simple keyword extraction - in practice, you might use NLP techniques
    import re
    words = re.findall(r'\b\w+\b', text.lower())
    # Remove common stop words and return unique keywords
    stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those'}
    keywords = [word for word in set(words) if word not in stop_words and len(word) > 2]
    return keywords[:max_keywords]