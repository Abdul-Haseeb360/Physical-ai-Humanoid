import cohere
from qdrant_client import QdrantClient
from qdrant_client.http import models
from typing import List, Dict, Any, Optional
from backend.src.rag_agent.config.settings import settings
from backend.src.rag_agent.utils.helpers import setup_logger
import logging
import time
import hashlib
from functools import wraps
from tenacity import retry, stop_after_attempt, wait_exponential


logger = setup_logger(__name__, settings.log_level)


def performance_monitor(func):
    """Decorator to monitor performance of retrieval operations"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        execution_time = end_time - start_time
        logger.info(f"{func.__name__} executed in {execution_time:.3f} seconds")
        return result
    return wrapper


def cache_key(query: str, top_k: int = 5) -> str:
    """Generate a cache key for the query"""
    key_string = f"{query}:{top_k}:{settings.collection_name}"
    return hashlib.md5(key_string.encode()).hexdigest()


class RetrievalTool:
    """
    Tool for retrieving relevant context from Qdrant vector database
    """

    def __init__(self):
        # Initialize Cohere client for embeddings
        self.cohere_client = cohere.Client(settings.cohere_api_key)

        # Initialize Qdrant client
        if settings.qdrant_url:
            self.qdrant_client = QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key)
        else:
            self.qdrant_client = QdrantClient(host=settings.qdrant_host, port=settings.qdrant_port, api_key=settings.qdrant_api_key)

        # Collection name for book content
        self.collection_name = settings.collection_name

        # Simple in-memory cache
        self.cache = {}
        self.cache_ttl = 300  # 5 minutes cache TTL
        self.max_cache_size = 1000  # Maximum number of cached items

        logger.info("RetrievalTool initialized with Cohere and Qdrant clients")

    def _is_cache_valid(self, cache_entry):
        """Check if a cache entry is still valid based on TTL"""
        if not cache_entry:
            return False
        timestamp = cache_entry.get("timestamp", 0)
        current_time = time.time()
        return (current_time - timestamp) < self.cache_ttl

    def _cleanup_cache(self):
        """Clean up the cache if it exceeds max size"""
        if len(self.cache) > self.max_cache_size:
            # Remove oldest entries (simple FIFO)
            oldest_keys = sorted(self.cache.keys(), key=lambda k: self.cache[k]["timestamp"])[:100]
            for key in oldest_keys:
                del self.cache[key]

    @performance_monitor
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    def retrieve_context(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Retrieve relevant context from the Qdrant vector database based on the query

        Args:
            query: The natural language query
            top_k: Number of top results to return

        Returns:
            List of context passages with metadata
        """
        # Generate cache key
        cache_key_str = cache_key(query, top_k)

        # Check cache first
        if cache_key_str in self.cache:
            cache_entry = self.cache[cache_key_str]
            if self._is_cache_valid(cache_entry):
                logger.info(f"Retrieved context from cache for query: {query[:50]}...")
                return cache_entry["data"]
            else:
                # Remove expired cache entry
                del self.cache[cache_key_str]

        try:
            # Generate embedding for the query using Cohere
            response = self.cohere_client.embed(
                texts=[query],
                model="embed-multilingual-v3.0",
                input_type="search_query"
            )
            query_embedding = response.embeddings[0]

            # Search in Qdrant for similar vectors
            search_results = self.qdrant_client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=top_k,
                with_payload=True,
                timeout=settings.query_timeout_seconds  # Add timeout
            )

            # Format results
            context_list = []
            for result in search_results:
                context_item = {
                    "content": result.payload.get("text", ""),  # Changed from "content" to "text"
                    "source_document": result.payload.get("url", "unknown"),  # Changed from "document_id" to "url"
                    "section": result.payload.get("title", ""),  # Changed from "section" to "title"
                    "similarity_score": float(result.score),  # Convert to float for JSON serialization
                    "metadata": {
                        "url": result.payload.get("url", ""),
                        "title": result.payload.get("title", ""),
                        "hierarchy_path": result.payload.get("hierarchy_path", ""),
                        "content_hash": result.payload.get("content_hash", "")
                    }
                }
                context_list.append(context_item)

            logger.info(f"Retrieved {len(context_list)} context items for query")

            # Cache the result
            self.cache[cache_key_str] = {
                "data": context_list,
                "timestamp": time.time()
            }
            self._cleanup_cache()

            return context_list

        except Exception as e:
            logger.error(f"Error retrieving context: {str(e)}")
            # Return empty list instead of failing completely
            return []

    def check_health(self) -> bool:
        """
        Check if the retrieval service is healthy by performing a test query
        """
        try:
            # Perform a simple search to test connectivity
            test_embedding = self.cohere_client.embed(
                texts=["test"],
                model="embed-multilingual-v3.0",
                input_type="search_query"
            ).embeddings[0]

            # Try to search in the collection
            self.qdrant_client.search(
                collection_name=self.collection_name,
                query_vector=test_embedding,
                limit=1
            )

            return True
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return False

    def get_collection_info(self) -> Dict[str, Any]:
        """
        Get information about the collection
        """
        try:
            collection_info = self.qdrant_client.get_collection(self.collection_name)
            return {
                "name": self.collection_name,
                "vectors_count": collection_info.points_count,
                "indexed_vectors_count": collection_info.indexed_vectors_count
            }
        except Exception as e:
            logger.error(f"Error getting collection info: {str(e)}")
            return {"error": str(e)}