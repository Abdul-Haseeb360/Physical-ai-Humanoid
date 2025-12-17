# Data Model: RAG Ingestion Pipeline Validation

## Entities

### BookContent
**Description**: Represents the source material from the Docusaurus book site
- **content_id**: Unique identifier for the content chunk
- **source_url**: URL of the original content on the Docusaurus site
- **content_text**: The actual text content
- **metadata**: Additional information about the content (title, section, etc.)
- **ingestion_timestamp**: When the content was ingested into the system
- **checksum**: Hash of the original content for integrity validation

### VectorEmbedding
**Description**: Represents the semantic representations of book content stored in Qdrant database
- **embedding_id**: Unique identifier that matches the content_id
- **vector**: High-dimensional vector representation of the content
- **model_version**: Version of the embedding model used
- **embedding_timestamp**: When the embedding was created
- **source_content_id**: References the original BookContent
- **metadata**: Additional metadata for the embedding

### ValidationResult
**Description**: Represents the output of validation processes containing metrics and discrepancies
- **validation_id**: Unique identifier for the validation run
- **validation_timestamp**: When the validation was performed
- **source_content_id**: References the content being validated
- **validation_type**: Type of validation performed (integrity, relevance, end-to-end)
- **result_status**: Pass/fail status of the validation
- **metrics**: Quantitative metrics from the validation
- **discrepancies**: Details about any identified issues
- **confidence_score**: Confidence level in the validation result

### ValidationRun
**Description**: Represents a complete validation execution
- **run_id**: Unique identifier for the validation run
- **run_timestamp**: When the validation was started
- **run_status**: Current status (in-progress, completed, failed)
- **total_validations**: Number of individual validations performed
- **passed_validations**: Number of validations that passed
- **failed_validations**: Number of validations that failed
- **run_summary**: Summary of the validation run results
- **execution_details**: Additional details about the execution environment