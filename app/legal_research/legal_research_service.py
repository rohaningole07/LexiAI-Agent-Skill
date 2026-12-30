from datetime import date
from typing import Optional

from app.legal_research.jurisdiction_detector import (
    jurisdiction_detector
)

from app.legal_research.legal_answer_service import (
    legal_answer_service
)

from app.schemas.legal_research import (
    LegalResearchReport,
    JurisdictionInfo,
    ResearchStatus
)


class LegalResearchService:
    """
    Coordinate jurisdiction detection and legal research.

    Jurisdiction detection identifies the requested legal system.
    It does not determine which law legally governs a dispute.
    """

    def research(
        self,
        question: str,
        country: Optional[str] = None,
        region: Optional[str] = None,
        applicable_date: Optional[date] = None,
        top_k: int = 5
    ) -> LegalResearchReport:

        if not question or not question.strip():
            raise ValueError(
                "Research question cannot be empty."
            )

        if applicable_date is None:
            applicable_date = date.today()

        # 1. Detect or validate jurisdiction.
        jurisdiction = jurisdiction_detector.detect(
            question=question,
            explicit_country=country,
            explicit_region=region
        )

        # 2. Never guess an unclear jurisdiction.
        if jurisdiction is None:

            return LegalResearchReport(
                question=question,
                jurisdiction=JurisdictionInfo(
                    country="Unspecified",
                    description=(
                        "Jurisdiction was not explicitly identified."
                    )
                ),
                applicable_date=applicable_date,
                research_status=ResearchStatus.JURISDICTION_UNCLEAR,
                summary=(
                    "The applicable jurisdiction is unclear. "
                    "Please specify the country and, where relevant, "
                    "the state, province or region."
                ),
                limitations=[
                    "Legal research was not performed.",
                    "Different jurisdictions may have different laws."
                ]
            )

        # 3. Generate the legal research report.
        report = legal_answer_service.research(
            question=question,
            jurisdiction=jurisdiction,
            applicable_date=applicable_date,
            top_k=top_k
        )

        return report


legal_research_service = LegalResearchService()