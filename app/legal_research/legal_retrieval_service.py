from datetime import date
from typing import Dict, List, Optional

from app.rag.embeddings.gemini_embeddings import gemini_embeddings
from app.legal_research.legal_vectorstore import legal_vector_store


class LegalRetrievalService:
    """Retrieve legal knowledge using jurisdiction and temporal filters."""

    def retrieve(
        self,
        question: str,
        country: str,
        region: Optional[str] = None,
        document_id: Optional[str] = None,
        authority_type: Optional[str] = None,
        legal_status: Optional[str] = None,
        applicable_date: Optional[date] = None,
        top_k: int = 5
    ) -> List[Dict]:

        # 1. Validate input.
        if not question or not question.strip():
            raise ValueError("Research question cannot be empty.")

        if not country or not country.strip():
            raise ValueError("Country or jurisdiction is required.")

        if top_k <= 0:
            raise ValueError("top_k must be positive.")

        if applicable_date is not None and not isinstance(
            applicable_date, date
        ):
            raise ValueError("applicable_date must be a date.")

        # 2. Generate query embedding.
        query_embedding = gemini_embeddings.embed_query(question)

        # 3. Build jurisdiction and authority filters.
        filters = {
            "country": country
        }

        if region:
            filters["region"] = region

        if authority_type:
            filters["authority_type"] = authority_type

        if legal_status:
            filters["legal_status"] = legal_status

        # 4. Retrieve additional candidates because temporal filtering
        # may remove some semantically relevant results.
        total_chunks = legal_vector_store.count()

        if total_chunks == 0:
            return []

        candidate_count = min(
            total_chunks,
            max(top_k * 5, top_k)
        )

        results = legal_vector_store.search(
            query_embedding=query_embedding,
            n_results=candidate_count,
            document_id=document_id,
            filters=filters
        )

        # 5. Apply historical validity filtering.
        if applicable_date is not None:

            filtered_results = []

            for result in results:

                metadata = result.get("metadata", {})

                # Only use explicitly verified temporal records.
                if metadata.get("temporal_verified") is not True:
                    continue

                valid_from_value = metadata.get("valid_from")
                valid_until_value = metadata.get("valid_until")
                repeal_date_value = metadata.get("repeal_date")

                # A verified version must have a valid start date.
                if not valid_from_value:
                    continue

                try:
                    valid_from = date.fromisoformat(
                        valid_from_value
                    )

                    valid_until = (
                        date.fromisoformat(valid_until_value)
                        if valid_until_value
                        else None
                    )

                    repeal_date = (
                        date.fromisoformat(repeal_date_value)
                        if repeal_date_value
                        else None
                    )

                except (ValueError, TypeError):
                    # Malformed temporal metadata cannot establish validity.
                    continue

                # Exclude versions that were not yet effective.
                if valid_from > applicable_date:
                    continue

                # valid_until is inclusive.
                if (
                    valid_until is not None
                    and applicable_date > valid_until
                ):
                    continue

                # A provision is excluded on or after its repeal date.
                if (
                    repeal_date is not None
                    and applicable_date >= repeal_date
                ):
                    continue

                filtered_results.append(result)

            results = filtered_results

        # 6. Preserve semantic ranking and return requested count.
        results.sort(
            key=lambda item: item.get("distance", float("inf"))
        )

        return results[:top_k]


legal_retrieval_service = LegalRetrievalService()