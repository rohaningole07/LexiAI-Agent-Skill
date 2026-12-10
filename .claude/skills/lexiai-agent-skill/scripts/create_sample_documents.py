from pathlib import Path

import pymupdf
from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet


BASE_DIR = Path(__file__).resolve().parent.parent
EXAMPLES_DIR = BASE_DIR / "examples"

SOURCE_FILE = EXAMPLES_DIR / "employment_agreement.txt"


def create_docx(text):
    document = Document()

    for line in text.splitlines():
        if line.startswith("# "):
            document.add_heading(line[2:], level=1)
        elif line.startswith("## "):
            document.add_heading(line[3:], level=2)
        elif line.strip():
            document.add_paragraph(line)

    output = EXAMPLES_DIR / "employment_agreement.docx"
    document.save(output)

    print(f"DOCX created: {output}")


def create_pdf(text):
    output = EXAMPLES_DIR / "employment_agreement.pdf"

    pdf = SimpleDocTemplate(
        str(output),
        pagesize=A4
    )

    styles = getSampleStyleSheet()
    content = []

    for line in text.splitlines():
        if line.startswith("# "):
            content.append(
                Paragraph(line[2:], styles["Title"])
            )
        elif line.startswith("## "):
            content.append(
                Paragraph(line[3:], styles["Heading2"])
            )
        elif line.strip():
            content.append(
                Paragraph(line.replace("&", "&amp;"), styles["BodyText"])
            )

        content.append(Spacer(1, 8))

    pdf.build(content)

    print(f"PDF created: {output}")


def main():
    if not SOURCE_FILE.exists():
        raise FileNotFoundError(
            f"Sample contract not found: {SOURCE_FILE}"
        )

    text = SOURCE_FILE.read_text(encoding="utf-8")

    create_docx(text)
    create_pdf(text)

    print("\nSample documents generated successfully.")


if __name__ == "__main__":
    main()