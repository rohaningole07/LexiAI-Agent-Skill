from datetime import date
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field, model_validator


class AuthorityType(str, Enum):
    CONSTITUTION = "Constitution"
    STATUTE = "Statute"
    REGULATION = "Regulation"
    COURT_JUDGMENT = "Court Judgment"
    TREATY = "Treaty"
    OFFICIAL_GUIDANCE = "Official Guidance"


class AuthorityStatus(str, Enum):
    BINDING = "Binding"
    PERSUASIVE = "Persuasive"
    INFORMATIONAL = "Informational"
    UNKNOWN = "Unknown"


class LegalStatus(str, Enum):
    IN_FORCE = "In Force"
    AMENDED = "Amended"
    REPEALED = "Repealed"
    EXPIRED = "Expired"
    UNKNOWN = "Unknown"


class ResearchStatus(str, Enum):
    COMPLETED = "Completed"
    INSUFFICIENT_EVIDENCE = "Insufficient Evidence"
    JURISDICTION_UNCLEAR = "Jurisdiction Unclear"
    SOURCE_UNAVAILABLE = "Source Unavailable"


class JurisdictionInfo(BaseModel):
    country: str
    region: Optional[str] = None
    jurisdiction_code: Optional[str] = None
    description: Optional[str] = None


class LegalProvisionVersion(BaseModel):
    """
    Metadata identifying a particular historical version
    of an individual legal provision.
    """

    provision_id: str = Field(
        description="Stable identifier for the legal provision."
    )

    version_id: str = Field(
        description="Unique identifier for this provision version."
    )

    valid_from: date = Field(
        description="First date this version became legally applicable."
    )

    valid_until: Optional[date] = Field(
        default=None,
        description="Last date this version remained applicable, inclusive."
    )

    repeal_date: Optional[date] = Field(
        default=None,
        description="Date the provision was repealed, if applicable."
    )

    amendment_reference: Optional[str] = Field(
        default=None,
        description="Reference identifying the amendment that created this version."
    )

    legal_status: LegalStatus = LegalStatus.UNKNOWN

    @model_validator(mode="after")
    def validate_dates(self):

        if self.valid_until and self.valid_until < self.valid_from:
            raise ValueError(
                "valid_until cannot be earlier than valid_from."
            )

        if self.repeal_date and self.repeal_date < self.valid_from:
            raise ValueError(
                "repeal_date cannot be earlier than valid_from."
            )

        return self


class LegalSourceMetadata(BaseModel):
    source_id: str
    title: str
    publisher: str

    source_url: str

    jurisdiction: JurisdictionInfo

    authority_type: AuthorityType
    authority_status: AuthorityStatus = AuthorityStatus.UNKNOWN

    legal_status: LegalStatus = LegalStatus.UNKNOWN

    publication_date: Optional[date] = None
    effective_date: Optional[date] = None
    last_verified: Optional[date] = None

    license_name: Optional[str] = None
    access_permission: str = "Unverified"

    official_source: bool = False


class LegalCitation(BaseModel):
    source_id: str
    document_title: str

    citation_reference: str = Field(
        description="Article, section, paragraph or case citation."
    )

    supporting_quote: str = Field(
        description="Exact supporting passage from the source."
    )

    source_url: str


class ResearchFinding(BaseModel):
    topic: str
    finding: str
    explanation: str

    jurisdiction: JurisdictionInfo

    authority_status: AuthorityStatus = AuthorityStatus.UNKNOWN

    citations: List[LegalCitation] = Field(
        default_factory=list
    )

    questions_for_lawyer: List[str] = Field(
        default_factory=list
    )

    legal_conclusion: bool = False


class LegalResearchReport(BaseModel):
    question: str

    jurisdiction: JurisdictionInfo

    applicable_date: date

    research_status: ResearchStatus

    summary: str

    findings: List[ResearchFinding] = Field(
        default_factory=list
    )

    sources: List[LegalSourceMetadata] = Field(
        default_factory=list
    )

    limitations: List[str] = Field(
        default_factory=list
    )

    disclaimer: str = (
        "This report provides legal information and research "
        "references, not legal advice. Consult a qualified "
        "lawyer in the relevant jurisdiction."
    )