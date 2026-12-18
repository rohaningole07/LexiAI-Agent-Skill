from typing import List, Dict, Optional

from app.rag.embeddings.gemini_embeddings import gemini_embeddings
from app.rag.vectorstore.chroma_store import chroma_store


class RetrievalService:
    """
    Retrieve relevant contract clauses using semantic search.
    """

    def retrieve(
        self,
        question: str,
        document_id: Optional[str] = None,
        top_k: int = 5
    ) -> List[Dict]:
        """
        Convert a question into an embedding and retrieve
        the most relevant contract chunks.
        """

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        if top_k <= 0:
            raise ValueError("top_k must be positive.")

        # Step 1: Convert question into an embedding
        query_embedding = gemini_embeddings.embed_query(
            question.strip()
        )

        # Step 2: Search ChromaDB
        results = chroma_store.search(
            query_embedding=query_embedding,
            n_results=top_k,
            document_id=document_id
        )

        # Step 3: Format retrieved results
        retrieved_chunks = []

        for result in results:

            retrieved_chunks.append({
                "chunk_id": result["chunk_id"],
                "text": result["text"],
                "metadata": result["metadata"],
                "distance": result["distance"]
            })

        return retrieved_chunks


# Reusable retrieval service
retrieval_service = RetrievalService()