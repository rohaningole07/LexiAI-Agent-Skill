from pathlib import Path
from typing import Dict, List, Optional

import chromadb


class LegalVectorStore:
    """Manage legal knowledge embeddings separately from contracts."""

    COLLECTION_NAME = "lexiai_legal_knowledge"

    def __init__(self):

        project_root = Path(__file__).resolve().parents[2]

        self.persist_directory = (
            project_root / "data" / "chroma"
        )

        self.persist_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        self.client = chromadb.PersistentClient(
            path=str(self.persist_directory)
        )

        self.collection = self.client.get_or_create_collection(
            name=self.COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"}
        )

    @staticmethod
    def _clean_metadata(metadata: Dict) -> Dict:
        """Convert metadata into ChromaDB-supported values."""

        cleaned = {}

        for key, value in metadata.items():

            if value is None:
                continue

            if isinstance(value, (str, int, float, bool)):
                cleaned[key] = value
            else:
                cleaned[key] = str(value)

        return cleaned

    def add_chunks(
        self,
        document_id: str,
        chunks: List[Dict],
        embeddings: List[List[float]]
    ) -> int:

        if not document_id:
            raise ValueError("Document ID cannot be empty.")

        if not chunks:
            raise ValueError("Chunks cannot be empty.")

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Chunks and embeddings must have matching lengths."
            )

        ids = []
        documents = []
        metadatas = []

        for index, chunk in enumerate(chunks):

            chunk_text = chunk.get("text", "")

            if not chunk_text.strip():
                raise ValueError(
                    f"Chunk {index} contains empty text."
                )

            chunk_id = f"{document_id}_{chunk['chunk_id']}"

            metadata = self._clean_metadata(
                chunk.get("metadata", {})
            )

            metadata["document_id"] = document_id
            metadata["chunk_index"] = index

            ids.append(chunk_id)
            documents.append(chunk_text)
            metadatas.append(metadata)

        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate chunk IDs detected.")

        self.collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

        existing = self.collection.get(
            where={"document_id": document_id}
        )

        current_ids = set(ids)

        stale_ids = [
            existing_id
            for existing_id in existing["ids"]
            if existing_id not in current_ids
        ]

        if stale_ids:
            self.collection.delete(ids=stale_ids)

        return len(ids)

    def search(
        self,
        query_embedding: List[float],
        n_results: int = 5,
        document_id: Optional[str] = None,
        filters: Optional[Dict] = None
    ) -> List[Dict]:
        """Search legal documents with metadata filters."""

        if not query_embedding:
            raise ValueError("Query embedding cannot be empty.")

        if n_results <= 0:
            raise ValueError("n_results must be positive.")

        if self.collection.count() == 0:
            return []

        conditions = []

        if document_id:
            conditions.append({
                "document_id": document_id
            })

        if filters:
            for key, value in filters.items():

                if value is None:
                    continue

                conditions.append({
                    key: value
                })

        query_args = {
            "query_embeddings": [query_embedding],
            "n_results": n_results,
            "include": [
                "documents",
                "metadatas",
                "distances"
            ]
        }

        if len(conditions) == 1:
            query_args["where"] = conditions[0]

        elif len(conditions) > 1:
            query_args["where"] = {
                "$and": conditions
            }

        results = self.collection.query(**query_args)

        matches = []

        for index, chunk_id in enumerate(results["ids"][0]):

            matches.append({
                "chunk_id": chunk_id,
                "text": results["documents"][0][index],
                "metadata": results["metadatas"][0][index],
                "distance": results["distances"][0][index]
            })

        return matches

    def delete_document(self, document_id: str) -> None:

        if not document_id:
            raise ValueError("Document ID cannot be empty.")

        self.collection.delete(
            where={"document_id": document_id}
        )

    def count(self) -> int:
        return self.collection.count()


# Independent legal knowledge store
legal_vector_store = LegalVectorStore()