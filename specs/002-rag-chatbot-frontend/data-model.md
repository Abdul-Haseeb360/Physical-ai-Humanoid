# Data Model: RAG Chatbot Frontend Integration

**Feature**: RAG Chatbot Frontend Integration with Docusaurus Book
**Date**: 2025-12-16
**Branch**: 002-rag-chatbot-frontend

## Frontend Data Entities

### ChatMessage
Represents a single message in the conversation between user and RAG agent

**Fields**:
- `id`: string - Unique identifier for the message
- `content`: string - The text content of the message
- `sender`: "user" | "agent" - Identifies who sent the message
- `timestamp`: Date - When the message was created/sent
- `status`: "sent" | "pending" | "error" - Current status of the message
- `sources?`: Array<SourceReference> - Optional sources referenced by agent response

**Relationships**:
- Belongs to one `ChatSession`

### ChatSession
Represents a user's conversation session containing message history

**Fields**:
- `id`: string - Unique identifier for the session
- `messages`: Array<ChatMessage> - Ordered list of messages in the session
- `createdAt`: Date - When the session was started
- `lastActiveAt`: Date - When the last message was sent
- `context?`: QueryContext - Optional context for the session

**Relationships**:
- Contains many `ChatMessage`
- Associated with optional `QueryContext`

### QueryContext
Contains additional context for the query, such as selected text or current page information

**Fields**:
- `selectedText?`: string - Text selected by user when submitting query
- `currentPageUrl?`: string - URL of the page where query was submitted
- `currentPageTitle?`: string - Title of the current page
- `additionalContext?`: string - Any additional context provided by user

**Relationships**:
- Referenced by one `ChatSession` (optional)

### SourceReference
Represents a source document referenced by the RAG agent response

**Fields**:
- `documentId`: string - Identifier for the source document
- `title`: string - Title of the source document
- `url`: string - URL to the source document
- `contentSnippet`: string - Snippet of content that was referenced
- `similarityScore`: number - How relevant this source was to the query (0-1)

**Relationships**:
- Referenced by `ChatMessage` (optional, only for agent responses)

## Frontend State Model

### ChatUIState
Represents the state of the chat interface

**Fields**:
- `isOpen`: boolean - Whether the chat interface is currently open
- `isLoading`: boolean - Whether a response is currently being loaded
- `error?`: string - Any error message to display
- `currentInput`: string - Current text in the input field
- `selectedText?`: string - Currently selected text on the page
- `session?: ChatSession` - Current active session

## API Request/Response Models

### QueryRequest
Model for sending queries to the backend RAG service

**Fields**:
- `query`: string - The user's question
- `context?`: QueryContext - Additional context for the query
- `sessionId?`: string - Optional session identifier for conversation continuity

### QueryResponse
Model for receiving responses from the backend RAG service

**Fields**:
- `answer`: string - The agent's response to the query
- `sources`: Array<SourceReference> - Sources used to generate the answer
- `queryId`: string - Identifier for the original query
- `confidence?: number` - Confidence score for the response (0-1)