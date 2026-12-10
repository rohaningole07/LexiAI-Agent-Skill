import argparse
import re

from extract_document import extract_document


RISK_RULES = [
    {
        "category": "Salary Withholding",
        "severity": "High",
        "patterns": [
            r"withhold salary",
            r"withhold.*wages",
            r"delay.*salary.*without"
        ],
        "explanation": (
            "The contract may allow the employer to withhold "
            "or delay employee compensation."
        )
    },
    {
        "category": "Unpaid Overtime",
        "severity": "Medium",
        "patterns": [
            r"no overtime compensation",
            r"no additional overtime compensation",
            r"overtime.{0,50}(?:unpaid|without compensation|not paid)",
            r"without overtime pay",
            r"no overtime pay",
            r"no additional compensation.{0,50}overtime",
            r"no compensation.{0,50}overtime"
        ],
        "explanation": (
            "The agreement may not provide additional "
            "compensation for overtime work."
        )
    },
    {
        "category": "Non-Compete Restriction",
        "severity": "High",
        "patterns": [
            r"non.?compete",
            r"not compete"
        ],
        "explanation": (
            "The agreement contains a restriction on "
            "working for competing businesses."
        )
    },
    {
        "category": "Unequal Termination",
        "severity": "Medium",
        "patterns": [
            r"employee.{0,50}(?:give|provide|serve).{0,30}\d+\s+days",
            r"employer.{0,50}(?:terminate|termination).{0,50}(?:immediately|without notice)",
            r"immediately without notice",
            r"employee must give.{0,30}\d+\s+days"
        ],
        "explanation": (
            "The termination conditions may be different "
            "for the employer and employee."
        )
    },
    {
        "category": "Unlimited Liability",
        "severity": "High",
        "patterns": [
            r"all losses regardless of cause",
            r"regardless of.*amount",
            r"unlimited liability",
            r"personally responsible for all financial losses"
        ],
        "explanation": (
            "The clause may impose broad or uncapped "
            "financial responsibility."
        )
    }
]


def analyze_risks(text):

    findings = []
    seen = set()

    for rule in RISK_RULES:

        for pattern in rule["patterns"]:

            matches = re.finditer(
                pattern,
                text,
                re.IGNORECASE
            )

            for match in matches:

                unique_key = (
                    rule["category"],
                    match.start()
                )

                if unique_key in seen:
                    continue

                seen.add(unique_key)

                start = max(0, match.start() - 100)
                end = min(len(text), match.end() + 100)

                context = text[start:end].replace("\n", " ")

                findings.append({
                    "category": rule["category"],
                    "severity": rule["severity"],
                    "matched_text": match.group(),
                    "explanation": rule["explanation"],
                    "context": context
                })

    return findings


def main():

    parser = argparse.ArgumentParser(
        description="LexiAI Contract Risk Detection Engine"
    )

    parser.add_argument(
        "file",
        help="Path to a PDF, DOCX or TXT contract"
    )

    args = parser.parse_args()

    try:

        text = extract_document(args.file)

        findings = analyze_risks(text)

        print("\n========== LEXIAI RISK ANALYSIS ==========")

        if not findings:

            print("\nNo matching risk patterns were detected.")

        else:

            print(f"\nPotential findings: {len(findings)}")

            for number, finding in enumerate(findings, start=1):

                print(f"\n--- Finding {number} ---")

                print("Category:", finding["category"])
                print("Severity:", finding["severity"])
                print("Matched text:", finding["matched_text"])
                print("Explanation:", finding["explanation"])
                print("Context:", finding["context"])

        print("\n========== ANALYSIS COMPLETED ==========")

        print(
            "\nDisclaimer: These are automated flags for review, "
            "not legal conclusions or legal advice."
        )

    except Exception as error:

        print("\nRisk Analysis Error:", error)


if __name__ == "__main__":
    main()