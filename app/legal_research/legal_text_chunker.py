import re
from typing import Dict, List


class LegalTextChunker:
    """Split legal documents while preserving legal provision references."""

    DEFAULT_CHUNK_SIZE = 1200
    DEFAULT_OVERLAP = 200

    LEGAL_HEADING_PATTERN = re.compile(
        r"^\s*(?:"
        r"(?:section|sec\.|article|art\.|chapter|part|"
        r"schedule|annex|annexure|regulation|rule|"
        r"clause|paragraph|subsection|recital)\s+"
        r"[\w()./-]+(?:\s*[:.-]\s*.*|\s+.*)?"
        r"|§+\s*[\w.-]+(?:\s+.*)?"
        r"|"
        r"\d+(?:\.\d+){0,5}[.)]?\s+[A-Z][^\n]{1,120}"
        r")\s*$",
        re.IGNORECASE
    )

    REFERENCE_PATTERN = re.compile(
        r"^\s*(section|sec\.|article|art\.|chapter|part|"
        r"schedule|annex|annexure|regulation|rule|"
        r"clause|paragraph|subsection|recital)\s+"
        r"([\w()./-]+)",
        re.IGNORECASE
    )

    def __init__(
        self,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
        overlap: int = DEFAULT_OVERLAP
    ):
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive.")

        if overlap < 0 or overlap >= chunk_size:
            raise ValueError("Invalid overlap value.")

        self.chunk_size = chunk_size
        self.overlap = overlap

    def _is_legal_heading(self, line: str) -> bool:
        return bool(self.LEGAL_HEADING_PATTERN.match(line.strip()))

    def _extract_reference(self, heading: str) -> str:

        match = self.REFERENCE_PATTERN.match(heading)

        if match:
            return match.group(2)

        match = re.match(
            r"^\s*§+\s*([\w.-]+)|^(\d+(?:\.\d+){0,5})",
            heading,
            re.IGNORECASE
        )

        if match:
            return next(
                (value for value in match.groups() if value),
                heading
            )

        return heading

    def _extract_provision_identity(self, heading: str):

        match = self.REFERENCE_PATTERN.match(heading)

        if match:
            provision_type = match.group(1).lower()
            reference = match.group(2)

            type_aliases = {
                "sec.": "section",
                "art.": "article"
            }

            provision_type = type_aliases.get(
                provision_type,
                provision_type
            )

        elif re.match(r"^\s*§+", heading):
            provision_type = "section"
            reference = self._extract_reference(heading)

        else:
            provision_type = "general"
            reference = "general"

        normalized_reference = re.sub(
            r"[^a-zA-Z0-9]+",
            "_",
            reference
        ).strip("_").lower()

        provision_id = (
            f"{provision_type}_{normalized_reference}"
        )

        return provision_type, provision_id

    def _split_long_text(self, text: str) -> List[str]:

        parts = []
        remaining = text.strip()

        while len(remaining) > self.chunk_size:

            split_position = remaining.rfind(
                " ", 0, self.chunk_size
            )

            if split_position <= 0:
                split_position = self.chunk_size

            parts.append(
                remaining[:split_position].strip()
            )

            next_position = max(
                split_position - self.overlap, 1
            )

            remaining = remaining[next_position:].strip()

        if remaining:
            parts.append(remaining)

        return parts

    def chunk_text(
        self,
        text: str,
        metadata: Dict = None
    ) -> List[Dict]:

        if not text or not text.strip():
            raise ValueError("Legal document text cannot be empty.")

        metadata = metadata or {}

        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip()
        ]

        sections = []

        current_heading = "General Provisions"
        current_reference = "General"
        current_content = []

        for line in lines:

            if self._is_legal_heading(line):

                if current_content:
                    sections.append({
                        "heading": current_heading,
                        "section_reference": current_reference,
                        "text": "\n".join(current_content)
                    })

                current_heading = line
                current_reference = self._extract_reference(line)
                current_content = [line]

            else:
                current_content.append(line)

        if current_content:
            sections.append({
                "heading": current_heading,
                "section_reference": current_reference,
                "text": "\n".join(current_content)
            })

        chunks = []

        for section in sections:

            section_text = section["text"].strip()

            if len(section_text) <= self.chunk_size:
                text_parts = [section_text]
            else:
                text_parts = self._split_long_text(section_text)

            provision_type, provision_id = (
                self._extract_provision_identity(
                    section["heading"]
                )
            )

            for part in text_parts:

                chunk_index = len(chunks)

                chunks.append({
                    "chunk_id": f"legal_chunk_{chunk_index}",
                    "text": part,
                    "metadata": {
                        **metadata,
                        "section_heading": section["heading"],
                        "section_reference": section["section_reference"],
                        "provision_type": provision_type,
                        "provision_id": provision_id,
                        "chunk_index": chunk_index
                    }
                })

        return chunks


legal_text_chunker = LegalTextChunker()