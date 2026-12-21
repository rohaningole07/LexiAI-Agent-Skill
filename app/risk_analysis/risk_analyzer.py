import json

from app.core.llm import gemini_service
from app.schemas.risk_analysis import RiskAnalysis


SYSTEM_INSTRUCTION = """
You are LexiAI, an AI-powered contract risk analysis assistant.

Your responsibility is to identify potential contractual risks
and explain why they deserve human review.

Rules:
1. Analyze only the supplied contract text.
2. Do not invent clauses or supporting evidence.
3. Identify risks using the actual meaning and context of clauses.
4. Classify severity as Low, Medium, High, or Critical.
5. Provide exact supporting quotations from the contract.
6. Explain why each finding deserves review.
7. Suggest relevant questions for a qualified lawyer.
8. Do not make legal conclusions or claim that a clause is illegal.
9. Do not assume that every restrictive clause is automatically risky.
10. If evidence is insufficient, do not invent a finding.

Return only valid JSON matching the requested structure.
"""


def _parse_json_response(response_text):
    """Parse JSON returned by Gemini."""

    cleaned = response_text.strip()

    if cleaned.startswith("```"):
        lines = cleaned.splitlines()

        if lines[-1].strip() == "```":
            lines = lines[1:-1]
        else:
            lines = lines[1:]

        cleaned = "\n".join(lines)

        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:].strip()

    try:
        return json.loads(cleaned)

    except json.JSONDecodeError:

        start = cleaned.find("{")
        end = cleaned.rfind("}")

        if start == -1 or end == -1:
            raise ValueError(
                "Gemini did not return a valid JSON object."
            )

        return json.loads(cleaned[start:end + 1])


def analyze_contract_risks(
    contract_text: str,
    contract_name: str = "Unknown Contract"
) -> RiskAnalysis:
    """
    Identify potential risks in contract text using Gemini.
    """

    if not contract_text or not contract_text.strip():
        raise ValueError("Contract text cannot be empty.")

    prompt = f"""
Analyze the following contract for potential contractual risks.

CONTRACT NAME:
{contract_name}

CONTRACT TEXT:
<contract>
{contract_text}
</contract>

Return a JSON object with exactly these top-level fields:

{{
    "contract_name": "Contract name",
    "overall_assessment": "General risk assessment",
    "findings": [
        {{
            "category": "Risk category",
            "severity": "Low, Medium, High, or Critical",
            "clause_text": "Relevant contract clause",
            "explanation": "Explanation of the potential concern",
            "evidence_quote": "Exact quotation from the contract",
            "reason_for_review": "Why human review is appropriate",
            "questions_for_lawyer": [
                "Question for a qualified lawyer"
            ],
            "legal_conclusion": false
        }}
    ],
    "missing_information": [],
    "disclaimer": "This is not legal advice."
}}

Important:
- Every evidence_quote must be copied exactly from the contract.
- Do not create findings without supporting evidence.
- Do not make legal conclusions.
- Return an empty findings list if no supported risks are identified.
- Return valid JSON only.
"""

    response = gemini_service.generate_text(
        prompt=prompt,
        system_instruction=SYSTEM_INSTRUCTION
    )

    result = _parse_json_response(response)

    if not isinstance(result, dict):
        raise ValueError(
            "Gemini returned an invalid risk analysis structure."
        )

    # Prevent the model from presenting findings as legal conclusions.
    for finding in result.get("findings", []):
        finding["legal_conclusion"] = False

    analysis = RiskAnalysis.model_validate(result)

    return analysis