# Quickstart: RAG Ingestion Pipeline Validation

## Prerequisites

- Python 3.11 or higher
- Access to Qdrant Cloud instance
- Cohere API key
- Git

## Setup

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd Physical-ai-Humanoid
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   # Or install required packages directly:
   pip install qdrant-client cohere python-dotenv pytest
   ```

4. Set up environment variables:
   Create a `.env` file in the project root with the following:
   ```
   QDRANT_URL=your_qdrant_cloud_url
   QDRANT_API_KEY=your_qdrant_api_key
   COHERE_API_KEY=your_cohere_api_key
   QDRANT_COLLECTION_NAME=your_collection_name
   ```

## Running Validation

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Run the validation script:
   ```bash
   python -m rag_validation.main
   ```

3. Or run specific validation tests:
   ```bash
   python -m pytest rag_validation/tests/ -v
   ```

## Configuration

The validation system can be configured through environment variables or by modifying the `config.py` file:

- `QDRANT_URL`: URL of your Qdrant Cloud instance
- `QDRANT_API_KEY`: API key for accessing Qdrant
- `COHERE_API_KEY`: API key for Cohere embedding service
- `QDRANT_COLLECTION_NAME`: Name of the collection containing embeddings
- `VALIDATION_THRESHOLD`: Minimum similarity score for validation (default: 0.8)

## Validation Types

The system performs three types of validation:

1. **Data Integrity Validation**: Compares source content with stored embeddings
2. **Semantic Relevance Validation**: Tests retrieval accuracy with known queries
3. **End-to-End Pipeline Validation**: Validates the complete pipeline flow

## Output

Validation results are logged to the console and saved to `validation_results/` directory in JSON format. Each validation run creates a detailed report with metrics, discrepancies, and confidence scores.