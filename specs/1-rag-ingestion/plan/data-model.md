# Data Model: RAG Knowledge Ingestion Pipeline

## ContentChunk Entity

**Description**: Represents a segment of text extracted from a Docusaurus page

**Fields**:
- `id` (string): Unique identifier for the chunk (UUID)
- `text` (string): The actual text content of the chunk
- `url` (string): Source URL of the content
- `title` (string): Page title from the source
- `hierarchy_path` (string): Document hierarchy information (e.g., "Chapter 1 > Section 1.2")
- `created_at` (datetime): Timestamp of ingestion
- `metadata` (dict): Additional structured metadata (author, tags, etc.)

**Validation Rules**:
- `text` must not be empty
- `url` must be a valid URL
- `id` must be unique across all chunks

## EmbeddingVector Entity

**Description**: Represents the semantic embedding vector for a content chunk

**Fields**:
- `chunk_id` (string): Reference to the content chunk ID
- `vector` (list[float]): The embedding vector from Cohere (typically 512+ dimensions)
- `model_version` (string): Version of the embedding model used

**Validation Rules**:
- `chunk_id` must reference an existing ContentChunk
- `vector` must have consistent dimensions based on model
- `model_version` must be a valid Cohere model identifier

## IngestionJob Entity

**Description**: Represents a single execution of the ingestion pipeline

**Fields**:
- `id` (string): Unique identifier for the ingestion job
- `status` (string): Current status (pending, running, completed, failed)
- `progress` (float): Percentage of completion (0.0 to 100.0)
- `total_pages` (int): Number of pages to process
- `processed_pages` (int): Number of pages processed
- `start_time` (datetime): When the job started
- `end_time` (datetime): When the job completed/failed
- `error_log` (list): List of errors encountered during processing

**Validation Rules**:
- `status` must be one of the allowed values
- `progress` must be between 0.0 and 100.0
- `total_pages` must be non-negative
- `processed_pages` must not exceed `total_pages`

## Relationships

- One IngestionJob can process many ContentChunks
- One ContentChunk has one EmbeddingVector (1:1 relationship)
- EmbeddingVector references ContentChunk via `chunk_id`

## State Transitions (IngestionJob)

- `pending` → `running`: When the job starts processing
- `running` → `completed`: When all pages are successfully processed
- `running` → `failed`: When a critical error occurs
- `failed` → `running`: If the job is restarted after fixing issues