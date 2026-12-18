import re
from typing import List, Dict


class TextChunker:
    """Split contract text while preserving headings and clause boundaries."""

    HEADING_PATTERN = re.compile(
        r"^\s*(?:#{1,6}\s+.+|\d+(?:\.\d+)*[.)]?\s+[A-Z].*)\s*$"
    )

    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 150
    ):
        if chunk_size <= 0:
            raise ValueError("Chunk size must be positive.")

        if chunk_overlap < 0:
            raise ValueError("Chunk overlap cannot be negative.")

        if chunk_overlap >= chunk_size:
            raise ValueError(
                "Chunk overlap must be smaller than chunk size."
            )

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def _normalize_text(self, text: str) -> str:

        text = text.replace("\r\n", "\n").replace("\r", "\n")

        lines = []

        for line in text.split("\n"):
            line = re.sub(r"[ \t]+", " ", line).strip()
            lines.append(line)

        text = "\n".join(lines)
        text = re.sub(r"\n{3,}", "\n\n", text)

        return text.strip()

    def _build_sections(self, text: str) -> List[str]:

        sections = []
        current_section = []

        for line in text.split("\n"):

            if not line.strip():
                continue

            is_heading = bool(
                self.HEADING_PATTERN.match(line)
            )

            if is_heading and current_section:
                sections.append(
                    "\n".join(current_section).strip()
                )
                current_section = []

            current_section.append(line)

        if current_section:
            sections.append(
                "\n".join(current_section).strip()
            )

        return sections

    def _split_long_section(self, section: str) -> List[str]:

        lines = section.split("\n", 1)

        if len(lines) == 2 and self.HEADING_PATTERN.match(lines[0]):
            heading = lines[0]
            content = lines[1]
        else:
            heading = ""
            content = section

        prefix = heading + "\n" if heading else ""

        sentences = re.split(
            r"(?<=[.!?])\s+",
            content
        )

        chunks = []
        current = prefix

        for sentence in sentences:

            sentence = sentence.strip()

            if not sentence:
                continue

            candidate = (
                current + " " + sentence
            ).strip()

            if len(candidate) <= self.chunk_size:
                current = candidate
                continue

            if current.strip() and current.strip() != prefix.strip():
                chunks.append(current.strip())
                current = prefix

            words = sentence.split()

            while words:

                available = self.chunk_size - len(current)
                piece = []

                while words:
                    candidate_word = " ".join(
                        piece + [words[0]]
                    )

                    if len(candidate_word) > available:
                        break

                    piece.append(words.pop(0))

                if not piece:
                    piece.append(words.pop(0))

                current = (
                    current + " " + " ".join(piece)
                ).strip()

                if words:
                    chunks.append(current)
                    current = prefix

        if current.strip():
            chunks.append(current.strip())

        return chunks

    def _get_overlap(
        self,
        previous_sections: List[str]
    ) -> List[str]:
        """Reuse complete previous sections within the overlap limit."""

        overlap = []
        total_length = 0

        for section in reversed(previous_sections):

            section_length = len(section)

            if total_length + section_length > self.chunk_overlap:
                break

            overlap.insert(0, section)
            total_length += section_length

        return overlap

    def chunk_text(
        self,
        text: str,
        metadata: dict = None
    ) -> List[Dict]:

        if not text or not text.strip():
            raise ValueError("Text cannot be empty.")

        text = self._normalize_text(text)
        metadata = metadata or {}

        sections = self._build_sections(text)

        chunks = []
        current_sections = []
        previous_sections = []

        for section in sections:

            if len(section) > self.chunk_size:

                if current_sections:
                    chunks.append(
                        "\n\n".join(current_sections)
                    )

                current_sections = []

                long_chunks = self._split_long_section(section)
                chunks.extend(long_chunks)

                previous_sections = [section]
                continue

            candidate = "\n\n".join(
                current_sections + [section]
            )

            if len(candidate) <= self.chunk_size:
                current_sections.append(section)

            else:

                if current_sections:
                    chunks.append(
                        "\n\n".join(current_sections)
                    )

                overlap_sections = self._get_overlap(
                    current_sections
                )

                current_sections = overlap_sections + [section]

                # If overlap plus the next section is too large,
                # prioritize the new section.
                while (
                    len("\n\n".join(current_sections))
                    > self.chunk_size
                    and overlap_sections
                ):
                    overlap_sections.pop(0)
                    current_sections = overlap_sections + [section]

                previous_sections = current_sections[:-1]

        if current_sections:
            chunks.append(
                "\n\n".join(current_sections)
            )

        results = []

        for index, chunk in enumerate(chunks):

            results.append({
                "chunk_id": index,
                "text": chunk,
                "metadata": {
                    **metadata,
                    "chunk_index": index,
                    "character_count": len(chunk)
                }
            })

        return results


# Reusable chunker instance
text_chunker = TextChunker(
    chunk_size=1000,
    chunk_overlap=150
)