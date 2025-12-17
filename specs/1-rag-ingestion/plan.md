# Implementation Plan: RAG Knowledge Ingestion Pipeline

**Feature**: RAG Knowledge Ingestion Pipeline for Docusaurus Book
**Created**: 2025-12-13
**Status**: Draft
**Author**: Claude Code Assistant

## Technical Context

### Overview
The RAG Knowledge Ingestion Pipeline will extract content from the deployed Docusaurus book at https://physical-ai-humanoid-book-murex.vercel.app/, generate semantic embeddings using Cohere, and store them in a Qdrant vector database. The implementation will be contained in a single Python file (main.py) with specific functions as outlined.

### Architecture
- **Backend**: Python with uv package manager
- **Embeddings**: Cohere API for semantic embeddings
- **Storage**: Qdrant vector database
- **Content Source**: Docusaurus website (https://physical-ai-humanoid-book-murex.vercel.app/)
- **Sitemap URL**: (https://physical-ai-humanoid-book-murex.vercel.app/sitemap.xml)

### Core Components
1. `get_all_urls` - Discover and fetch all page URLs from the Docusaurus site
2. `extract_text_from_url` - Extract clean text content from each URL
3. `chunk_text` - Split text into appropriate chunks for embedding
4. `embed` - Generate embeddings using Cohere API
5. `create_collection` - Create Qdrant collection named "rag-chatbot"
6. `save_chunk_to_qdrant` - Store embeddings and metadata in Qdrant
7. `main` - Execute the complete pipeline

### Technology Stack
- **Language**: Python 3.9+
- **Package Manager**: uv (for fast dependency management)
- **Web Scraping**: requests, BeautifulSoup4 for content extraction
- **Embeddings**: Cohere Python client
- **Vector Database**: Qdrant Python client
- **Configuration**: Python-dotenv for environment management

### Unknowns
- Cohere API key availability and rate limits [RESOLVED: Using embed-multilingual-v3.0 model with standard rate limits]
- Qdrant instance setup (local or cloud) [RESOLVED: Local Docker recommended for development]
- Specific content structure of the target Docusaurus site [RESOLVED: Standard Docusaurus patterns with common CSS selectors]
- Optimal chunk size for embeddings [RESOLVED: 1000-character chunks with 100-character overlap]
- Specific CSS selectors for content extraction [RESOLVED: Using 'main div.docItemContainer' and 'article' selectors]

## Constitution Check

### I. Technical Accuracy
- Embeddings will be generated using proven Cohere models
- Content extraction will preserve semantic meaning
- Proper error handling for API calls and data processing

### II. Conceptual Clarity
- Functions will have clear, single responsibilities
- Code will be well-documented with docstrings
- Pipeline flow will be logical and traceable

### III. Practical Reproducibility
- All dependencies will be specified in requirements
- Environment setup will be documented
- Configuration will be externalized via environment variables

### IV. Engineering Rigor
- Proper input validation and error handling
- Logging for monitoring and debugging
- Idempotent operations where possible

### V. Consistency
- Follow Python best practices and PEP 8
- Consistent naming conventions
- Uniform error handling approach

## Phase 0: Research & Unknown Resolution

### Research Task 1: Docusaurus Site Structure Analysis
**Objective**: Analyze the structure of https://physical-ai-humanoid-book-murex.vercel.app/ to identify content selectors and URL patterns

**Approach**:
- Use web scraping tools to map the site structure
- Identify common HTML patterns for content extraction
- Document URL patterns for comprehensive crawling

### Research Task 2: Cohere Embedding Models Evaluation
**Objective**: Select appropriate Cohere embedding model for technical content

**Approach**:
- Compare available Cohere models for technical/educational content
- Consider token limits and rate limits
- Evaluate embedding quality for retrieval tasks

### Research Task 3: Qdrant Setup Options
**Objective**: Determine optimal Qdrant deployment approach

**Approach**:
- Evaluate local Docker setup vs cloud service
- Consider scalability requirements
- Document setup and configuration procedures

### Research Task 4: Content Chunking Strategy
**Objective**: Determine optimal text chunking approach for technical content

**Approach**:
- Analyze typical document structure in the target book
- Consider semantic boundaries (sections, paragraphs)
- Balance between context preservation and embedding limits

## Phase 1: Design & Contracts

### Data Model

#### ContentChunk Entity
- **id**: Unique identifier for the chunk
- **text**: The actual text content of the chunk
- **url**: Source URL of the content
- **title**: Page title from the source
- **hierarchy_path**: Document hierarchy information (e.g., section, subsection)
- **created_at**: Timestamp of ingestion
- **metadata**: Additional structured metadata

#### EmbeddingVector Entity
- **chunk_id**: Reference to the content chunk
- **vector**: The embedding vector from Cohere
- **similarity_score**: For retrieval operations (computed at query time)

#### IngestionJob Entity
- **id**: Unique identifier for the ingestion job
- **status**: Current status (pending, running, completed, failed)
- **progress**: Percentage of completion
- **total_pages**: Number of pages to process
- **processed_pages**: Number of pages processed
- **start_time**: When the job started
- **end_time**: When the job completed/failed

### API Contracts
N/A - This is a backend processing pipeline, not a web API service.

### Environment Variables
- `COHERE_API_KEY`: API key for Cohere embeddings service
- `QDRANT_URL`: URL for Qdrant instance (if not local)
- `QDRANT_API_KEY`: API key for Qdrant (if required)
- `SOURCE_BASE_URL`: Base URL of the Docusaurus site to scrape
- `CHUNK_SIZE`: Maximum size of text chunks (default: 512 tokens)
- `CHUNK_OVERLAP`: Overlap between chunks (default: 50 tokens)

## Phase 2: Implementation Approach

### Backend Project Setup
1. Create `backend/` directory
2. Initialize Python project with `uv`
3. Install required dependencies:
   - `cohere`
   - `qdrant-client`
   - `requests`
   - `beautifulsoup4`
   - `python-dotenv`

### Function Implementation Strategy
1. **`get_all_urls`**: Implement breadth-first search to discover all pages
2. **`extract_text_from_url`**: Use BeautifulSoup to extract clean text content
3. **`chunk_text`**: Implement recursive text splitting with overlap
4. **`embed`**: Call Cohere API to generate embeddings
5. **`create_collection`**: Initialize Qdrant collection with appropriate vector size
6. **`save_chunk_to_qdrant`**: Store chunk with embedding and metadata
7. **`main`**: Orchestrate the complete pipeline with error handling

### Error Handling Strategy
- Retry mechanisms for API calls
- Graceful degradation when pages fail to load
- Logging for debugging and monitoring
- Validation of API responses

### Testing Approach
- Unit tests for each function
- Integration tests for end-to-end pipeline
- Mock tests for external API calls

## Risk Analysis

### High-Risk Items
1. **API Rate Limits**: Cohere and potentially Qdrant have rate limits that could affect large-scale ingestion
2. **Content Structure Variations**: Different pages may have different HTML structures requiring adaptive extraction
3. **Large Document Processing**: Very large pages may exceed embedding model limits

### Mitigation Strategies
1. Implement exponential backoff for API calls
2. Use flexible CSS selectors with fallbacks for content extraction
3. Implement chunking that respects document structure
4. Add comprehensive logging for troubleshooting

## Success Criteria Alignment

- **SC-001**: 95% of pages from a typical Docusaurus book (100+ pages) are successfully ingested within 30 minutes
- **SC-002**: Embedding generation achieves 99% success rate under normal Cohere API conditions
- **SC-003**: Content is stored with semantic accuracy that enables relevant retrieval for 90% of test queries
- **SC-004**: System can handle Docusaurus books up to 1000 pages without performance degradation
- **SC-005**: Ingestion process provides clear status updates every 30 seconds during operation
- **SC-006**: Content retrieval latency remains under 500ms for 95% of queries after ingestion completes