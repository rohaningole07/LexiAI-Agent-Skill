from pathlib import Path
from typing import List, Dict, Optional

import chromadb


class ChromaVectorStore:
    """Manage persistent contract embeddings using ChromaDB."""

    COLLECTION_NAME = "lexiai_contract_chunks"

    def __init__(self):

        project_root = Path(__file__).resolve().parents[3]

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
        """Keep only metadata values supported by ChromaDB."""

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
        """
        Store or update all chunks belonging to a document.

        Existing chunks not included in the updated document
        are deleted to prevent stale data.
        """

        if not document_id:
            raise ValueError("Document ID cannot be empty.")

        if not chunks:
            raise ValueError("Chunks cannot be empty.")

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Number of chunks and embeddings must match."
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
            metadata["chunk_index"] = chunk["chunk_id"]

            ids.append(chunk_id)
            documents.append(chunk_text)
            metadatas.append(metadata)

        # Prevent duplicate IDs within the same ingestion.
        if len(ids) != len(set(ids)):
            raise ValueError(
                "Duplicate chunk IDs found in document."
            )

        # Update or insert the new document chunks.
        self.collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

        # Find chunks that existed before but are missing now.
        existing_records = self.collection.get(
            where={"document_id": document_id}
        )

        current_ids = set(ids)

        stale_ids = [
            existing_id
            for existing_id in existing_records["ids"]
            if existing_id not in current_ids
        ]

        # Remove stale chunks.
        if stale_ids:
            self.collection.delete(ids=stale_ids)

        return len(ids)

    def search(
        self,
        query_embedding: List[float],
        n_results: int = 5,
        document_id: Optional[str] = None
    ) -> List[Dict]:
        """Find contract chunks using semantic similarity."""

        if not query_embedding:
            raise ValueError("Query embedding cannot be empty.")

        if n_results <= 0:
            raise ValueError("n_results must be positive.")

        total_count = self.collection.count()

        if total_count == 0:
            return []

        query_args = {
            "query_embeddings": [query_embedding],
            "n_results": min(n_results, total_count),
            "include": [
                "documents",
                "metadatas",
                "distances"
            ]
        }

        if document_id:
            query_args["where"] = {
                "document_id": document_id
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
        """Delete all chunks belonging to a document."""

        if not document_id:
            raise ValueError("Document ID cannot be empty.")

        self.collection.delete(
            where={"document_id": document_id}
        )

    def count(self) -> int:
        """Return the total number of stored chunks."""

        return self.collection.count()


# Reusable vector store
chroma_store = ChromaVectorStore()
