# Quickstart Guide: RAG Agent Development with OpenAI Agents SDK and FastAPI

## Prerequisites

- Python 3.11 or higher
- pip package manager
- Access to OpenAI API (API key)
- Access to Qdrant vector database (URL and API key)
- Access to Cohere API for embeddings (API key)

## Setup

### 1. Clone and Navigate to Project
```bash
git clone <repository-url>
cd <project-directory>
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables
Copy the `.backend.env` template and update with your keys:
```bash
cp .backend.env .env
# Edit .env to add your API keys
```

## Running the Service

### Option 1: Run Directly with Python
```bash
python -m uvicorn backend.src.rag_agent.api.main:app --reload --port 8000
```

### Option 2: Run with Docker
```bash
docker-compose up --build
```

### 3. Verify Service is Running
Open your browser or use curl to check the health endpoint:
```bash
curl http://localhost:8000/api/health
```

## Making Your First Query

### Using curl:
```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your_api_key" \
  -d '{
    "query": "What are the key principles of humanoid robotics?"
  }'
```

### Using Python:
```python
import requests

response = requests.post(
    "http://localhost:8000/api/query",
    json={"query": "What are the key principles of humanoid robotics?"},
    headers={"X-API-Key": "your_api_key"}
)

print(response.json())
```

## Expected Response Format

```json
{
  "answer": "The key principles of humanoid robotics include...",
  "sources": [
    {
      "document_id": "ch01_introduction",
      "content_snippet": "Humanoid robotics combines principles of...",
      "section": "Chapter 1: Introduction",
      "similarity_score": 0.87
    }
  ],
  "confidence": 0.92,
  "timestamp": "2023-12-15T10:30:00.123456",
  "query_id": "query_abc123"
}
```

## Development

### Running Tests
```bash
# All tests
python -m pytest

# Unit tests only
python -m pytest tests/unit/

# Integration tests only
python -m pytest tests/integration/

# Contract tests only
python -m pytest tests/contract/
```

### API Documentation
The API documentation is automatically available at:
- Interactive docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc
- OpenAPI spec: http://localhost:8000/openapi.json

## Configuration

### Environment Variables
- `OPENAI_API_KEY`: Your OpenAI API key
- `COHERE_API_KEY`: Your Cohere API key
- `QDRANT_API_KEY`: Your Qdrant API key
- `QDRANT_URL`: URL to your Qdrant instance
- `LOG_LEVEL`: Logging level (INFO, DEBUG, WARNING, ERROR)
- `DEBUG`: Enable debug mode (true/false)
- `MAX_CONCURRENT_QUERIES`: Maximum concurrent queries (default: 100)

### Rate Limiting
The API is rate-limited to 100 requests per minute per IP address.

### Authentication
API key authentication is required in production mode via the `X-API-Key` header.

## Deployment

### Docker Deployment
The application includes Docker configuration for easy deployment:

```bash
# Build and run with Docker Compose
docker-compose up --build

# Run in detached mode
docker-compose up --build -d
```

### Production Deployment
For production, ensure:
1. Environment variables are securely set
2. Qdrant database is properly configured with book content
3. API keys are securely stored
4. SSL/TLS is configured for HTTPS
5. Rate limiting and security headers are appropriate for your use case

## Troubleshooting

### Common Issues:

1. **API Key Errors**: Verify all API keys are correctly set in the `.env` file
2. **Qdrant Connection**: Ensure Qdrant database is running and accessible with proper API key
3. **Rate Limits**: Check if you're hitting API rate limits from OpenAI or Cohere
4. **CORS Issues**: If using from browser, configure appropriate CORS origins in main.py

### Debugging:
Enable debug logging by setting:
```env
LOG_LEVEL=DEBUG
DEBUG=True
```

## Architecture

### Components
1. **API Layer**: FastAPI endpoints in `backend/src/rag_agent/api/`
2. **Agent Logic**: RAG Agent implementation in `backend/src/rag_agent/agent.py`
3. **Retrieval Tool**: Qdrant integration in `backend/src/rag_agent/retrieval_tool.py`
4. **Models**: Pydantic models in `backend/src/rag_agent/api/models.py`
5. **Configuration**: Settings management in `backend/src/rag_agent/config/settings.py`

### Data Flow
1. Query arrives at `/api/query` endpoint
2. Request is validated using Pydantic models
3. Retrieval tool queries Qdrant for relevant context
4. RAG Agent generates response using context
5. Response is formatted and returned to user

## Next Steps

1. Populate your Qdrant database with book content
2. Tune the agent's system message for your specific content
3. Adjust rate limiting based on your requirements
4. Add additional monitoring and observability as needed
5. Set up proper production deployment with SSL and security