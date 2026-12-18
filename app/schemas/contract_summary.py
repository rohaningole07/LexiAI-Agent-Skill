from typing import List
from pydantic import BaseModel, Field


class ContractFact(BaseModel):
    """A fact explicitly stated in the contract."""

    fact: str = Field(
        description="Information explicitly stated in the contract."
    )

    evidence_quote: str = Field(
        description="Exact supporting text copied from the contract."
    )


class DerivedCalculation(BaseModel):
    """A calculation derived from contract information."""

    calculation_name: str = Field(
        description="Name of the calculation."
    )

    input_facts: List[str] = Field(
        description="Facts used in the calculation."
    )

    calculation: str = Field(
        description="Mathematical calculation performed."
    )

    result: str = Field(
        description="Calculated result."
    )


class ReviewConcern(BaseModel):
    """A potential concern requiring human legal review."""

    concern: str = Field(
        description="Description of the potential concern."
    )

    evidence_quote: str = Field(
        description="Exact supporting text from the contract."
    )

    reason_for_review: str = Field(
        description="Why this clause may deserve further review."
    )

    legal_conclusion: bool = Field(
        default=False,
        description="Must always be false. This is not a legal conclusion."
    )


class ExternalLegalQuestion(BaseModel):
    """A question that requires external legal research."""

    question: str = Field(
        description="Legal question requiring verification."
    )

    reason: str = Field(
        description="Why external legal sources are necessary."
    )


class ContractSummary(BaseModel):

    contract_type: str

    overview: str

    parties: List[str]

    contract_facts: List[ContractFact]

    derived_calculations: List[DerivedCalculation]

    financial_terms: List[str]

    obligations: List[str]

    termination_conditions: List[str]

    confidentiality_terms: List[str]

    review_concerns: List[ReviewConcern]

    external_legal_questions: List[ExternalLegalQuestion]

    legal_conclusions: List[str] = Field(
        description=(
            "Conclusions supported by verified legal sources. "
            "Must remain empty when no external legal research "
            "has been performed."
        )
    )

    missing_information: List[str]

    disclaimer: str