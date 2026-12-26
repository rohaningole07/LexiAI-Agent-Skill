from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class ChangeType(str, Enum):
    ADDED = "Added"
    REMOVED = "Removed"
    MODIFIED = "Modified"
    UNCHANGED = "Unchanged"


class RiskImpact(str, Enum):
    INCREASED = "Increased"
    DECREASED = "Decreased"
    UNCHANGED = "Unchanged"
    UNCLEAR = "Unclear"


class ClauseComparison(BaseModel):
    clause_category: str

    change_type: ChangeType

    old_clause: Optional[str] = None
    new_clause: Optional[str] = None

    explanation: str

    risk_impact: RiskImpact = RiskImpact.UNCLEAR

    reason_for_review: Optional[str] = None

    questions_for_lawyer: list[str] = Field(default_factory=list)

    legal_conclusion: bool = False


class ContractComparison(BaseModel):
    original_contract: str
    revised_contract: str

    comparison_summary: str

    total_changes: int = 0

    added_clauses: int = 0
    removed_clauses: int = 0
    modified_clauses: int = 0
    unchanged_clauses: int = 0

    risk_assessment: str

    comparisons: list[ClauseComparison] = Field(default_factory=list)

    disclaimer: str = (
        "This comparison identifies textual differences and potential "
        "contractual concerns. It is not legal advice or a legal conclusion."
    )