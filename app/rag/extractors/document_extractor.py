from pathlib import Path

import pymupdf
from docx import Document


class DocumentExtractor:
    """Extract text from PDF, DOCX and TXT documents."""

    SUPPORTED_FORMATS = {".pdf", ".docx", ".txt"}

    def extract(self, file_path: str) -> dict:

        path = Path(file_path)

        # Check whether the file exists
        if not path.exists():
            raise FileNotFoundError(
                f"Document not found: {file_path}"
            )

        # Check supported file format
        extension = path.suffix.lower()

        if extension not in self.SUPPORTED_FORMATS:
            raise ValueError(
                f"Unsupported file format: {extension}"
            )

        # Extract text based on file format
        if extension == ".pdf":
            text, page_count = self._extract_pdf(path)

        elif extension == ".docx":
            text = self._extract_docx(path)
            page_count = None

        else:
            text = self._extract_txt(path)
            page_count = None

        # Validate extracted content
        text = text.strip()

        if not text:
            raise ValueError(
                f"No readable text found in {path.name}"
            )

        return {
            "file_name": path.name,
            "file_type": extension,
            "text": text,
            "page_count": page_count,
            "character_count": len(text)
        }

    def _extract_pdf(self, path: Path):

        text_parts = []

        with pymupdf.open(path) as pdf:
            page_count = len(pdf)

            for page in pdf:
                page_text = page.get_text("text")

                if page_text.strip():
                    text_parts.append(page_text)

        return "\n".join(text_parts), page_count

    def _extract_docx(self, path: Path):

        document = Document(path)

        text_parts = []

        # Extract paragraphs
        for paragraph in document.paragraphs:

            if paragraph.text.strip():
                text_parts.append(paragraph.text)

        # Extract tables
        for table in document.tables:

            for row in table.rows:

                row_text = [
                    cell.text.strip()
                    for cell in row.cells
                ]

                text_parts.append(" | ".join(row_text))

        return "\n".join(text_parts)

    def _extract_txt(self, path: Path):

        return path.read_text(encoding="utf-8-sig")


# Create reusable extractor
document_extractor = DocumentExtractor()