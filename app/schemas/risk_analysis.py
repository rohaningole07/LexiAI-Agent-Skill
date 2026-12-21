from enum import Enum
from typing import List

from pydantic import BaseModel, Field


class RiskSeverity(str, Enum):
    """Severity levels for potential contract risks."""

    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class RiskFinding(BaseModel):
    """A potential contractual risk identified during analysis."""

    category: str = Field(
        description="Category of the potential contract risk."
    )

    severity: RiskSeverity = Field(
        description="Assessed severity of the potential risk."
    )

    clause_text: str = Field(
        description="Relevant clause or passage from the contract."
    )

    explanation: str = Field(
        description="Explanation of why this clause may deserve attention."
    )

    evidence_quote: str = Field(
        description="Exact supporting quotation copied from the contract."
    )

    reason_for_review: str = Field(
        description="Why this finding should receive further human review."
    )

    questions_for_lawyer: List[str] = Field(
        description="Questions the user may discuss with a qualified lawyer."
    )

    legal_conclusion: bool = Field(
        default=False,
        description="Must always remain false. This is not a legal conclusion."
    )


class RiskAnalysis(BaseModel):
    """Complete risk analysis report for a contract."""

    contract_name: str = Field(
        description="Name of the analyzed contract."
    )

    overall_assessment: str = Field(
        description="General overview of potential contractual risks."
    )

    findings: List[RiskFinding] = Field(
        description="List of identified potential contract risks."
    )

    missing_information: List[str] = Field(
        description="Important information missing or unclear in the contract."
    )

    disclaimer: str = Field(
        default=(
            "This report identifies potential contractual concerns "
            "for review. It is not legal advice or a legal conclusion."
        )
    )