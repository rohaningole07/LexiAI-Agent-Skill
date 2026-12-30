import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

from pydantic import BaseModel


class LegalSourceRegistration(BaseModel):
    """Registration details for a legal research source."""

    source_id: str
    name: str
    country: str
    region: Optional[str] = None
    authority_type: str
    base_url: str
    publisher: str

    official_source: bool = False
    access_method: str = "Manual verification required"

    license_name: Optional[str] = None
    access_permission: str = "Unverified"
    ingestion_enabled: bool = False

    # Permission review records
    reviewed_by: Optional[str] = None
    permission_reviewed_at: Optional[datetime] = None
    permission_evidence: Optional[str] = None
    permission_scope: Optional[str] = None

    notes: Optional[str] = None


class LegalSourceRegistry:
    """Maintain legal source registrations in persistent JSON storage."""

    def __init__(self):
        project_root = Path(__file__).resolve().parents[2]

        self.storage_path = (
            project_root
            / "data"
            / "legal_sources"
            / "source_registry.json"
        )

        self.storage_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self._sources: Dict[str, LegalSourceRegistration] = {}

        self._load_sources()

    def _load_sources(self):
        """Load previously registered sources."""

        if not self.storage_path.exists():
            self._save_sources()
            return

        try:
            with self.storage_path.open(
                "r",
                encoding="utf-8"
            ) as file:
                data = json.load(file)

            if not isinstance(data, list):
                raise ValueError("Registry JSON must contain a list.")

            for item in data:
                source = LegalSourceRegistration(**item)

                if source.source_id in self._sources:
                    raise ValueError(
                        f"Duplicate source ID: {source.source_id}"
                    )

                self._sources[source.source_id] = source

        except (json.JSONDecodeError, ValueError) as error:
            raise RuntimeError(
                f"Unable to load legal source registry: {error}"
            ) from error

    def _save_sources(self):
        """Persist all registered sources."""

        data = [
            source.model_dump(mode="json")
            for source in self._sources.values()
        ]

        temporary_path = self.storage_path.with_suffix(".tmp")

        with temporary_path.open(
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False
            )

        temporary_path.replace(self.storage_path)

    def register_source(
        self,
        source: LegalSourceRegistration
    ) -> LegalSourceRegistration:
        """Register a source in an unauthorized state."""

        if source.source_id in self._sources:
            raise ValueError(
                f"Source already registered: {source.source_id}"
            )

        # Registration must never grant ingestion permission.
        source.ingestion_enabled = False
        source.access_permission = "Unverified"

        # Approval must happen separately.
        source.reviewed_by = None
        source.permission_reviewed_at = None
        source.permission_evidence = None
        source.permission_scope = None

        self._sources[source.source_id] = source

        try:
            self._save_sources()
        except Exception:
            self._sources.pop(source.source_id, None)
            raise

        return source

    def get_source(
        self,
        source_id: str
    ) -> Optional[LegalSourceRegistration]:
        return self._sources.get(source_id)

    def list_sources(
        self,
        country: Optional[str] = None
    ) -> List[LegalSourceRegistration]:

        sources = list(self._sources.values())

        if country:
            sources = [
                source
                for source in sources
                if source.country.lower() == country.lower()
            ]

        return sources

    def enable_ingestion(
        self,
        source_id: str,
        verified_permission: bool,
        verification_notes: str,
        reviewed_by: Optional[str] = None,
        permission_evidence: Optional[str] = None,
        permission_scope: Optional[str] = None
    ) -> LegalSourceRegistration:
        """
        Enable ingestion after a human permission review.

        Approval is an internal human attestation.
        It does not independently verify licensing or legal permissions.
        """

        source = self.get_source(source_id)

        if source is None:
            raise ValueError("Legal source not found.")

        if verified_permission is not True:
            raise ValueError(
                "Ingestion cannot be enabled without explicit approval."
            )

        if not verification_notes or not verification_notes.strip():
            raise ValueError("Verification notes are required.")

        if not reviewed_by or not reviewed_by.strip():
            raise ValueError("Reviewer identity is required.")

        if not permission_evidence or not permission_evidence.strip():
            raise ValueError(
                "Permission evidence or reference is required."
            )

        if not permission_scope or not permission_scope.strip():
            raise ValueError(
                "Permission scope must be documented."
            )

        source.access_permission = "Verified"
        source.ingestion_enabled = True

        source.reviewed_by = reviewed_by.strip()
        source.permission_reviewed_at = datetime.now(timezone.utc)
        source.permission_evidence = permission_evidence.strip()
        source.permission_scope = permission_scope.strip()

        source.notes = verification_notes.strip()

        self._save_sources()

        return source

    def disable_ingestion(
        self,
        source_id: str,
        reason: str
    ) -> LegalSourceRegistration:

        source = self.get_source(source_id)

        if source is None:
            raise ValueError("Legal source not found.")

        if not reason or not reason.strip():
            raise ValueError(
                "A reason for disabling ingestion is required."
            )

        source.ingestion_enabled = False
        source.access_permission = "Unverified"
        source.notes = reason.strip()

        self._save_sources()

        return source

    def get_authorized_sources(
        self,
        country: Optional[str] = None
    ) -> List[LegalSourceRegistration]:

        return [
            source
            for source in self.list_sources(country)
            if source.ingestion_enabled
            and source.access_permission == "Verified"
            and source.reviewed_by
            and source.permission_reviewed_at
            and source.permission_evidence
            and source.permission_scope
        ]


# Shared persistent registry instance
legal_source_registry = LegalSourceRegistry()