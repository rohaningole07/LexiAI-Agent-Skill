import argparse
from pathlib import Path

import pymupdf
from docx import Document


def extract_pdf(file_path):
    """Extract text from PDF documents."""

    text = []

    with pymupdf.open(file_path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            page_text = page.get_text("text")

            if page_text.strip():
                text.append(
                    f"\n--- Page {page_number} ---\n{page_text}"
                )

    return "\n".join(text)


def extract_docx(file_path):
    """Extract paragraphs and tables from DOCX documents."""

    document = Document(file_path)
    content = []

    # Extract paragraphs
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            content.append(paragraph.text)

    # Extract tables
    for table_number, table in enumerate(document.tables, start=1):
        content.append(f"\n--- Table {table_number} ---")

        for row in table.rows:
            row_data = [
                cell.text.strip()
                for cell in row.cells
            ]

            content.append(" | ".join(row_data))

    return "\n".join(content)


def extract_txt(file_path):
    """Extract text from TXT documents."""

    return Path(file_path).read_text(encoding="utf-8-sig")


def extract_document(file_path):
    """Identify document format and extract its content."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {path}"
        )

    if not path.is_file():
        raise ValueError(
            f"Path is not a file: {path}"
        )

    extension = path.suffix.lower()

    if extension == ".pdf":
        text = extract_pdf(path)

    elif extension == ".docx":
        text = extract_docx(path)

    elif extension == ".txt":
        text = extract_txt(path)

    else:
        raise ValueError(
            f"Unsupported file format: {extension}. "
            "Supported formats: PDF, DOCX, TXT."
        )

    if not text.strip():
        raise ValueError(
            "No readable text found. "
            "The PDF may be scanned and require OCR processing."
        )

    return text


def main():

    parser = argparse.ArgumentParser(
        description="LexiAI Legal Document Extraction Engine"
    )

    parser.add_argument(
        "file",
        help="Path to PDF, DOCX or TXT contract"
    )

    args = parser.parse_args()

    try:
        extracted_text = extract_document(args.file)

        print("\n========== LEXIAI DOCUMENT EXTRACTION ==========")

        print(extracted_text)

        print("\n========== EXTRACTION COMPLETED ==========")

        print(
            f"\nTotal characters extracted: {len(extracted_text)}"
        )

    except Exception as error:
        print(f"\nExtraction Error: {error}")


if __name__ == "__main__":
    main()