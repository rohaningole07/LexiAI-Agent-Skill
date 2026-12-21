import re

from app.schemas.risk_analysis import RiskAnalysis


def normalize_text(text: str) -> str:
    """Normalize whitespace for evidence comparison."""

    return re.sub(r"\s+", " ", text).strip()


def validate_evidence_quote(
    evidence_quote: str,
    contract_text: str
) -> bool:
    """Check whether evidence exists in the original contract."""

    if not evidence_quote or not contract_text:
        return False

    normalized_quote = normalize_text(evidence_quote)
    normalized_contract = normalize_text(contract_text)

    return normalized_quote in normalized_contract


def validate_risk_evidence(
    analysis: RiskAnalysis,
    contract_text: str
) -> RiskAnalysis:
    """
    Remove findings whose supporting quotations
    cannot be verified against the original contract.
    """

    validated_findings = []

    for finding in analysis.findings:

        if validate_evidence_quote(
            finding.evidence_quote,
            contract_text
        ):
            finding.legal_conclusion = False
            validated_findings.append(finding)

    analysis.findings = validated_findings

    return analysis