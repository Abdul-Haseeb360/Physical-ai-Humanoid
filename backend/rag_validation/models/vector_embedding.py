from dataclasses import dataclass
from typing import List, Dict, Any
from datetime import datetime


@dataclass
class VectorEmbedding:
    """Represents the semantic representations of book content stored in Qdrant database"""

    embedding_id: str
    vector: List[float]
    model_version: str
    embedding_timestamp: datetime
    source_content_id: str
    metadata: Dict[str, Any]

    def __post_init__(self):
        """Validate required fields after initialization"""
        if not self.embedding_id:
            raise ValueError("embedding_id is required")
        if not self.vector:
            raise ValueError("vector is required")
        if not self.model_version:
            raise ValueError("model_version is required")
        if not self.source_content_id:
            raise ValueError("source_content_id is required")