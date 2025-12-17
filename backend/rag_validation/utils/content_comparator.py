from typing import List, Dict, Any, Tuple
from rag_validation.utils.metrics import calculate_similarity_score, calculate_checksum, validate_checksum


class ContentComparator:
    """Utility class for comparing content and identifying discrepancies"""

    @staticmethod
    def compare_content_texts(
        source_text: str,
        target_text: str,
        threshold: float = 0.8
    ) -> Tuple[bool, float, List[Dict[str, Any]]]:
        """
        Compare two content texts and return whether they match based on threshold,
        the similarity score, and any discrepancies found
        """
        similarity_score = calculate_similarity_score(source_text, target_text)

        if similarity_score >= threshold:
            return True, similarity_score, []

        # Identify specific discrepancies
        discrepancies = []
        if len(source_text) != len(target_text):
            discrepancies.append({
                'type': 'length_mismatch',
                'source_length': len(source_text),
                'target_length': len(target_text),
                'difference': abs(len(source_text) - len(target_text))
            })

        if source_text != target_text:
            discrepancies.append({
                'type': 'content_mismatch',
                'similarity_score': similarity_score,
                'threshold': threshold
            })

        return False, similarity_score, discrepancies

    @staticmethod
    def compare_content_with_checksum(
        source_text: str,
        target_text: str,
        expected_checksum: str = None
    ) -> Tuple[bool, List[Dict[str, Any]]]:
        """
        Compare content using checksum validation
        """
        discrepancies = []

        # If expected checksum is provided, validate against it
        if expected_checksum:
            is_valid = validate_checksum(source_text, expected_checksum)
            if not is_valid:
                discrepancies.append({
                    'type': 'checksum_mismatch',
                    'expected_checksum': expected_checksum,
                    'actual_checksum': calculate_checksum(source_text)
                })

        # Compare source and target texts
        if source_text != target_text:
            discrepancies.append({
                'type': 'content_mismatch',
                'source_sample': source_text[:100] + "..." if len(source_text) > 100 else source_text,
                'target_sample': target_text[:100] + "..." if len(target_text) > 100 else target_text
            })

        return len(discrepancies) == 0, discrepancies

    @staticmethod
    def find_missing_content(
        source_contents: List[Dict[str, Any]],
        target_contents: List[Dict[str, Any]],
        id_field: str = 'content_id'
    ) -> List[Dict[str, Any]]:
        """
        Find content that exists in source but is missing in target
        """
        source_ids = {item[id_field] for item in source_contents}
        target_ids = {item[id_field] for item in target_contents}

        missing_ids = source_ids - target_ids
        missing_items = [item for item in source_contents if item[id_field] in missing_ids]

        return missing_items

    @staticmethod
    def find_modified_content(
        source_contents: List[Dict[str, Any]],
        target_contents: List[Dict[str, Any]],
        id_field: str = 'content_id',
        content_field: str = 'content_text',
        threshold: float = 0.8
    ) -> List[Dict[str, Any]]:
        """
        Find content that exists in both but has been modified beyond the threshold
        """
        modified_items = []

        # Create a mapping from ID to content for target
        target_map = {item[id_field]: item for item in target_contents}

        for source_item in source_contents:
            source_id = source_item[id_field]
            if source_id in target_map:
                target_item = target_map[source_id]
                source_text = source_item[content_field]
                target_text = target_item[content_field]

                is_match, similarity_score, discrepancies = ContentComparator.compare_content_texts(
                    source_text, target_text, threshold
                )

                if not is_match:
                    modified_items.append({
                        'id': source_id,
                        'similarity_score': similarity_score,
                        'discrepancies': discrepancies,
                        'source_content': source_text[:100] + "..." if len(source_text) > 100 else source_text,
                        'target_content': target_text[:100] + "..." if len(target_text) > 100 else target_text
                    })

        return modified_items