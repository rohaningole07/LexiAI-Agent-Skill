import argparse
import re
from difflib import SequenceMatcher

from extract_document import extract_document


def extract_sections(text):
    """Extract numbered sections from a contract."""

    sections = {}

    pattern = re.compile(
        r"(?m)^##\s+(\d+)\.\s+(.+?)\s*$"
    )

    matches = list(pattern.finditer(text))

    for index, match in enumerate(matches):

        section_number = match.group(1)
        section_name = match.group(2).strip()

        start = match.end()

        if index + 1 < len(matches):
            end = matches[index + 1].start()
        else:
            end = len(text)

        content = text[start:end].strip()

        sections[section_name] = content

    return sections


def normalize_text(text):
    """Normalize text for comparison."""

    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\w\s]", "", text)

    return text.lower().strip()


def compare_sections(contract1, contract2):

    all_sections = sorted(
        set(contract1.keys()) | set(contract2.keys())
    )

    results = []

    for section in all_sections:

        text1 = contract1.get(section)
        text2 = contract2.get(section)

        if text1 is None:

            results.append({
                "section": section,
                "status": "Added in Contract 2",
                "similarity": 0,
                "contract1": "Section not found.",
                "contract2": text2
            })

        elif text2 is None:

            results.append({
                "section": section,
                "status": "Missing in Contract 2",
                "similarity": 0,
                "contract1": text1,
                "contract2": "Section not found."
            })

        else:

            normalized1 = normalize_text(text1)
            normalized2 = normalize_text(text2)

            similarity = SequenceMatcher(
                None,
                normalized1,
                normalized2
            ).ratio() * 100

            if normalized1 == normalized2:
                status = "Identical"
            else:
                status = "Modified"

            results.append({
                "section": section,
                "status": status,
                "similarity": round(similarity, 2),
                "contract1": text1,
                "contract2": text2
            })

    return results


def main():

    parser = argparse.ArgumentParser(
        description="LexiAI Contract Comparison Engine"
    )

    parser.add_argument(
        "contract1",
        help="Path to the first contract"
    )

    parser.add_argument(
        "contract2",
        help="Path to the second contract"
    )

    args = parser.parse_args()

    try:

        text1 = extract_document(args.contract1)
        text2 = extract_document(args.contract2)

        sections1 = extract_sections(text1)
        sections2 = extract_sections(text2)

        if not sections1 or not sections2:
            raise ValueError(
                "Could not identify numbered contract sections. "
                "Use contracts with headings such as ## 1. Parties."
            )

        results = compare_sections(
            sections1,
            sections2
        )

        print("\n========== LEXIAI CONTRACT COMPARISON ==========")

        print("\nContract 1:", args.contract1)
        print("Contract 2:", args.contract2)

        identical = 0
        modified = 0
        added = 0
        missing = 0

        for result in results:

            print("\n----------------------------------------")

            print("Section:", result["section"])
            print("Status:", result["status"])

            if result["status"] == "Identical":
                identical += 1

            elif result["status"] == "Modified":
                modified += 1

            elif result["status"] == "Added in Contract 2":
                added += 1

            elif result["status"] == "Missing in Contract 2":
                missing += 1

            print("Similarity:", str(result["similarity"]) + "%")

            if result["status"] != "Identical":

                print("\nContract 1:")
                print(result["contract1"])

                print("\nContract 2:")
                print(result["contract2"])

        print("\n========== COMPARISON SUMMARY ==========")

        print("Total sections:", len(results))
        print("Identical sections:", identical)
        print("Modified sections:", modified)
        print("Added sections:", added)
        print("Missing sections:", missing)

        print("\n========== COMPARISON COMPLETED ==========")

        print(
            "\nDisclaimer: Automated comparison may not identify "
            "every legally significant difference. Review both "
            "original contracts before making decisions."
        )

    except Exception as error:

        print("\nComparison Error:", error)


if __name__ == "__main__":
    main()