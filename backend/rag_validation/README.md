# RAG Ingestion Pipeline Validation

This package provides tools to validate the correctness and reliability of a Retrieval-Augmented Generation (RAG) data pipeline. It retrieves previously embedded book content from the Qdrant vector database and tests the end-to-end ingestion pipeline to ensure data integrity, semantic relevance, and system correctness.

## Features

- **Data Integrity Validation**: Validates that content is correctly preserved from source to vector database
- **Semantic Relevance Validation**: Tests that retrieved content is semantically relevant to queries
- **End-to-End Pipeline Validation**: Verifies the complete flow from content extraction to retrieval
- **Comprehensive Reporting**: Provides detailed validation reports with metrics and discrepancies

## Prerequisites

- Python 3.11+
- Access to Qdrant Cloud instance
- Cohere API key
- Required Python packages (see requirements.txt)

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd Physical-ai-Humanoid
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

Create a `.env` file in the project root with the following variables:

```env
QDRANT_URL=your_qdrant_cloud_url
QDRANT_API_KEY=your_qdrant_api_key
COHERE_API_KEY=your_cohere_api_key
QDRANT_COLLECTION_NAME=your_collection_name
VALIDATION_THRESHOLD=0.8
LOG_LEVEL=INFO
```

## Usage

### Command Line Interface

Run validation using the command line interface:

```bash
# Run all validation types
python -m backend.rag_validation.main --validation-type all

# Run only data integrity validation
python -m backend.rag_validation.main --validation-type integrity

# Run semantic relevance validation
python -m backend.rag_validation.main --validation-type relevance

# Run end-to-end validation
python -m backend.rag_validation.main --validation-type end-to-end

# Specify custom output directory
python -m backend.rag_validation.main --validation-type all --output-dir /path/to/output
```

### Available Options

- `--validation-type`: Type of validation to run (integrity, relevance, end-to-end, all)
- `--collection-name`: Qdrant collection to validate (overrides environment variable)
- `--output-dir`: Directory to save validation results (default: validation_results)
- `--source-urls`: List of source URLs to validate (for integrity validation)

## Architecture

The validation system is organized into several modules:

- `retrieval/`: Handles content retrieval from sources and Qdrant database
- `embedding/`: Manages text embedding using Cohere
- `services/`: Core validation logic and orchestration
- `models/`: Data models for validation entities
- `utils/`: Helper functions and utilities
- `tests/`: Unit and integration tests

## Validation Process

### Data Integrity Validation
1. Retrieves content from source URLs
2. Retrieves corresponding content from Qdrant
3. Compares content using similarity measures and checksums
4. Reports any discrepancies

### Semantic Relevance Validation
1. Generates embeddings for query text
2. Performs similarity search in Qdrant
3. Evaluates relevance of retrieved results
4. Calculates confidence scores

### End-to-End Validation
1. Orchestrates all validation types
2. Aggregates results and metrics
3. Provides comprehensive validation report

## Output

Validation results are saved in JSON format to the specified output directory. Each validation run creates a detailed report with:

- Validation metrics and success rates
- Discrepancies and error details
- Performance measurements
- Confidence scores

## Testing

Run the test suite to verify the validation system:

```bash
# Run all tests
python -m pytest backend/rag_validation/tests/ -v

# Run specific test types
python -m pytest backend/rag_validation/tests/test_data_integrity.py
python -m pytest backend/rag_validation/tests/test_semantic_relevance.py
python -m pytest backend/rag_validation/tests/test_end_to_end.py
```

## Development

The code follows Python best practices and includes comprehensive unit and integration tests. When adding new features:

1. Follow the existing code structure and naming conventions
2. Add appropriate unit tests
3. Update documentation as needed
4. Ensure all tests pass before committing

## Troubleshooting

- **Configuration errors**: Verify all required environment variables are set
- **Connection issues**: Check Qdrant URL and API key validity
- **API limits**: Ensure sufficient Cohere API quota for embedding operations
- **Content retrieval**: Verify source URLs are accessible and contain valid content