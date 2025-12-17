# Contract: RAG Validation CLI Interface

## Overview
Command-line interface for validating RAG ingestion pipeline. The tool provides commands for different types of validation and configuration options.

## Commands

### Main Validation Command
```
python -m rag_validation.main [options]
```

**Options:**
- `--validation-type <type>`: Type of validation to run (integrity|relevance|end-to-end|all)
- `--collection-name <name>`: Qdrant collection to validate (defaults to environment variable)
- `--output-dir <path>`: Directory to save validation results (defaults to validation_results/)
- `--config <path>`: Path to config file (defaults to .env in project root)
- `--help`: Show help information

### Example Usage
```bash
# Run all validation types
python -m rag_validation.main --validation-type all

# Run only data integrity validation
python -m rag_validation.main --validation-type integrity

# Run with custom output directory
python -m rag_validation.main --validation-type end-to-end --output-dir /tmp/validation_output
```

## Configuration
The validation tool expects the following environment variables to be set:

- `QDRANT_URL`: URL of the Qdrant Cloud instance
- `QDRANT_API_KEY`: API key for Qdrant access
- `COHERE_API_KEY`: API key for Cohere embedding service
- `QDRANT_COLLECTION_NAME`: Name of the vector collection to validate
- `VALIDATION_THRESHOLD`: Minimum similarity threshold for validation (default: 0.8)

## Output Format
The validation tool outputs results in JSON format with the following structure:

```json
{
  "validation_id": "unique-identifier",
  "timestamp": "2025-12-15T10:30:00Z",
  "validation_type": "integrity|relevance|end-to-end",
  "status": "passed|failed|partial",
  "metrics": {
    "total_tests": 100,
    "passed_tests": 95,
    "failed_tests": 5,
    "success_rate": 0.95
  },
  "details": {
    "discrepancies": [],
    "confidence_scores": [],
    "execution_time": 120.5
  }
}
```