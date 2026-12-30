import pytest

from app.legal_research.source_registry import (
    LegalSourceRegistration,
    LegalSourceRegistry,
)


@pytest.fixture
def registry(tmp_path):
    """Create an isolated registry for each test."""

    instance = LegalSourceRegistry()

    # Prevent tests from modifying the real source registry.
    instance.storage_path = tmp_path / "source_registry.json"
    instance._sources = {}

    return instance


def create_source(**overrides):
    """Create a sample legal source."""

    data = {
        "source_id": "test_source",
        "name": "Test Legal Source",
        "country": "USA",
        "authority_type": "Statute",
        "base_url": "https://example.com",
        "publisher": "Test Publisher",
        "official_source": True,
    }

    data.update(overrides)

    return LegalSourceRegistration(**data)


def test_registration_cannot_bypass_authorization(registry):
    """Registration must never grant ingestion permission."""

    source = create_source(
        access_permission="Verified",
        ingestion_enabled=True,
        reviewed_by="Attacker",
        permission_evidence="Fake evidence",
        permission_scope="Everything",
    )

    saved = registry.register_source(source)

    assert saved.ingestion_enabled is False
    assert saved.access_permission == "Unverified"
    assert saved.reviewed_by is None
    assert saved.permission_reviewed_at is None
    assert saved.permission_evidence is None
    assert saved.permission_scope is None

    assert registry.get_authorized_sources() == []


def test_explicit_approval_enables_ingestion(registry):
    """Valid approval should authorize the source."""

    registry.register_source(create_source())

    approved = registry.enable_ingestion(
        source_id="test_source",
        verified_permission=True,
        verification_notes="Permission reviewed",
        reviewed_by="Test Admin",
        permission_evidence="License document reference",
        permission_scope="Commercial legal research",
    )

    assert approved.ingestion_enabled is True
    assert approved.access_permission == "Verified"
    assert approved.reviewed_by == "Test Admin"
    assert approved.permission_reviewed_at is not None
    assert approved.permission_evidence == "License document reference"
    assert approved.permission_scope == "Commercial legal research"

    authorized = registry.get_authorized_sources()

    assert len(authorized) == 1
    assert authorized[0].source_id == "test_source"


def test_approval_requires_explicit_true(registry):
    """False must never enable ingestion."""

    registry.register_source(create_source())

    with pytest.raises(ValueError):
        registry.enable_ingestion(
            source_id="test_source",
            verified_permission=False,
            verification_notes="Test",
            reviewed_by="Test Admin",
            permission_evidence="Evidence",
            permission_scope="Testing",
        )

    assert registry.get_source("test_source").ingestion_enabled is False


def test_approval_requires_review_documentation(registry):
    """Missing reviewer, evidence or scope must reject approval."""

    registry.register_source(create_source())

    with pytest.raises(ValueError):
        registry.enable_ingestion(
            source_id="test_source",
            verified_permission=True,
            verification_notes="Permission reviewed",
            reviewed_by=None,
            permission_evidence="Evidence",
            permission_scope="Testing",
        )

    assert registry.get_source("test_source").ingestion_enabled is False


def test_disabling_ingestion_revokes_authorization(registry):
    """Disabling ingestion must remove source authorization."""

    registry.register_source(create_source())

    registry.enable_ingestion(
        source_id="test_source",
        verified_permission=True,
        verification_notes="Permission reviewed",
        reviewed_by="Test Admin",
        permission_evidence="License reference",
        permission_scope="Testing",
    )

    assert len(registry.get_authorized_sources()) == 1

    disabled = registry.disable_ingestion(
        source_id="test_source",
        reason="Permission review withdrawn",
    )

    assert disabled.ingestion_enabled is False
    assert disabled.access_permission == "Unverified"
    assert registry.get_authorized_sources() == []


def test_duplicate_source_registration_is_rejected(registry):
    """Duplicate source IDs must not be registered."""

    registry.register_source(create_source())

    with pytest.raises(ValueError):
        registry.register_source(create_source())

    assert len(registry.list_sources()) == 1


def test_unknown_source_cannot_be_approved(registry):
    """Approval must reject unknown source IDs."""

    with pytest.raises(ValueError):
        registry.enable_ingestion(
            source_id="missing_source",
            verified_permission=True,
            verification_notes="Test",
            reviewed_by="Test Admin",
            permission_evidence="Evidence",
            permission_scope="Testing",
        )


def test_disabled_source_requires_reason(registry):
    """Disabling ingestion requires a documented reason."""

    registry.register_source(create_source())

    with pytest.raises(ValueError):
        registry.disable_ingestion(
            source_id="test_source",
            reason=" ",
        )