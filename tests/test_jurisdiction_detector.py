import pytest

from app.legal_research.jurisdiction_detector import JurisdictionDetector


@pytest.fixture
def detector():
    return JurisdictionDetector()


def test_detect_usa(detector):
    result = detector.detect(
        "Explain employment law in the United States."
    )

    assert result is not None
    assert result.country == "United States"
    assert result.jurisdiction_code == "USA"


def test_detect_california(detector):
    result = detector.detect(
        "Explain California employment law."
    )

    assert result is not None
    assert result.country == "United States"
    assert result.region == "California"


def test_detect_india(detector):
    result = detector.detect(
        "Explain employment law in India."
    )

    assert result is not None
    assert result.country == "India"


def test_detect_maharashtra(detector):
    result = detector.detect(
        "Explain contract law in Maharashtra."
    )

    assert result is not None
    assert result.country == "India"
    assert result.region == "Maharashtra"


def test_detect_uk_scotland(detector):
    result = detector.detect(
        "Explain employment law in Scotland."
    )

    assert result is not None
    assert result.country == "United Kingdom"
    assert result.region == "Scotland"


def test_detect_european_union(detector):
    result = detector.detect(
        "Explain data protection law in the European Union."
    )

    assert result is not None
    assert result.country == "European Union"


def test_detect_canada(detector):
    result = detector.detect(
        "Explain employment law in Canada."
    )

    assert result is not None
    assert result.country == "Canada"


def test_detect_australia(detector):
    result = detector.detect(
        "Explain employment law in Australia."
    )

    assert result is not None
    assert result.country == "Australia"


def test_ambiguous_jurisdiction_returns_none(detector):
    result = detector.detect(
        "Explain employment law."
    )

    assert result is None


def test_multiple_jurisdictions_return_none(detector):
    result = detector.detect(
        "Compare California employment law with Canadian employment law."
    )

    assert result is None


def test_explicit_country_takes_priority(detector):
    result = detector.detect(
        "Explain employment law.",
        explicit_country="USA",
        explicit_region="California",
    )

    assert result.country == "United States"
    assert result.region == "California"


def test_explicit_region_alias(detector):
    result = detector.detect(
        "Explain employment law.",
        explicit_country="USA",
        explicit_region="CA",
    )

    assert result is not None
    assert result.region == "California"


def test_invalid_region_rejected(detector):
    with pytest.raises(ValueError):
        detector.detect(
            "Explain employment law.",
            explicit_country="USA",
            explicit_region="Ontario",
        )


def test_unsupported_country_rejected(detector):
    with pytest.raises(ValueError):
        detector.detect(
            "Explain employment law.",
            explicit_country="Japan",
        )


def test_empty_question_rejected(detector):
    with pytest.raises(ValueError):
        detector.detect("")


def test_region_alias_nsw(detector):
    result = detector.detect(
        "Explain employment law in NSW."
    )

    assert result is not None
    assert result.country == "Australia"
    assert result.region == "New South Wales"