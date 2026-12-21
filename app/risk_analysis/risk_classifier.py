from app.schemas.risk_analysis import RiskSeverity


SEVERITY_LEVELS = {
    "Low": RiskSeverity.LOW,
    "Medium": RiskSeverity.MEDIUM,
    "High": RiskSeverity.HIGH,
    "Critical": RiskSeverity.CRITICAL,
}


def classify_severity(severity: str) -> RiskSeverity:
    """
    Validate and normalize an AI-generated risk severity.
    """

    if not isinstance(severity, str):
        raise ValueError("Risk severity must be a string.")

    normalized = severity.strip().capitalize()

    if normalized not in SEVERITY_LEVELS:
        raise ValueError(
            f"Invalid severity: {severity}. "
            f"Expected one of: {', '.join(SEVERITY_LEVELS)}"
        )

    return SEVERITY_LEVELS[normalized]


def validate_risk_severities(findings: list) -> list:
    """
    Validate severity values for all risk findings.
    """

    for finding in findings:
        finding.severity = classify_severity(
            finding.severity.value
            if isinstance(finding.severity, RiskSeverity)
            else finding.severity
        )

    return findings