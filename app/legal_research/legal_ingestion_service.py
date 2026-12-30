from datetime import datetime, timezone
from uuid import uuid4

from app.rag.extractors.document_extractor import document_extractor
from app.rag.embeddings.gemini_embeddings import gemini_embeddings

from app.schemas.legal_research import LegalProvisionVersion

from app.legal_research.legal_text_chunker import legal_text_chunker
from app.legal_research.legal_vectorstore import legal_vector_store
from app.legal_research.source_registry import legal_source_registry


class LegalIngestionService:
    """Ingest authorized legal documents with provision version metadata."""

    def ingest_document(
        self,
        file_path: str,
        source_id: str,
        metadata: dict
    ) -> dict:

        # 1. Validate input.
        if not file_path:
            raise ValueError("Document file path is required.")

        if not source_id:
            raise ValueError("Legal source ID is required.")

        if not isinstance(metadata, dict):
            raise ValueError("Metadata must be a dictionary.")

        # 2. Check source registration.
        source = legal_source_registry.get_source(source_id)

        if source is None:
            raise ValueError("Legal source is not registered.")

        # 3. Verify complete authorization.
        authorized_sources = {
            item.source_id
            for item in legal_source_registry.get_authorized_sources()
        }

        if source_id not in authorized_sources:
            raise PermissionError(
                "Legal source is not fully authorized for ingestion."
            )

        # 4. Validate supplied provision versions.
        supplied_versions = metadata.get("provision_versions", {})

        if not isinstance(supplied_versions, dict):
            raise ValueError(
                "provision_versions must be a dictionary."
            )

        provision_versions = {}

        for provision_id, version_data in supplied_versions.items():

            if not isinstance(version_data, dict):
                raise ValueError(
                    f"Version metadata for {provision_id} "
                    "must be a dictionary."
                )

            version = LegalProvisionVersion.model_validate(
                version_data
            )

            if version.provision_id != provision_id:
                raise ValueError(
                    f"Provision ID mismatch for {provision_id}."
                )

            provision_versions[provision_id] = (
                version.model_dump(mode="json")
            )

        # 5. Extract document.
        extracted = document_extractor.extract(file_path)

        if not extracted.get("text", "").strip():
            raise ValueError(
                "Document contains no extractable text."
            )

        # 6. Generate document ID.
        document_id = str(uuid4())

        # 7. Record trusted source provenance.
        ingestion_metadata = {
            **{
                key: value
                for key, value in metadata.items()
                if key != "provision_versions"
            },

            "source_id": source.source_id,
            "source_name": source.name,
            "publisher": source.publisher,
            "source_url": source.base_url,

            "country": source.country,
            "region": source.region or "",

            "authority_type": source.authority_type,
            "official_source": source.official_source,

            "license_name": source.license_name or "",
            "access_permission": source.access_permission,

            "permission_reviewed_by": source.reviewed_by,
            "permission_reviewed_at": (
                source.permission_reviewed_at.isoformat()
                if source.permission_reviewed_at
                else ""
            ),

            "permission_evidence": source.permission_evidence or "",
            "permission_scope": source.permission_scope or "",

            "ingested_at": datetime.now(timezone.utc).isoformat(),

            "document_name": extracted["file_name"],
            "document_type": extracted["file_type"]
        }

        # 8. Split document into legal provisions.
        chunks = legal_text_chunker.chunk_text(
            extracted["text"],
            metadata=ingestion_metadata
        )

        if not chunks:
            raise ValueError(
                "No legal chunks were generated."
            )

        # 9. Validate supplied provision IDs.
        detected_provision_ids = {
            chunk["metadata"]["provision_id"]
            for chunk in chunks
        }

        unknown_provisions = (
            set(provision_versions) - detected_provision_ids
        )

        if unknown_provisions:
            raise ValueError(
                "Version metadata references provisions "
                "not found in the document: "
                f"{sorted(unknown_provisions)}"
            )

        # 10. Attach temporal version information.
        verified_count = 0
        unverified_count = 0

        for chunk in chunks:

            provision_id = chunk["metadata"]["provision_id"]

            version = provision_versions.get(provision_id)

            if version:

                chunk["metadata"].update({
                    "version_id": version["version_id"],
                    "valid_from": version["valid_from"],
                    "valid_until": version["valid_until"] or "",
                    "repeal_date": version["repeal_date"] or "",
                    "amendment_reference": (
                        version["amendment_reference"] or ""
                    ),
                    "legal_status": version["legal_status"],
                    "temporal_status": "Verified",
                    "temporal_verified": True
                })

                verified_count += 1

            else:

                chunk["metadata"].update({
                    "version_id": "",
                    "valid_from": "",
                    "valid_until": "",
                    "repeal_date": "",
                    "amendment_reference": "",
                    "legal_status": "Unknown",
                    "temporal_status": "Unverified",
                    "temporal_verified": False
                })

                unverified_count += 1

        # 11. Generate embeddings.
        chunk_texts = [
            chunk["text"]
            for chunk in chunks
        ]

        embeddings = gemini_embeddings.embed_documents(
            chunk_texts
        )

        if len(embeddings) != len(chunks):
            raise ValueError(
                "Embedding count does not match legal chunk count."
            )

        # 12. Store legal knowledge separately.
        stored_count = legal_vector_store.add_chunks(
            document_id=document_id,
            chunks=chunks,
            embeddings=embeddings
        )

        if stored_count != len(chunks):
            raise RuntimeError(
                "Stored chunk count does not match "
                "generated legal chunk count."
            )

        # 13. Return ingestion report.
        return {
            "document_id": document_id,
            "source_id": source_id,

            "file_name": extracted["file_name"],
            "file_type": extracted["file_type"],

            "page_count": extracted["page_count"],
            "character_count": extracted["character_count"],

            "chunk_count": stored_count,

            "verified_version_chunks": verified_count,
            "unverified_version_chunks": unverified_count,

            "jurisdiction": source.country,
            "region": source.region,

            "permission_reviewed_by": source.reviewed_by,
            "permission_reviewed_at": (
                source.permission_reviewed_at.isoformat()
                if source.permission_reviewed_at
                else None
            ),

            "ingested_at": ingestion_metadata["ingested_at"],

            "status": "Successfully ingested"
        }


legal_ingestion_service = LegalIngestionService()