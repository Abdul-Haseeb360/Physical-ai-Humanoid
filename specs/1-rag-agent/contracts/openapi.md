# OpenAPI Contract for RAG Agent API

## Query Endpoint

### POST /api/query
**Description**: Submit a natural language query about book content and receive a response grounded in the source material.

**Request**:
```json
{
  "query": "string (required) - The natural language question from the user",
  "context": "string (optional) - Additional context to help with the query"
}
```

**Response (200 OK)**:
```json
{
  "answer": "string (required) - The agent's response to the user's query",
  "sources": [
    {
      "document_id": "string (required) - Identifier for the source document",
      "content_snippet": "string (required) - The specific text snippet used",
      "section": "string (optional) - Section or chapter reference",
      "page_number": "number (optional) - Page number if applicable",
      "similarity_score": "number (required) - How relevant this source was to the query"
    }
  ],
  "confidence": "number (optional) - Confidence score for the response (0-1)",
  "query_id": "string (optional) - Unique identifier for the original query"
}
```

**Error Responses**:
- **400 Bad Request**: Query is empty or invalid format
- **422 Unprocessable Entity**: Query validation failed
- **500 Internal Server Error**: Agent or retrieval service unavailable

**Validation Rules**:
- Query must be between 1 and 1000 characters
- Query must not be empty or contain only whitespace
- Context, if provided, must be less than 5000 characters

### GET /api/health
**Description**: Check the health status of the RAG agent service.

**Response (200 OK)**:
```json
{
  "status": "string (required) - Health status ('healthy', 'degraded', 'unhealthy')",
  "timestamp": "string (required) - ISO 8601 timestamp",
  "services": {
    "agent": "boolean - Status of the OpenAI agent service",
    "retrieval": "boolean - Status of the Qdrant retrieval service",
    "api": "boolean - Status of the API service"
  }
}
```

## Security and Rate Limiting

### Rate Limiting
- Default: 100 requests per minute per IP address
- Burst: 200 requests allowed in 1-minute window

### Authentication
- Optional API key in header: `X-API-Key: <api_key>`
- Required for production deployment
- Optional for development/testing

## Performance Requirements
- Response time: < 10 seconds for 95% of requests
- Availability: 99.9% uptime during business hours
- Concurrency: Support for 100 concurrent requests