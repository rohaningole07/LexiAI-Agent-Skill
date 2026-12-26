from pathlib import Path

from app.rag.extractors.document_extractor import document_extractor
from app.contract_comparison.contract_comparator import compare_contracts


def compare_contract_documents(
    original_file_path: str,
    revised_file_path: str,
):
    """
    Extract and compare two contract documents.
    Supports PDF, DOCX and TXT files.
    """

    original_path = Path(original_file_path)
    revised_path = Path(revised_file_path)

    # Step 1: Extract original contract.
    original = document_extractor.extract(
        str(original_path)
    )

    # Step 2: Extract revised contract.
    revised = document_extractor.extract(
        str(revised_path)
    )

    # Step 3: Compare extracted contract text.
    result = compare_contracts(
        original_text=original["text"],
        revised_text=revised["text"],
        original_name=original["file_name"],
        revised_name=revised["file_name"],
    )

    return result