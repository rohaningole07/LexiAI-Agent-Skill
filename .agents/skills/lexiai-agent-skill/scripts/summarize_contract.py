import argparse
import re

from extract_document import extract_document


SECTION_MAP = {
    "Employment Position": "Employment Position",
    "Payment and Salary": "Compensation",
    "Working Hours": "Working Hours",
    "Confidentiality": "Confidentiality",
    "Intellectual Property": "Intellectual Property",
    "Non-Compete Restrictions": "Non-Compete",
    "Termination Conditions": "Termination",
    "Liability": "Liability",
    "Governing Law": "Governing Law"
}


def clean_text(text):
    """Remove Markdown formatting and unnecessary whitespace."""

    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def extract_sections(text):
    """Extract numbered contract sections separately."""

    sections = {}

    pattern = re.compile(
        r"(?m)^##\s+\d+\.\s+(.+?)\s*$"
    )

    matches = list(pattern.finditer(text))

    for index, match in enumerate(matches):

        section_name = match.group(1).strip()

        start = match.end()

        if index + 1 < len(matches):
            end = matches[index + 1].start()
        else:
            end = len(text)

        content = text[start:end].strip()

        sections[section_name] = clean_text(content)

    return sections


def extract_parties(text):
    """Identify employer and employee names."""

    employer_match = re.search(
        r"Employer:\s*(.+?)(?:\.|\n)",
        text,
        re.IGNORECASE
    )

    employee_match = re.search(
        r"Employee:\s*(.+?)(?:\.|\n)",
        text,
        re.IGNORECASE
    )

    parties = []

    if employer_match:
        parties.append(
            "Employer: " + employer_match.group(1).strip()
        )

    if employee_match:
        parties.append(
            "Employee: " + employee_match.group(1).strip()
        )

    return parties


def generate_summary(text):

    sections = extract_sections(text)

    summary = {}

    # Extract parties
    parties = extract_parties(text)

    summary["Parties Involved"] = parties or [
        "Party information not identified."
    ]

    # Extract remaining contract sections
    for summary_title, section_name in SECTION_MAP.items():

        content = sections.get(section_name)

        if content:

            summary[summary_title] = [content]

        else:

            summary[summary_title] = [
                "Information not identified in the contract."
            ]

    return summary


def main():

    parser = argparse.ArgumentParser(
        description="LexiAI Contract Summarization Engine"
    )

    parser.add_argument(
        "file",
        help="Path to a PDF, DOCX or TXT contract"
    )

    args = parser.parse_args()

    try:

        text = extract_document(args.file)

        summary = generate_summary(text)

        print("\n========== LEXIAI CONTRACT SUMMARY ==========")

        for section, details in summary.items():

            print(f"\n{section}:")

            for detail in details:
                print(f"- {detail}")

        print("\n========== SUMMARY COMPLETED ==========")

        print(
            "\nDisclaimer: This is an automated summary. "
            "Review the original contract before making decisions."
        )

    except Exception as error:

        print("\nSummary Error:", error)


if __name__ == "__main__":
    main()