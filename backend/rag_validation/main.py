#!/usr/bin/env python3
"""
Main entry point for RAG Ingestion Pipeline Validation system.
"""
import argparse
import sys
import os
from pathlib import Path

# Add the project root to the path so we can import from backend
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from rag_validation.config import Config


def run_data_integrity_validation():
    """Run data integrity validation"""
    from rag_validation.services.data_integrity_service import DataIntegrityService

    # For now, we'll use a placeholder list of URLs
    # In a real implementation, these would come from command line args or config
    source_urls = [
        "https://example.com/book/chapter1",  # Placeholder - would be real URLs in practice
        "https://example.com/book/chapter2"
    ]

    service = DataIntegrityService()
    result = service.run_data_integrity_validation(source_urls)

    print(f"Data integrity validation completed:")
    print(f"  - Run ID: {result.run_id}")
    print(f"  - Status: {result.run_status}")
    print(f"  - Total validations: {result.total_validations}")
    print(f"  - Passed: {result.passed_validations}")
    print(f"  - Failed: {result.failed_validations}")

    return result


def run_semantic_relevance_validation():
    """Run semantic relevance validation"""
    from rag_validation.services.semantic_relevance_service import SemanticRelevanceService

    # For now, we'll use a placeholder query
    # In a real implementation, this would come from command line args or config
    query_text = "What is the main concept discussed in this book?"
    expected_topic = "book concepts"  # Placeholder expected topic

    service = SemanticRelevanceService()
    result = service.run_semantic_relevance_validation(
        query_text=query_text,
        expected_topic=expected_topic
    )

    print(f"Semantic relevance validation completed:")
    print(f"  - Validation ID: {result.validation_id}")
    print(f"  - Status: {result.result_status}")
    print(f"  - Confidence Score: {result.confidence_score:.2f}")
    print(f"  - Total Results: {result.metrics.get('total_tests', 0)}")
    print(f"  - Passed: {result.metrics.get('passed_tests', 0)}")

    return result


def run_end_to_end_validation():
    """Run end-to-end pipeline validation"""
    from rag_validation.services.validation_orchestrator import ValidationOrchestrator

    # For now, we'll use placeholder values
    # In a real implementation, these would come from command line args or config
    source_urls = [
        "https://example.com/book/chapter1",  # Placeholder - would be real URLs in practice
        "https://example.com/book/chapter2"
    ]
    query_texts = [
        "What is the main concept discussed in this book?",
        "Explain the key methodologies mentioned"
    ]
    expected_topics = ["book concepts", "methodologies"]  # Placeholder expected topics

    orchestrator = ValidationOrchestrator()
    result = orchestrator.run_end_to_end_validation(
        source_urls=source_urls,
        query_texts=query_texts,
        expected_topics=expected_topics
    )

    print(f"End-to-end validation completed:")
    print(f"  - Run ID: {result.run_id}")
    print(f"  - Status: {result.run_status}")
    print(f"  - Total Validations: {result.total_validations}")
    print(f"  - Passed: {result.passed_validations}")
    print(f"  - Failed: {result.failed_validations}")
    print(f"  - Summary: {result.run_summary}")

    return result


def main():
    """Main function for the RAG validation CLI"""
    parser = argparse.ArgumentParser(
        description="RAG Ingestion Pipeline Validation Tool"
    )

    parser.add_argument(
        '--validation-type',
        choices=['integrity', 'relevance', 'end-to-end', 'all'],
        default='all',
        help='Type of validation to run (default: all)'
    )

    parser.add_argument(
        '--collection-name',
        help='Qdrant collection to validate (defaults to environment variable)'
    )

    parser.add_argument(
        '--output-dir',
        default='validation_results',
        help='Directory to save validation results (default: validation_results)'
    )

    parser.add_argument(
        '--config',
        help='Path to config file (defaults to .env in project root)'
    )

    # Add specific arguments for different validation types
    parser.add_argument(
        '--source-urls',
        nargs='+',
        help='List of source URLs to validate (for integrity validation)'
    )

    args = parser.parse_args()

    # Validate configuration
    config_errors = Config.validate()
    if config_errors:
        print("Configuration errors found:")
        for error in config_errors:
            print(f"  - {error}")
        sys.exit(1)

    # Set collection name from argument or environment
    if args.collection_name:
        os.environ['QDRANT_COLLECTION_NAME'] = args.collection_name

    # Create output directory if it doesn't exist
    output_path = Path(args.output_dir)
    output_path.mkdir(exist_ok=True)

    print(f"RAG Validation Tool - Running {args.validation_type} validation")
    print(f"Output directory: {output_path.absolute()}")

    # Run validation based on type
    if args.validation_type in ['integrity', 'all']:
        print("Running data integrity validation...")
        run_data_integrity_validation()

    if args.validation_type in ['relevance', 'all']:
        print("Running semantic relevance validation...")
        run_semantic_relevance_validation()

    if args.validation_type in ['end-to-end', 'all']:
        print("Running end-to-end pipeline validation...")
        run_end_to_end_validation()

    print("Validation completed.")


if __name__ == "__main__":
    main()