from app.schemas.contract_comparison import (
    ContractComparison,
    ChangeType,
)


def normalize_text(text: str) -> str:
    """Normalize whitespace for evidence comparison."""
    return " ".join(text.split())


def validate_comparison_evidence(
    result: ContractComparison,
    original_text: str,
    revised_text: str,
) -> ContractComparison:
    """
    Remove comparison entries whose clause evidence
    cannot be found in the corresponding source contract.
    """

    normalized_original = normalize_text(original_text)
    normalized_revised = normalize_text(revised_text)

    valid_comparisons = []

    for comparison in result.comparisons:

        if comparison.change_type == ChangeType.ADDED:
            if not comparison.new_clause:
                continue

            if normalize_text(comparison.new_clause) not in normalized_revised:
                continue

        elif comparison.change_type == ChangeType.REMOVED:
            if not comparison.old_clause:
                continue

            if normalize_text(comparison.old_clause) not in normalized_original:
                continue

        elif comparison.change_type == ChangeType.MODIFIED:
            if not comparison.old_clause or not comparison.new_clause:
                continue

            if normalize_text(comparison.old_clause) not in normalized_original:
                continue

            if normalize_text(comparison.new_clause) not in normalized_revised:
                continue

        elif comparison.change_type == ChangeType.UNCHANGED:
            if not comparison.old_clause or not comparison.new_clause:
                continue

            if normalize_text(comparison.old_clause) not in normalized_original:
                continue

            if normalize_text(comparison.new_clause) not in normalized_revised:
                continue

        comparison.legal_conclusion = False
        valid_comparisons.append(comparison)

    result.comparisons = valid_comparisons

    result.added_clauses = sum(
        c.change_type == ChangeType.ADDED
        for c in valid_comparisons
    )

    result.removed_clauses = sum(
        c.change_type == ChangeType.REMOVED
        for c in valid_comparisons
    )

    result.modified_clauses = sum(
        c.change_type == ChangeType.MODIFIED
        for c in valid_comparisons
    )

    result.unchanged_clauses = sum(
        c.change_type == ChangeType.UNCHANGED
        for c in valid_comparisons
    )

    result.total_changes = (
        result.added_clauses
        + result.removed_clauses
        + result.modified_clauses
    )

    return result