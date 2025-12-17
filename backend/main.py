"""
RAG Knowledge Ingestion Pipeline for Docusaurus Book

This script extracts content from a Docusaurus book website, generates semantic embeddings
using Cohere, and stores them in a Qdrant vector database for downstream retrieval.
"""
import os
import logging
import hashlib
from typing import List, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ingestion_pipeline.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


@dataclass
class Config:
    """Configuration class to hold all environment variables and settings."""
    cohere_api_key: str = os.getenv("COHERE_API_KEY", "")
    qdrant_url: str = os.getenv("QDRANT_URL", "http://localhost:6333")
    qdrant_api_key: str = os.getenv("QDRANT_API_KEY", "")
    source_base_url: str = os.getenv("SOURCE_BASE_URL", "https://physical-ai-humanoid-book-murex.vercel.app/")
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "1000"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "100"))
    url_patterns_include: str = os.getenv("URL_PATTERNS_INCLUDE", "")  # Comma-separated patterns to include
    url_patterns_exclude: str = os.getenv("URL_PATTERNS_EXCLUDE", "")  # Comma-separated patterns to exclude
    content_selectors: str = os.getenv("CONTENT_SELECTORS", "main div.docItemContainer,article,main,.markdown,.theme-doc-markdown")  # Comma-separated CSS selectors

    def validate(self):
        """Validate required configuration values."""
        if not self.cohere_api_key:
            raise ValueError("COHERE_API_KEY environment variable is required")
        if not self.source_base_url:
            raise ValueError("SOURCE_BASE_URL environment variable is required")

    def get_content_selectors(self) -> List[str]:
        """Get list of CSS selectors for content extraction."""
        if self.content_selectors:
            return [s.strip() for s in self.content_selectors.split(',')]
        return ['main div.docItemContainer', 'article', 'main', '.markdown', '.theme-doc-markdown']

    def get_include_patterns(self) -> List[str]:
        """Get list of URL patterns to include."""
        if self.url_patterns_include:
            return [p.strip() for p in self.url_patterns_include.split(',')]
        return []

    def get_exclude_patterns(self) -> List[str]:
        """Get list of URL patterns to exclude."""
        if self.url_patterns_exclude:
            return [p.strip() for p in self.url_patterns_exclude.split(',')]
        return []


def filter_urls(urls: List[str], config: Config) -> List[str]:
    """
    Filter URLs based on include/exclude patterns from configuration.

    Args:
        urls: List of URLs to filter
        config: Configuration object with include/exclude patterns

    Returns:
        Filtered list of URLs
    """
    include_patterns = config.get_include_patterns()
    exclude_patterns = config.get_exclude_patterns()

    filtered_urls = []

    for url in urls:
        # Check exclude patterns first
        should_exclude = False
        for pattern in exclude_patterns:
            if pattern in url:
                should_exclude = True
                break

        if should_exclude:
            continue

        # If there are include patterns, URL must match at least one
        if include_patterns:
            should_include = False
            for pattern in include_patterns:
                if pattern in url:
                    should_include = True
                    break

            if should_include:
                filtered_urls.append(url)
        else:
            # If no include patterns specified, include all non-excluded URLs
            filtered_urls.append(url)

    logger.info(f"Filtered URLs from {len(urls)} to {len(filtered_urls)} based on patterns")
    return filtered_urls


@dataclass
class ContentChunk:
    """Represents a segment of text extracted from a Docusaurus page."""
    id: str
    text: str
    url: str
    title: str
    hierarchy_path: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EmbeddingVector:
    """Represents the semantic embedding vector for a content chunk."""
    chunk_id: str
    vector: List[float]
    model_version: str = "cohere-multilingual-v3.0"

import time
import requests
from functools import wraps
from typing import Callable, TypeVar, Any
from dataclasses import dataclass, field
from datetime import datetime
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams


# Global Qdrant client instance
qdrant_client = None


def initialize_qdrant_client(config: Config) -> QdrantClient:
    """
    Initialize and return Qdrant client with connection validation.

    Args:
        config: Configuration object with Qdrant settings

    Returns:
        QdrantClient instance
    """
    global qdrant_client

    if qdrant_client is None:
        try:
            # Initialize Qdrant client
            if config.qdrant_api_key:
                qdrant_client = QdrantClient(
                    url=config.qdrant_url,
                    api_key=config.qdrant_api_key,
                    timeout=10
                )
            else:
                qdrant_client = QdrantClient(
                    url=config.qdrant_url,
                    timeout=10
                )

            # Validate connection
            qdrant_client.get_collections()
            logger.info("Successfully connected to Qdrant")
        except Exception as e:
            logger.error(f"Failed to connect to Qdrant: {e}")
            raise

    return qdrant_client


def retry_with_backoff(max_retries: int = 3, backoff_factor: float = 1.0):
    """
    Decorator to retry functions with exponential backoff.

    Args:
        max_retries: Maximum number of retry attempts
        backoff_factor: Factor to multiply delay by on each retry
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_retries - 1:
                        raise e
                    delay = backoff_factor * (2 ** attempt)
                    logger.warning(f"Attempt {attempt + 1} failed: {e}. Retrying in {delay}s...")
                    time.sleep(delay)
            return None
        return wrapper
    return decorator


def get_all_urls(base_url: str) -> List[str]:
    """
    Discover and fetch all page URLs from the Docusaurus site using sitemap.xml.

    Args:
        base_url: The base URL of the Docusaurus site

    Returns:
        List of URLs to be processed
    """
    sitemap_url = f"{base_url.rstrip('/')}/sitemap.xml"
    logger.info(f"Fetching sitemap from: {sitemap_url}")

    try:
        response = requests.get(sitemap_url)
        response.raise_for_status()

        from bs4 import BeautifulSoup
        soup = BeautifulSoup(response.content, 'xml')

        urls = []
        for loc in soup.find_all('loc'):
            url = loc.text.strip()
            # Only include URLs from the same domain
            if url.startswith(base_url):
                urls.append(url)

        logger.info(f"Found {len(urls)} URLs in sitemap")
        return urls
    except requests.RequestException as e:
        logger.error(f"Failed to fetch sitemap: {e}")
        # Fallback to manual URL discovery or return empty list
        return []
    except Exception as e:
        logger.error(f"Error parsing sitemap: {e}")
        return []

def extract_text_from_url(url: str, content_selectors: List[str] = None) -> Dict[str, Any]:
    """
    Extract clean text content from a URL.

    Args:
        url: The URL to extract content from
        content_selectors: List of CSS selectors to use for content extraction (optional, uses config if not provided)

    Returns:
        Dictionary containing the extracted content and metadata
    """
    try:
        response = requests.get(url)
        response.raise_for_status()

        from bs4 import BeautifulSoup
        soup = BeautifulSoup(response.content, 'html.parser')

        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()

        # Use provided selectors or default to the standard ones
        if content_selectors is None:
            content_selectors = [
                'main div.docItemContainer',
                'article',
                'main',
                '.markdown',
                '.theme-doc-markdown'
            ]

        content_element = None
        for selector in content_selectors:
            content_element = soup.select_one(selector)
            if content_element:
                break

        if content_element:
            # Extract text from the content element
            text = content_element.get_text(separator=' ', strip=True)
        else:
            # Fallback to body if specific containers not found
            body = soup.find('body')
            text = body.get_text(separator=' ', strip=True) if body else ""

        # Extract title
        title = ""
        title_element = soup.find('title')
        if title_element:
            title = title_element.get_text().strip()
        else:
            h1_element = soup.find('h1')
            if h1_element:
                title = h1_element.get_text().strip()

        # Extract hierarchy/path from URL
        path_parts = url.replace('https://', '').replace('http://', '').split('/')[1:]
        hierarchy_path = ' > '.join(path_parts[:-1]) if len(path_parts) > 1 else ""

        logger.info(f"Extracted content from {url} (title: {title[:50]}...)")

        return {
            'url': url,
            'title': title,
            'text': text,
            'hierarchy_path': hierarchy_path,
            'metadata': {
                'url': url,
                'title': title,
                'hierarchy_path': hierarchy_path
            }
        }
    except requests.RequestException as e:
        logger.error(f"Failed to fetch URL {url}: {e}")
        return {'url': url, 'title': '', 'text': '', 'hierarchy_path': '', 'metadata': {}}
    except Exception as e:
        logger.error(f"Error extracting content from {url}: {e}")
        return {'url': url, 'title': '', 'text': '', 'hierarchy_path': '', 'metadata': {}}

def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 100) -> List[str]:
    """
    Split text into appropriate chunks for embedding.

    Args:
        text: The text to chunk
        chunk_size: Maximum size of each chunk
        overlap: Overlap between chunks to preserve context

    Returns:
        List of text chunks
    """
    if not text:
        return []

    chunks = []
    start = 0

    while start < len(text):
        # Find the end position for this chunk
        end = start + chunk_size

        # If we're at the end, just take the remainder
        if end >= len(text):
            chunks.append(text[start:])
            break

        # Try to break at a sentence or paragraph boundary if possible
        chunk = text[start:end]

        # Look for a good breaking point near the end of the chunk
        if end < len(text):
            # Find the last good separator in the current chunk
            for separator in ['\n\n', '. ', '! ', '? ', '; ', ': ']:
                last_sep = chunk.rfind(separator)
                if last_sep != -1:
                    end = start + last_sep + len(separator)
                    break

        # Add the chunk
        chunks.append(text[start:end])

        # Move start position forward, considering overlap
        start = end - overlap if overlap < end else end

    logger.debug(f"Split text into {len(chunks)} chunks")
    return chunks

@retry_with_backoff(max_retries=3, backoff_factor=1.0)
def embed(config: Config, text_chunks: List[str]) -> List[List[float]]:
    """
    Generate embeddings using Cohere API.

    Args:
        config: Configuration object with Cohere API key
        text_chunks: List of text chunks to embed

    Returns:
        List of embedding vectors
    """
    try:
        import cohere

        co = cohere.Client(config.cohere_api_key)

        # Generate embeddings for the text chunks
        response = co.embed(
            texts=text_chunks,
            model='embed-multilingual-v3.0',  # Using a current Cohere model that supports 1024 dimensions
            input_type="search_document"  # Optimize for document search
        )

        embeddings = response.embeddings
        logger.info(f"Generated embeddings for {len(text_chunks)} text chunks")
        return embeddings
    except Exception as e:
        logger.error(f"Failed to generate embeddings: {e}")
        raise

def create_collection(config: Config, collection_name: str = "rag-chatbot", vector_size: int = 1024):
    """
    Create Qdrant collection named "rag-chatbot".

    Args:
        config: Configuration object with Qdrant settings
        collection_name: Name of the collection to create
        vector_size: Size of the embedding vectors (default for Cohere multilingual model)
    """
    try:
        client = initialize_qdrant_client(config)

        # Check if collection already exists
        collections = client.get_collections()
        collection_names = [col.name for col in collections.collections]

        if collection_name in collection_names:
            logger.info(f"Collection '{collection_name}' already exists")
            return True

        # Create new collection with specified vector size
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE)
        )

        logger.info(f"Created Qdrant collection: {collection_name}")
        return True
    except Exception as e:
        logger.error(f"Failed to create Qdrant collection '{collection_name}': {e}")
        raise

import uuid
from qdrant_client.http.models import PointStruct


def get_content_hash(text: str, url: str) -> str:
    """
    Generate a hash for the content to support incremental updates.

    Args:
        text: The text content
        url: The URL of the content

    Returns:
        Hash string that uniquely identifies the content
    """
    content_to_hash = f"{url}::{text}"
    return hashlib.md5(content_to_hash.encode()).hexdigest()


def check_content_exists(config: Config, content_hash: str, collection_name: str = "rag-chatbot") -> bool:
    """
    Check if content with the given hash already exists in Qdrant.

    Args:
        config: Configuration object with Qdrant settings
        content_hash: The hash of the content to check
        collection_name: Name of the collection to check in

    Returns:
        True if content already exists, False otherwise
    """
    try:
        client = initialize_qdrant_client(config)

        # Search for points with the specific hash in the payload
        search_result = client.scroll(
            collection_name=collection_name,
            scroll_filter={
                "must": [
                    {
                        "key": "content_hash",
                        "match": {
                            "value": content_hash
                        }
                    }
                ]
            },
            limit=1
        )

        points, _ = search_result
        return len(points) > 0
    except Exception as e:
        logger.warning(f"Error checking if content exists in Qdrant: {e}")
        # If there's an error checking, assume it doesn't exist to be safe
        return False


def save_chunk_to_qdrant(config: Config, text_chunk: str, embedding: List[float], metadata: Dict[str, Any], collection_name: str = "rag-chatbot", check_for_duplicates: bool = True):
    """
    Store embeddings and metadata in Qdrant.

    Args:
        config: Configuration object with Qdrant settings
        text_chunk: The original text chunk
        embedding: The embedding vector
        metadata: Additional metadata to store with the chunk
        collection_name: Name of the collection to store in
        check_for_duplicates: Whether to check if the content already exists before saving
    """
    try:
        # Generate a content hash for duplicate checking
        content_hash = get_content_hash(text_chunk, metadata.get("url", ""))

        # If checking for duplicates and content already exists, skip saving
        if check_for_duplicates and check_content_exists(config, content_hash, collection_name):
            logger.debug(f"Content already exists in Qdrant, skipping: {content_hash[:8]}...")
            return None

        client = initialize_qdrant_client(config)

        # Generate a unique ID for this chunk
        point_id = str(uuid.uuid4())

        # Prepare the payload with the text and metadata
        payload = {
            "text": text_chunk,
            "url": metadata.get("url", ""),
            "title": metadata.get("title", ""),
            "hierarchy_path": metadata.get("hierarchy_path", ""),
            "created_at": datetime.now().isoformat(),
            "content_hash": content_hash,  # Add content hash for duplicate detection
            **{k: v for k, v in metadata.items() if k not in ["text", "url", "title", "hierarchy_path"]}
        }

        # Create and upload the point to Qdrant
        points = [PointStruct(
            id=point_id,
            vector=embedding,
            payload=payload
        )]

        client.upsert(
            collection_name=collection_name,
            points=points
        )

        logger.debug(f"Saved chunk to Qdrant with ID: {point_id}")
        return point_id
    except Exception as e:
        logger.error(f"Failed to save chunk to Qdrant: {e}")
        raise

@dataclass
class IngestionJob:
    """Track the status and progress of an ingestion job."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    status: str = "pending"  # pending, running, completed, failed
    total_urls: int = 0
    processed_urls: int = 0
    failed_urls: int = 0
    total_chunks: int = 0
    start_time: datetime = field(default_factory=datetime.now)
    end_time: datetime = None
    error_log: List[Dict[str, Any]] = field(default_factory=list)


import argparse


def main():
    """
    Execute the complete pipeline.
    """
    # Set up command-line argument parsing
    parser = argparse.ArgumentParser(description='RAG Knowledge Ingestion Pipeline for Docusaurus Book')
    parser.add_argument('--source-url', type=str, help='Base URL of the Docusaurus site to ingest')
    parser.add_argument('--chunk-size', type=int, help='Size of text chunks for embedding')
    parser.add_argument('--chunk-overlap', type=int, help='Overlap between chunks')
    parser.add_argument('--include-patterns', type=str, help='Comma-separated URL patterns to include')
    parser.add_argument('--exclude-patterns', type=str, help='Comma-separated URL patterns to exclude')
    parser.add_argument('--content-selectors', type=str, help='Comma-separated CSS selectors for content extraction')
    parser.add_argument('--no-duplicates', action='store_true', help='Skip content that already exists in Qdrant')
    parser.add_argument('--collection-name', type=str, default='rag-chatbot', help='Qdrant collection name')

    args = parser.parse_args()

    logger.info("Starting RAG Knowledge Ingestion Pipeline")

    # Initialize ingestion job tracking
    job = IngestionJob()
    job.status = "running"
    logger.info(f"Ingestion job started with ID: {job.id}")

    # Load and validate configuration
    config = Config()

    # Override config with command-line arguments if provided
    if args.source_url:
        config.source_base_url = args.source_url
    if args.chunk_size:
        config.chunk_size = args.chunk_size
    if args.chunk_overlap:
        config.chunk_overlap = args.chunk_overlap
    if args.include_patterns:
        config.url_patterns_include = args.include_patterns
    if args.exclude_patterns:
        config.url_patterns_exclude = args.exclude_patterns
    if args.content_selectors:
        config.content_selectors = args.content_selectors

    try:
        config.validate()
        logger.info("Configuration validated successfully")
    except ValueError as e:
        logger.error(f"Configuration validation failed: {e}")
        job.status = "failed"
        return

    logger.info(f"Using base URL: {config.source_base_url}")

    try:
        # Step 1: Create Qdrant collection
        logger.info("Creating Qdrant collection...")
        create_collection(config, args.collection_name)

        # Step 2: Get all URLs from the Docusaurus site
        logger.info("Discovering URLs from the site...")
        urls = get_all_urls(config.source_base_url)

        if not urls:
            logger.warning("No URLs found. Check the sitemap or site structure.")
            job.status = "failed"
            return

        # Apply URL filtering based on configuration
        urls = filter_urls(urls, config)

        if not urls:
            logger.warning("No URLs remain after filtering. Check your include/exclude patterns.")
            job.status = "failed"
            return

        job.total_urls = len(urls)
        logger.info(f"Found {len(urls)} URLs to process")

        # Process each URL with detailed progress tracking
        import time
        start_time = time.time()

        for i, url in enumerate(urls):
            logger.info(f"Processing URL {i+1}/{job.total_urls}: {url}")

            try:
                # Extract content from the URL using configured selectors
                content_selectors = config.get_content_selectors()
                content_data = extract_text_from_url(url, content_selectors)

                if not content_data['text'].strip():
                    logger.warning(f"No content extracted from {url}, skipping...")
                    continue

                # Chunk the text
                text_chunks = chunk_text(content_data['text'], config.chunk_size, config.chunk_overlap)

                # Generate embeddings for each chunk
                chunks_processed_for_url = 0
                for j, chunk in enumerate(text_chunks):
                    logger.debug(f"Processing chunk {j+1}/{len(text_chunks)} for {url}")

                    # Generate embedding for this chunk
                    embeddings = embed(config, [chunk])

                    if embeddings and len(embeddings) > 0:
                        # Save the chunk and embedding to Qdrant with duplicate checking
                        point_id = save_chunk_to_qdrant(config, chunk, embeddings[0], content_data['metadata'],
                                                      collection_name=args.collection_name,
                                                      check_for_duplicates=not args.no_duplicates)
                        if point_id:  # Only increment counter if new content was saved
                            job.total_chunks += 1
                            chunks_processed_for_url += 1
                        else:
                            logger.debug(f"Skipped duplicate content for {url}")
                    else:
                        logger.warning(f"No embeddings generated for chunk from {url}")

                job.processed_urls += 1

                # Log progress periodically
                if job.processed_urls % 10 == 0 or job.processed_urls == job.total_urls:
                    elapsed_time = time.time() - start_time
                    progress_percent = (job.processed_urls / job.total_urls) * 100
                    avg_time_per_url = elapsed_time / job.processed_urls if job.processed_urls > 0 else 0
                    remaining_urls = job.total_urls - job.processed_urls
                    estimated_remaining_time = remaining_urls * avg_time_per_url

                    logger.info(f"Progress: {job.processed_urls}/{job.total_urls} URLs processed "
                               f"({progress_percent:.1f}%) | "
                               f"Total chunks saved: {job.total_chunks} | "
                               f"Failed: {job.failed_urls} | "
                               f"Elapsed: {elapsed_time/60:.1f}min | "
                               f"Est. remaining: {estimated_remaining_time/60:.1f}min")

            except Exception as e:
                logger.error(f"Error processing URL {url}: {e}")
                job.failed_urls += 1
                # Add error to job log
                job.error_log.append({
                    "url": url,
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                })
                continue  # Continue with the next URL

        logger.info(f"Pipeline completed. Processed {job.processed_urls}/{job.total_urls} URLs, "
                   f"saved {job.total_chunks} chunks, {job.failed_urls} failed.")

    except Exception as e:
        logger.error(f"Pipeline failed with error: {e}")
        job.status = "failed"
        job.end_time = datetime.now()
        raise

    # Complete the job
    job.status = "completed" if job.failed_urls == 0 else "completed_with_errors"
    job.end_time = datetime.now()

    logger.info(f"RAG Knowledge Ingestion Pipeline completed with status: {job.status}")
    logger.info(f"Job Summary - URLs: {job.processed_urls}/{job.total_urls}, "
               f"Chunks saved: {job.total_chunks}, Errors: {job.failed_urls}, "
               f"Duration: {(job.end_time - job.start_time).total_seconds()/60:.1f} minutes")

def test_embedding_generation():
    """
    Test function to verify embedding generation works correctly.
    """
    # Create a mock config for testing
    config = Config()

    # Only run this test if we have a Cohere API key
    if not config.cohere_api_key:
        logger.warning("No Cohere API key found. Skipping embedding test.")
        return False

    try:
        sample_text = ["This is a test sentence for embedding generation."]
        embeddings = embed(config, sample_text)

        if embeddings and len(embeddings) > 0 and len(embeddings[0]) > 0:
            logger.info(f"Successfully generated embedding with {len(embeddings[0])} dimensions")
            return True
        else:
            logger.error("No embeddings were generated")
            return False
    except Exception as e:
        logger.error(f"Embedding test failed: {e}")
        return False


if __name__ == "__main__":
    # Run a quick test to verify the embedding function works
    logger.info("Testing embedding functionality...")
    if test_embedding_generation():
        logger.info("Embedding test passed. Running main pipeline...")
        main()
    else:
        logger.error("Embedding test failed. Please check your Cohere API key and configuration.")