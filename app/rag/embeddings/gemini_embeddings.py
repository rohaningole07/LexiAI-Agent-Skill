import time
from typing import List, Optional

from google.genai import types

from app.core.llm import gemini_service


class GeminiEmbeddings:
    """Generate semantic embeddings using Google's Gemini model."""

    MODEL_NAME = "gemini-embedding-001"
    OUTPUT_DIMENSIONALITY = 768
    BATCH_SIZE = 100

    def __init__(self):
        # Reuse the existing Gemini API client
        self.client = gemini_service.client

    def _generate_embeddings(
        self,
        texts: List[str],
        task_type: str,
        title: Optional[str] = None
    ) -> List[List[float]]:

        if not texts:
            raise ValueError("Text list cannot be empty.")

        if any(not text or not text.strip() for text in texts):
            raise ValueError("Input texts cannot contain empty values.")

        config = types.EmbedContentConfig(
            task_type=task_type,
            output_dimensionality=self.OUTPUT_DIMENSIONALITY,
            title=title
        )

        max_attempts = 3

        for attempt in range(1, max_attempts + 1):

            try:
                response = self.client.models.embed_content(
                    model=self.MODEL_NAME,
                    contents=texts,
                    config=config
                )

                if not response.embeddings:
                    raise RuntimeError(
                        "Gemini returned empty embeddings."
                    )

                embeddings = [
                    embedding.values
                    for embedding in response.embeddings
                ]

                if len(embeddings) != len(texts):
                    raise RuntimeError(
                        "Embedding count does not match input count."
                    )

                if any(
                    not vector or len(vector) != self.OUTPUT_DIMENSIONALITY
                    for vector in embeddings
                ):
                    raise RuntimeError(
                        "Invalid embedding dimensions returned."
                    )

                return embeddings

            except Exception as error:

                if (
                    attempt < max_attempts
                    and gemini_service._is_temporary_error(error)
                ):
                    wait_time = 2 ** attempt

                    print(
                        f"Temporary embedding error. "
                        f"Retrying in {wait_time} seconds..."
                    )

                    time.sleep(wait_time)
                    continue

                raise RuntimeError(
                    f"Gemini embedding generation failed: {error}"
                ) from error

    def embed_documents(
        self,
        texts: List[str],
        title: Optional[str] = None
    ) -> List[List[float]]:
        """Generate embeddings for contract chunks."""

        if not texts:
            raise ValueError("Document list cannot be empty.")

        all_embeddings = []

        # Process documents in batches
        for start in range(0, len(texts), self.BATCH_SIZE):

            batch = texts[
                start:start + self.BATCH_SIZE
            ]

            batch_embeddings = self._generate_embeddings(
                texts=batch,
                task_type="RETRIEVAL_DOCUMENT",
                title=title
            )

            all_embeddings.extend(batch_embeddings)

        return all_embeddings

    def embed_query(self, query: str) -> List[float]:
        """Generate an embedding for a user's search query."""

        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")

        embeddings = self._generate_embeddings(
            texts=[query],
            task_type="RETRIEVAL_QUERY"
        )

        return embeddings[0]


# Reusable embedding service
gemini_embeddings = GeminiEmbeddings()