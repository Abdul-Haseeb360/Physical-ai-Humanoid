from dataclasses import dataclass
from typing import Dict, Any
from datetime import datetime


@dataclass
class BookContent:
    """Represents the source material from the Docusaurus book site"""

    content_id: str
    source_url: str
    content_text: str
    metadata: Dict[str, Any]
    ingestion_timestamp: datetime
    checksum: str

    def __post_init__(self):
        """Validate required fields after initialization"""
        if not self.content_id:
            raise ValueError("content_id is required")
        if not self.source_url:
            raise ValueError("source_url is required")
        if self.content_text is None:
            raise ValueError("content_text is required")
        if not self.checksum:
            raise ValueError("checksum is required")