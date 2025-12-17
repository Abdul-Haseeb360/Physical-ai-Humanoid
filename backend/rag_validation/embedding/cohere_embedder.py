import cohere
from typing import List
from rag_validation.config import Config


class CohereEmbedder:
    """Wrapper class for Cohere embedding operations"""

    def __init__(self):
        """Initialize the Cohere client with configuration from environment"""
        self.client = cohere.Client(Config.COHERE_API_KEY)
        # Using the multilingual v3 model which is good for various types of text
        self.model = "embed-multilingual-v3.0"

    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for a single text"""
        try:
            response = self.client.embed(
                texts=[text],
                model=self.model,
                input_type="search_document"
            )
            return response.embeddings[0]
        except Exception as e:
            print(f"Error generating embedding for text: {e}")
            return []

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a list of texts"""
        try:
            response = self.client.embed(
                texts=texts,
                model=self.model,
                input_type="search_document"
            )
            return response.embeddings
        except Exception as e:
            print(f"Error generating embeddings for texts: {e}")
            return [[] for _ in texts]

    def embed_query(self, query: str) -> List[float]:
        """Generate embedding for a query (with appropriate input type)"""
        try:
            response = self.client.embed(
                texts=[query],
                model=self.model,
                input_type="search_query"
            )
            return response.embeddings[0]
        except Exception as e:
            print(f"Error generating query embedding: {e}")
            return []