# Quickstart Guide: RAG Knowledge Ingestion Pipeline

## Prerequisites

- Python 3.9 or higher
- `uv` package manager (install with `pip install uv` or via package manager)
- Cohere API key
- Qdrant instance (local Docker or cloud)

## Setup Instructions

### 1. Clone and Navigate to Backend Directory
```bash
mkdir -p backend
cd backend
```

### 2. Initialize Python Project with uv
```bash
uv init
```

### 3. Install Dependencies
```bash
uv add cohere qdrant-client requests beautifulsoup4 python-dotenv
```

### 4. Create Environment File
Create a `.env` file in the backend directory:
```env
COHERE_API_KEY=your_cohere_api_key_here
QDRANT_URL=http://localhost:6333  # or your Qdrant cloud URL
# QDRANT_API_KEY=your_qdrant_api_key_here  # if required
SOURCE_BASE_URL=https://physical-ai-humanoid-book-murex.vercel.app/
CHUNK_SIZE=1000
CHUNK_OVERLAP=100
```

### 5. Start Qdrant (if using local instance)
```bash
docker run -p 6333:6333 -p 6334:6334 \
    -e QDRANT__SERVICE__API_KEY=your-secret-key \
    --platform=amd64 \
    qdrant/qdrant
```

### 6. Run the Ingestion Pipeline
```bash
python main.py
```

## Configuration Options

- `CHUNK_SIZE`: Adjust the size of text chunks (default: 1000 characters)
- `CHUNK_OVERLAP`: Set overlap between chunks to preserve context (default: 100 characters)
- `SOURCE_BASE_URL`: Change to any Docusaurus site you want to index

## Troubleshooting

- If you get API rate limit errors, reduce the concurrency or add delays between requests
- If content extraction fails, check the CSS selectors in the extraction function
- If Qdrant connection fails, verify your URL and API key