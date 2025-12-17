# Agent Context Update Notes

## Technologies Added to Context

### Backend Stack
- Python 3.9+ for backend processing
- uv for fast dependency management
- Cohere Python client for embeddings
- Qdrant Python client for vector storage
- requests and BeautifulSoup4 for web scraping
- python-dotenv for environment management

### Architecture Patterns
- Single-file implementation (main.py) with specific functions:
  - get_all_urls: URL discovery from Docusaurus site
  - extract_text_from_url: Content extraction with BeautifulSoup
  - chunk_text: Recursive text splitting with overlap
  - embed: Cohere API integration for semantic embeddings
  - create_collection: Qdrant collection setup
  - save_chunk_to_qdrant: Vector storage with metadata
  - main: Pipeline orchestration

### Data Models
- ContentChunk: Text content with source metadata
- EmbeddingVector: Semantic vectors linked to content
- IngestionJob: Pipeline execution tracking

### Configuration Management
- Environment variables for API keys and settings
- Flexible chunking parameters
- CSS selectors for content extraction
- Error handling and retry mechanisms

## Integration Notes
- The system integrates Docusaurus content extraction with Cohere embeddings and Qdrant storage
- Designed for the specific URL: https://physical-ai-humanoid-book-murex.vercel.app/
- Collection name fixed as "rag-chatbot" per requirements
- All functionality contained in a single main.py file as specified