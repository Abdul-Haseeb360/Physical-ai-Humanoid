import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for RAG validation system"""

    # Qdrant Configuration
    QDRANT_URL = os.getenv('QDRANT_URL', '')
    QDRANT_API_KEY = os.getenv('QDRANT_API_KEY', '')
    QDRANT_COLLECTION_NAME = os.getenv('QDRANT_COLLECTION_NAME', 'book_content')

    # Cohere Configuration
    COHERE_API_KEY = os.getenv('COHERE_API_KEY', '')

    # Validation Configuration
    VALIDATION_THRESHOLD = float(os.getenv('VALIDATION_THRESHOLD', '0.8'))

    # Application Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

    @classmethod
    def validate(cls):
        """Validate that required configuration is present"""
        errors = []

        if not cls.QDRANT_URL:
            errors.append("QDRANT_URL is required")
        if not cls.QDRANT_API_KEY:
            errors.append("QDRANT_API_KEY is required")
        if not cls.COHERE_API_KEY:
            errors.append("COHERE_API_KEY is required")

        return errors