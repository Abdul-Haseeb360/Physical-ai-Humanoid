from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.http import models
from rag_validation.config import Config


class QdrantClientWrapper:
    """Wrapper class for Qdrant client operations specific to RAG validation"""

    def __init__(self):
        """Initialize the Qdrant client with configuration from environment"""
        self.client = QdrantClient(
            url=Config.QDRANT_URL,
            api_key=Config.QDRANT_API_KEY,
            # Handle both cloud and local instances
            prefer_grpc=True
        )
        self.collection_name = Config.QDRANT_COLLECTION_NAME

    def get_vector_count(self) -> int:
        """Get the total number of vectors in the collection"""
        try:
            collection_info = self.client.get_collection(collection_name=self.collection_name)
            return collection_info.points_count
        except Exception as e:
            print(f"Error getting vector count: {e}")
            return 0

    def health_check(self) -> bool:
        """Check if the Qdrant connection is healthy"""
        try:
            # Try to get collection info as a basic health check
            self.client.get_collection(collection_name=self.collection_name)
            return True
        except Exception:
            return False

    def retrieve_vectors(self, vector_ids: List[str]) -> List[Dict[str, Any]]:
        """Retrieve specific vectors by their IDs"""
        try:
            # Convert string IDs to the appropriate format for Qdrant
            points = self.client.retrieve(
                collection_name=self.collection_name,
                ids=vector_ids,
                with_payload=True,
                with_vectors=True
            )

            result = []
            for point in points:
                result.append({
                    'id': str(point.id),
                    'vector': point.vector,
                    'payload': point.payload
                })

            return result
        except Exception as e:
            print(f"Error retrieving vectors: {e}")
            return []

    def search_vectors(self, query_vector: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
        """Perform similarity search with the given query vector"""
        try:
            search_results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=top_k,
                with_payload=True,
                with_vectors=False
            )

            result = []
            for hit in search_results:
                result.append({
                    'id': str(hit.id),
                    'score': hit.score,
                    'payload': hit.payload
                })

            return result
        except Exception as e:
            print(f"Error searching vectors: {e}")
            return []

    def search_with_payload_filter(self, query_vector: List[float], top_k: int = 5, payload_filter: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Perform similarity search with payload filtering"""
        try:
            if payload_filter:
                search_filter = models.Filter(
                    must=[
                        models.FieldCondition(
                            key=key,
                            match=models.MatchValue(value=value)
                        ) for key, value in payload_filter.items()
                    ]
                )
            else:
                search_filter = None

            search_results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=top_k,
                with_payload=True,
                with_vectors=False,
                query_filter=search_filter
            )

            result = []
            for hit in search_results:
                result.append({
                    'id': str(hit.id),
                    'score': hit.score,
                    'payload': hit.payload
                })

            return result
        except Exception as e:
            print(f"Error searching vectors with filter: {e}")
            return []

    def get_all_payloads(self) -> List[Dict[str, Any]]:
        """Retrieve all payloads from the collection (without vectors for efficiency)"""
        try:
            # Get all points with payload but without vectors to be efficient
            all_points = self.client.scroll(
                collection_name=self.collection_name,
                with_payload=True,
                with_vectors=False,
                limit=10000  # Adjust as needed
            )

            result = []
            points, next_page = all_points
            for point in points:
                result.append({
                    'id': str(point.id),
                    'payload': point.payload
                })

            # Handle pagination if there are more results
            while next_page:
                all_points = self.client.scroll(
                    collection_name=self.collection_name,
                    with_payload=True,
                    with_vectors=False,
                    limit=10000,
                    offset=next_page.offset
                )
                points, next_page = all_points
                for point in points:
                    result.append({
                        'id': str(point.id),
                        'payload': point.payload
                    })

            return result
        except Exception as e:
            print(f"Error getting all payloads: {e}")
            return []

    def validate_collection_exists(self) -> bool:
        """Check if the specified collection exists"""
        try:
            self.client.get_collection(collection_name=self.collection_name)
            return True
        except Exception:
            return False