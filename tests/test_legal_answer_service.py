import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from datetime import date
from unittest.mock import patch

from app.legal_research.legal_answer_service import (
    legal_answer_service
)

from app.schemas.legal_research import (
    JurisdictionInfo,
    ResearchStatus,
    AuthorityStatus,
    AuthorityType,
    LegalStatus
)


JURISDICTION = JurisdictionInfo(
    country="United States",
    region=None,
    jurisdiction_code="USA",
    description="Test jurisdiction."
)


def create_source(
    official_source=False,
    access_permission="Verified",
    authority_status="Unknown",
    legal_status="Unknown"
):
    return {
        "chunk_id": "chunk_1",
        "text": (
            "SECTION 1: PAYMENT OBLIGATIONS "
            "The employer shall pay the employee "
            "a monthly salary of 50000 units."
        ),
        "metadata": {
            "source_id": "source_1",
            "document_id": "document_1",
            "title": "Employment Payment Document",
            "publisher": "Test Publisher",
            "source_url": "https://example.com/test",
            "country": "United States",
            "region": "",
            "authority_type": "Statute",
            "authority_status": authority_status,
            "legal_status": legal_status,
            "official_source": official_source,
            "access_permission": access_permission,
            "section_reference": "SECTION 1",
            "license_name": "Test License"
        },
        "distance": 0.2
    }


def create_gemini_response(
    source_id="source_1",
    quote=(
        "SECTION 1: PAYMENT OBLIGATIONS "
        "The employer shall pay the employee "
        "a monthly salary of 50000 units."
    )
):
    return {
        "summary": "The retrieved evidence describes payment obligations.",
        "findings": [
            {
                "topic": "Employer Payment Obligations",
                "finding": (
                    "The document states that the employer "
                    "must pay a monthly salary."
                ),
                "explanation": (
                    "The payment requirement appears in Section 1."
                ),
                "authority_status": "Unknown",
                "citations": [
                    {
                        "source_id": source_id,
                        "citation_reference": "SECTION 1",
                        "supporting_quote": quote
                    }
                ],
                "questions_for_lawyer": [
                    "Does applicable law impose additional obligations?"
                ]
            }
        ],
        "limitations": []
    }


def research_with_mocked_sources(
    sources,
    gemini_response=None
):
    if gemini_response is None:
        gemini_response = create_gemini_response()

    with patch(
        "app.legal_research.legal_answer_service."
        "legal_retrieval_service.retrieve",
        return_value=sources
    ), patch(
        "app.legal_research.legal_answer_service."
        "gemini_service.generate_text",
        return_value=__import__("json").dumps(gemini_response)
    ):
        return legal_answer_service.research(
            question="What are employer payment obligations?",
            jurisdiction=JURISDICTION,
            applicable_date=date(2026, 12, 28),
            top_k=3
        )


def test_empty_question():

    try:
        legal_answer_service.research(
            question="",
            jurisdiction=JURISDICTION
        )

        raise AssertionError("Empty question was accepted.")

    except ValueError:
        print("PASS: Empty research question rejected.")


def test_missing_jurisdiction():

    try:
        legal_answer_service.research(
            question="What are employer payment obligations?",
            jurisdiction=None
        )

        raise AssertionError("Missing jurisdiction was accepted.")

    except ValueError:
        print("PASS: Missing jurisdiction rejected.")


def test_missing_evidence():

    with patch(
        "app.legal_research.legal_answer_service."
        "legal_retrieval_service.retrieve",
        return_value=[]
    ), patch(
        "app.legal_research.legal_answer_service."
        "gemini_service.generate_text"
    ) as mock_gemini:

        result = legal_answer_service.research(
            question="What are employer payment obligations?",
            jurisdiction=JURISDICTION
        )

    assert result.research_status == ResearchStatus.INSUFFICIENT_EVIDENCE
    assert result.findings == []
    assert result.sources == []
    assert result.limitations

    mock_gemini.assert_not_called()

    print("PASS: Missing evidence handled correctly.")


def test_invalid_json():

    with patch(
        "app.legal_research.legal_answer_service."
        "legal_retrieval_service.retrieve",
        return_value=[create_source()]
    ), patch(
        "app.legal_research.legal_answer_service."
        "gemini_service.generate_text",
        return_value="This is not valid JSON."
    ):

        try:
            legal_answer_service.research(
                question="What are employer payment obligations?",
                jurisdiction=JURISDICTION
            )

            raise AssertionError("Invalid JSON was accepted.")

        except ValueError:
            pass

    print("PASS: Invalid Gemini JSON rejected.")


def test_invalid_source_citation():

    response = create_gemini_response(
        source_id="INVALID_SOURCE"
    )

    result = research_with_mocked_sources(
        [create_source()],
        response
    )

    assert result.findings == []
    assert result.research_status == ResearchStatus.INSUFFICIENT_EVIDENCE

    print("PASS: Unknown source citations rejected.")


def test_fabricated_evidence_quote():

    response = create_gemini_response(
        quote="The employer must pay 90000 units every month."
    )

    result = research_with_mocked_sources(
        [create_source()],
        response
    )

    assert result.findings == []
    assert result.research_status == ResearchStatus.INSUFFICIENT_EVIDENCE

    print("PASS: Fabricated evidence quotations rejected.")


def test_valid_evidence_citation():

    result = research_with_mocked_sources(
        [create_source()]
    )

    assert len(result.findings) == 1
    assert len(result.findings[0].citations) == 1

    citation = result.findings[0].citations[0]

    assert citation.source_id == "source_1"
    assert citation.citation_reference == "SECTION 1"

    print("PASS: Valid evidence citation accepted.")


def test_unofficial_source_insufficient_evidence():

    result = research_with_mocked_sources(
        [
            create_source(
                official_source=False,
                access_permission="Verified"
            )
        ]
    )

    assert result.research_status == ResearchStatus.INSUFFICIENT_EVIDENCE
    assert len(result.findings) == 1
    assert result.sources[0].official_source is False

    assert any(
        "not marked as an official source" in item
        for item in result.limitations
    )

    print("PASS: Unofficial source cannot establish completed research.")


def test_official_verified_source():

    result = research_with_mocked_sources(
        [
            create_source(
                official_source=True,
                access_permission="Verified",
                authority_status="Binding",
                legal_status="In Force"
            )
        ]
    )

    assert result.research_status == ResearchStatus.COMPLETED
    assert len(result.findings) == 1

    assert result.sources[0].official_source is True
    assert result.sources[0].authority_status == AuthorityStatus.BINDING
    assert result.sources[0].legal_status == LegalStatus.IN_FORCE

    print("PASS: Official verified source supports completed research.")


def test_unverified_access_permission():

    result = research_with_mocked_sources(
        [
            create_source(
                official_source=True,
                access_permission="Unverified",
                authority_status="Binding",
                legal_status="In Force"
            )
        ]
    )

    assert result.research_status == ResearchStatus.INSUFFICIENT_EVIDENCE

    print("PASS: Unverified source permission prevents completed status.")


def test_duplicate_source_handling():

    first = create_source()
    second = create_source()

    second["chunk_id"] = "chunk_2"
    second["text"] = (
        "SECTION 2: ADDITIONAL INFORMATION "
        "The employee receives monthly payment."
    )

    result = research_with_mocked_sources(
        [first, second]
    )

    assert len(result.sources) == 1

    print("PASS: Duplicate source documents grouped correctly.")


def test_legal_conclusion_restriction():

    result = research_with_mocked_sources(
        [create_source()]
    )

    for finding in result.findings:
        assert finding.legal_conclusion is False

    print("PASS: Legal conclusions remain disabled.")


def test_unknown_authority_classification():

    source = create_source(
        authority_status="SomeUnknownAuthority"
    )

    result = research_with_mocked_sources(
        [source]
    )

    assert (
        result.sources[0].authority_status
        == AuthorityStatus.UNKNOWN
    )

    print("PASS: Unknown authority classification handled safely.")


def run_tests():

    print("\n========== LEGAL ANSWER SERVICE TESTS ==========\n")

    tests = [
        test_empty_question,
        test_missing_jurisdiction,
        test_missing_evidence,
        test_invalid_json,
        test_invalid_source_citation,
        test_fabricated_evidence_quote,
        test_valid_evidence_citation,
        test_unofficial_source_insufficient_evidence,
        test_official_verified_source,
        test_unverified_access_permission,
        test_duplicate_source_handling,
        test_legal_conclusion_restriction,
        test_unknown_authority_classification
    ]

    passed = 0
    failed = 0

    for test in tests:

        try:
            test()
            passed += 1

        except Exception as error:
            failed += 1
            print(f"FAIL: {test.__name__}: {error}")

    print("\n========== TEST SUMMARY ==========")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")

    if failed:
        raise AssertionError(
            "Some legal answer service tests failed."
        )

    print("\nALL LEGAL ANSWER SERVICE TESTS PASSED.")


if __name__ == "__main__":
    run_tests()