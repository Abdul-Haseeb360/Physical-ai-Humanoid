# RAG Knowledge Ingestion Pipeline

This pipeline extracts content from a Docusaurus book website, generates semantic embeddings using Cohere, and stores them in a Qdrant vector database for downstream retrieval.

## Prerequisites

- Python 3.9+
- `uv` package manager (or pip)
- Cohere API key
- Qdrant instance (local or cloud)

## Setup

1. **Install dependencies**:
   ```bash
   cd backend
   uv pip install -r requirements.txt
   # Or using pip:
   pip install -r requirements.txt
   ```

2. **Set up environment variables**:
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your Cohere API key and other configuration:
   ```env
   COHERE_API_KEY=your_cohere_api_key_here
   QDRANT_URL=http://localhost:6333  # or your Qdrant cloud URL
   # QDRANT_API_KEY=your_qdrant_api_key_here  # if required
   SOURCE_BASE_URL=https://physical-ai-humanoid-book-murex.vercel.app/
   CHUNK_SIZE=1000
   CHUNK_OVERLAP=100
   ```

3. **Start Qdrant (if using local instance)**:
   ```bash
   docker run -p 6333:6333 -p 6334:6334 \
       -e QDRANT__SERVICE__API_KEY=your-secret-key \
       --platform=amd64 \
       qdrant/qdrant
   ```

## Usage

### Basic Usage
```bash
cd backend
python main.py
```

### Command-Line Options
```bash
python main.py --source-url "https://example-docusaurus-site.com" \
               --chunk-size 1500 \
               --chunk-overlap 200 \
               --include-patterns "docs,guide" \
               --exclude-patterns "tags,category" \
               --content-selectors "main div.docItemContainer,article" \
               --collection-name "my-rag-collection" \
               --no-duplicates
```

Available options:
- `--source-url`: Base URL of the Docusaurus site to ingest
- `--chunk-size`: Size of text chunks for embedding (default: 1000)
- `--chunk-overlap`: Overlap between chunks (default: 100)
- `--include-patterns`: Comma-separated URL patterns to include
- `--exclude-patterns`: Comma-separated URL patterns to exclude
- `--content-selectors`: Comma-separated CSS selectors for content extraction
- `--no-duplicates`: Skip content that already exists in Qdrant
- `--collection-name`: Qdrant collection name (default: rag-chatbot)

## Configuration

The pipeline can be configured using environment variables in the `.env` file:

- `COHERE_API_KEY`: Your Cohere API key
- `QDRANT_URL`: URL for your Qdrant instance
- `QDRANT_API_KEY`: API key for Qdrant (if required)
- `SOURCE_BASE_URL`: Base URL of the Docusaurus site to scrape
- `CHUNK_SIZE`: Maximum size of text chunks (default: 1000)
- `CHUNK_OVERLAP`: Overlap between chunks (default: 100)
- `URL_PATTERNS_INCLUDE`: Comma-separated patterns to include in URL filtering
- `URL_PATTERNS_EXCLUDE`: Comma-separated patterns to exclude from URL filtering
- `CONTENT_SELECTORS`: Comma-separated CSS selectors for content extraction

## Features

- **Content Extraction**: Discovers and extracts content from Docusaurus sites using sitemap.xml
- **Configurable Chunking**: Splits content into appropriately sized chunks with overlap
- **Semantic Embeddings**: Uses Cohere's embedding models to generate semantic vectors
- **Duplicate Detection**: Skips content that already exists in Qdrant
- **Progress Tracking**: Detailed progress and timing information
- **Error Handling**: Comprehensive error handling with retry logic
- **URL Filtering**: Include/exclude patterns for selective ingestion
- **Custom Selectors**: Configurable CSS selectors for content extraction

## Architecture

The pipeline consists of the following components:

1. `get_all_urls()`: Discovers all page URLs using sitemap.xml
2. `extract_text_from_url()`: Extracts clean text content using CSS selectors
3. `chunk_text()`: Splits text into appropriately sized chunks
4. `embed()`: Generates semantic embeddings using Cohere API
5. `create_collection()`: Creates Qdrant collection for storage
6. `save_chunk_to_qdrant()`: Stores embeddings with metadata in Qdrant
7. `main()`: Orchestrates the complete pipeline

## Output

The pipeline stores content chunks with their embeddings in a Qdrant collection named "rag-chatbot" by default. Each entry contains:

- The original text content
- Embedding vector
- Source URL
- Page title
- Hierarchy path
- Creation timestamp
- Content hash for duplicate detection