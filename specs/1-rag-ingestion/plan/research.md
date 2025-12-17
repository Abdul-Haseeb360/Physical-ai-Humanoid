# Research Document: RAG Knowledge Ingestion Pipeline

## Decision: Docusaurus Site Structure Analysis
**Rationale**: The target site https://physical-ai-humanoid-book-murex.vercel.app/ follows standard Docusaurus patterns with content in main divs and navigation elements that can be identified with common CSS selectors.
**Alternatives considered**:
- Manual URL listing vs. automated crawling
- Automated crawling was chosen for scalability and maintenance

## Decision: Cohere Embedding Model Selection
**Rationale**: Cohere's embed-multilingual-v3.0 model is optimal for technical content like robotics/AI documentation, with good performance on English text and 512-dimensional output vectors.
**Alternatives considered**:
- embed-english-v3.0: Good but multilingual handles diverse terminology better
- embed-english-light-v3.0: Faster but lower quality for complex technical content

## Decision: Qdrant Setup
**Rationale**: Local Docker setup is recommended for development and initial deployment, with easy migration path to cloud if needed. Provides full control over data and configuration.
**Alternatives considered**:
- Qdrant Cloud: Managed service but adds cost and dependency
- Local Docker: Free, controllable, and locally deployable

## Decision: Content Chunking Strategy
**Rationale**: Recursive character splitting with 1000-character chunks and 100-character overlap balances semantic coherence with embedding model limits. This preserves context while allowing for effective retrieval.
**Alternatives considered**:
- Sentence-based chunking: May create very uneven chunks
- Fixed token length: More complex to implement without tokenizers
- Recursive character splitting: Provides good balance of simplicity and effectiveness

## Decision: URL Discovery Method
**Rationale**: Sitemap.xml parsing combined with recursive crawling provides comprehensive coverage while respecting robots.txt and avoiding infinite loops.
**Alternatives considered**:
- Manual URL list: Not scalable
- Sitemap only: May miss dynamically generated pages
- Full recursive crawl: Risk of crawling irrelevant sections

## Decision: Error Handling Approach
**Rationale**: Implement retry with exponential backoff for API calls and continue processing when individual pages fail, logging errors for later review.
**Alternatives considered**:
- Stop on first error: Would prevent partial completion
- Retry indefinitely: Could cause infinite loops
- Exponential backoff with max attempts: Balances robustness with performance