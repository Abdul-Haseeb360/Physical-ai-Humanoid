# Quickstart Guide: RAG Chatbot Frontend Integration

**Feature**: RAG Chatbot Frontend Integration with Docusaurus Book
**Date**: 2025-12-16
**Branch**: 002-rag-chatbot-frontend

## Overview
This guide provides quick setup instructions for the RAG chatbot integration with the Docusaurus documentation site.

## Prerequisites
- Node.js 18+ installed
- Yarn or npm package manager
- Access to the RAG backend service (FastAPI running on port 8000)
- Docusaurus project set up in `physical-ai-book/` directory

## Setup Instructions

### 1. Clone and Install Dependencies
```bash
# Navigate to the Docusaurus directory
cd physical-ai-book/

# Install required dependencies
npm install
# or
yarn install
```

### 2. Start the RAG Backend Service
```bash
# In a separate terminal, navigate to backend directory
cd backend/

# Set up environment variables (use your actual API keys)
cp .env.example .env
# Edit .env with your API keys

# Start the backend service
python -m uvicorn backend.src.rag_agent.api.main:app --reload --port 8000
```

### 3. Integrate Chatbot Component
The chatbot component will be added to the Docusaurus layout to appear on all documentation pages.

### 4. Configure API Communication
- The frontend will communicate with the backend via HTTP requests
- CORS is configured to allow local frontend access
- Default backend URL is `http://localhost:8000`

## Running the Application

### Development Mode
```bash
# Terminal 1: Start the RAG backend
cd backend/
python -m uvicorn backend.src.rag_agent.api.main:app --reload --port 8000

# Terminal 2: Start the Docusaurus frontend
cd physical-ai-book/
npm run start
# or
yarn start
```

### Production Build
```bash
# Build the Docusaurus site with the chatbot component
cd physical-ai-book/
npm run build

# Serve the built site
npm run serve
```

## Key Features

### Text Selection Integration
- Select text on any documentation page
- Click the chatbot icon to ask questions about selected text
- Context is automatically sent with your query

### Chat Interface
- Persistent chat panel that works across all documentation pages
- Conversation history maintained during the session
- Source citations displayed with responses

### Error Handling
- Graceful degradation when backend is unavailable
- User-friendly error messages
- Loading states during query processing

## Testing the Integration

### Manual Testing
1. Navigate to any documentation page
2. Verify the chatbot icon appears
3. Open the chat interface
4. Submit a question about the book content
5. Verify response appears with proper citations
6. Test text selection feature by selecting text and asking a question about it

### API Testing
```bash
# Test the RAG backend directly
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is humanoid robotics?",
    "context": {
      "currentPageUrl": "https://example.com/page",
      "currentPageTitle": "Example Page"
    }
  }'
```

## Troubleshooting

### Common Issues
- **Backend not responding**: Ensure the FastAPI backend is running on port 8000
- **CORS errors**: Verify CORS settings in the backend configuration
- **Component not rendering**: Check that the chatbot component is properly integrated into the Docusaurus layout

### Backend Connection
If the frontend cannot connect to the backend:
1. Verify the backend service is running
2. Check that the API endpoint URL is correctly configured
3. Confirm CORS settings allow the frontend origin