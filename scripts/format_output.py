import json
from datetime import datetime, timezone


def create_output(
    task,
    document,
    result,
    status="success"
):
    """Create a standardized JSON response."""

    output = {
        "tool": "LexiAI Legal Contract Agent",
        "task": task,
        "document": document,
        "status": status,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "result": result,
        "disclaimer": (
            "Automated analysis is for informational purposes only. "
            "Verify all findings against the original contract "
            "and consult a qualified legal professional."
        )
    }

    return output


def save_output(output, filename):
    """Save structured output to a JSON file."""

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=4, ensure_ascii=False)

    print(f"JSON output saved successfully: {filename}")


def main():
    sample_result = {
        "employee": "Rahul Sharma",
        "position": "Software Developer",
        "monthly_salary": "INR 45,000",
        "working_hours": "9 hours per day, Monday through Saturday",
        "risk_findings": [
            {
                "category": "Salary Withholding",
                "severity": "High"
            },
            {
                "category": "Non-Compete Restriction",
                "severity": "High"
            }
        ]
    }

    output = create_output(
        task="contract_analysis",
        document="employment_agreement.txt",
        result=sample_result
    )

    save_output(
        output,
        "contract_analysis_output.json"
    )

    print("\n========== JSON OUTPUT ==========")
    print(json.dumps(output, indent=4, ensure_ascii=False))


if __name__ == "__main__":
    main()