from datetime import date, datetime, timezone
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.legal_research import legal_ingestion_service as ingestion_module


def create_source():
    return SimpleNamespace(
        source_id="official_test_source",
        name="Official Test Source",
        publisher="Test Publisher",
        base_url="https://example.gov",
        country="USA",
        region="California",
        authority_type="Statute",
        official_source=True,
        license_name="Test License",
        access_permission="Verified",
        reviewed_by="Test Reviewer",
        permission_reviewed_at=datetime.now(timezone.utc),
        permission_evidence="Test permission evidence",
        permission_scope="Local testing only"
    )


def configure_mocks(monkeypatch, authorized=True):
    source = create_source()

    registry = Mock()
    registry.get_source.return_value = source
    registry.get_authorized_sources.return_value = (
        [source] if authorized else []
    )

    extractor = Mock()
    extractor.extract.return_value = {
        "text": (
            "SECTION 1 Definitions\nTest legal text.\n"
            "SECTION 2 Payment\nPayment obligations."
        ),
        "file_name": "test_law.txt",
        "file_type": "txt",
        "page_count": 1,
        "character_count": 80
    }

    chunker = Mock()

    def mock_chunk_text(text, metadata):
        return [
            {
                "chunk_id": "chunk_1",
                "text": "SECTION 1 Definitions\nTest legal text.",
                "metadata": {
                    **metadata,
                    "provision_id": "section_1",
                    "provision_type": "section"
                }
            },
            {
                "chunk_id": "chunk_2",
                "text": "SECTION 2 Payment\nPayment obligations.",
                "metadata": {
                    **metadata,
                    "provision_id": "section_2",
                    "provision_type": "section"
                }
            }
        ]

    chunker.chunk_text.side_effect = mock_chunk_text

    embeddings = Mock()
    embeddings.embed_documents.return_value = [
        [0.1, 0.2],
        [0.3, 0.4]
    ]

    vectorstore = Mock()
    vectorstore.add_chunks.return_value = 2

    monkeypatch.setattr(
        ingestion_module,
        "legal_source_registry",
        registry
    )
    monkeypatch.setattr(
        ingestion_module,
        "document_extractor",
        extractor
    )
    monkeypatch.setattr(
        ingestion_module,
        "legal_text_chunker",
        chunker
    )
    monkeypatch.setattr(
        ingestion_module,
        "gemini_embeddings",
        embeddings
    )
    monkeypatch.setattr(
        ingestion_module,
        "legal_vector_store",
        vectorstore
    )

    return registry, extractor, vectorstore


def test_unregistered_source_rejected(monkeypatch):
    registry, extractor, _ = configure_mocks(monkeypatch)

    registry.get_source.return_value = None

    service = ingestion_module.LegalIngestionService()

    with pytest.raises(ValueError, match="not registered"):
        service.ingest_document(
            "test.txt",
            "unknown_source",
            {}
        )

    extractor.extract.assert_not_called()

    print("PASS: Unregistered source rejected")


def test_unverified_source_rejected(monkeypatch):
    _, extractor, _ = configure_mocks(
        monkeypatch,
        authorized=False
    )

    service = ingestion_module.LegalIngestionService()

    with pytest.raises(PermissionError, match="not fully authorized"):
        service.ingest_document(
            "test.txt",
            "official_test_source",
            {}
        )

    extractor.extract.assert_not_called()

    print("PASS: Unverified source rejected")


def test_provenance_and_temporal_metadata(monkeypatch):
    _, _, vectorstore = configure_mocks(monkeypatch)

    service = ingestion_module.LegalIngestionService()

    metadata = {
        "country": "Fake Country",
        "region": "Fake Region",
        "official_source": False,
        "source_name": "Fake Publisher",
        "provision_versions": {
            "section_1": {
                "provision_id": "section_1",
                "version_id": "section_1_v1",
                "valid_from": date(2020, 1, 1),
                "valid_until": None,
                "repeal_date": None,
                "amendment_reference": None,
                "legal_status": "In Force"
            }
        }
    }

    report = service.ingest_document(
        "test.txt",
        "official_test_source",
        metadata
    )

    stored_chunks = vectorstore.add_chunks.call_args.kwargs["chunks"]

    verified = stored_chunks[0]["metadata"]
    unverified = stored_chunks[1]["metadata"]

    assert verified["country"] == "USA"
    assert verified["region"] == "California"
    assert verified["official_source"] is True
    assert verified["source_name"] == "Official Test Source"

    assert verified["temporal_verified"] is True
    assert verified["version_id"] == "section_1_v1"
    assert verified["valid_from"] == "2020-01-01"

    assert unverified["temporal_verified"] is False
    assert unverified["temporal_status"] == "Unverified"

    assert report["verified_version_chunks"] == 1
    assert report["unverified_version_chunks"] == 1
    assert report["chunk_count"] == 2

    print("PASS: Trusted provenance overrides caller metadata")
    print("PASS: Verified provision version attached")
    print("PASS: Missing temporal metadata remains unverified")
    print("PASS: Ingestion report counts verified and unverified chunks")


def test_unknown_provision_rejected(monkeypatch):
    configure_mocks(monkeypatch)

    service = ingestion_module.LegalIngestionService()

    metadata = {
        "provision_versions": {
            "section_99": {
                "provision_id": "section_99",
                "version_id": "section_99_v1",
                "valid_from": date(2020, 1, 1),
                "legal_status": "In Force"
            }
        }
    }

    with pytest.raises(ValueError, match="not found in the document"):
        service.ingest_document(
            "test.txt",
            "official_test_source",
            metadata
        )

    print("PASS: Unknown provision references rejected")


def test_invalid_provision_version_rejected(monkeypatch):
    _, extractor, _ = configure_mocks(monkeypatch)

    service = ingestion_module.LegalIngestionService()

    metadata = {
        "provision_versions": {
            "section_1": {
                "provision_id": "section_1",
                "version_id": "section_1_v1",
                "valid_from": date(2025, 1, 1),
                "valid_until": date(2020, 1, 1),
                "legal_status": "In Force"
            }
        }
    }

    with pytest.raises(ValueError):
        service.ingest_document(
            "test.txt",
            "official_test_source",
            metadata
        )

    extractor.extract.assert_not_called()

    print("PASS: Invalid provision dates rejected")