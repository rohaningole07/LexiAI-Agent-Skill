from app.rag.embeddings.gemini_embeddings import gemini_embeddings
from app.rag.vectorstore.chroma_store import chroma_store


DOCUMENT_A = "isolation_test_contract_A"
DOCUMENT_B = "isolation_test_contract_B"


def create_chunk(chunk_id, text):
    return {
        "chunk_id": chunk_id,
        "text": text,
        "metadata": {
            "section": "Compensation"
        }
    }


def cleanup():
    chroma_store.delete_document(DOCUMENT_A)
    chroma_store.delete_document(DOCUMENT_B)


def run_test():

    print("\nMULTI-DOCUMENT ISOLATION TEST")
    print("=" * 45)

    cleanup()

    try:
        # Contract A
        text_a = (
            "Employee name: Rahul Sharma. "
            "Monthly salary: INR 45,000. "
            "Designation: Software Developer."
        )

        # Contract B
        text_b = (
            "Employee name: Amit Sharma. "
            "Monthly salary: INR 60,000. "
            "Designation: Senior Developer."
        )

        chunks_a = [create_chunk("chunk_0", text_a)]
        chunks_b = [create_chunk("chunk_0", text_b)]

        # Generate embeddings
        embedding_a = gemini_embeddings.embed_documents(
            [text_a]
        )

        embedding_b = gemini_embeddings.embed_documents(
            [text_b]
        )

        # Store both contracts
        chroma_store.add_chunks(
            DOCUMENT_A,
            chunks_a,
            embedding_a
        )

        chroma_store.add_chunks(
            DOCUMENT_B,
            chunks_b,
            embedding_b
        )

        print("\nBoth contracts stored successfully.")

        # Query Contract A
        query = "What is the employee monthly salary?"

        query_embedding = gemini_embeddings.embed_query(query)

        results_a = chroma_store.search(
            query_embedding=query_embedding,
            n_results=5,
            document_id=DOCUMENT_A
        )

        # Query Contract B
        results_b = chroma_store.search(
            query_embedding=query_embedding,
            n_results=5,
            document_id=DOCUMENT_B
        )

        # Test Contract A
        assert len(results_a) > 0, "Contract A returned no results."

        assert all(
            result["metadata"]["document_id"] == DOCUMENT_A
            for result in results_a
        ), "Contract A contains chunks from another document."

        assert any(
            "Rahul Sharma" in result["text"]
            and "45,000" in result["text"]
            for result in results_a
        ), "Contract A returned incorrect contract content."

        print("\nPASS: Contract A retrieves only Rahul Sharma's contract.")

        # Test Contract B
        assert len(results_b) > 0, "Contract B returned no results."

        assert all(
            result["metadata"]["document_id"] == DOCUMENT_B
            for result in results_b
        ), "Contract B contains chunks from another document."

        assert any(
            "Amit Sharma" in result["text"]
            and "60,000" in result["text"]
            for result in results_b
        ), "Contract B returned incorrect contract content."

        print("PASS: Contract B retrieves only Amit Sharma's contract.")

        # Test nonexistent document
        results_missing = chroma_store.search(
            query_embedding=query_embedding,
            n_results=5,
            document_id="nonexistent_contract"
        )

        assert results_missing == [], (
            "Nonexistent document unexpectedly returned results."
        )

        print("PASS: Nonexistent document returns no results.")

        print("\n" + "=" * 45)
        print("ALL MULTI-DOCUMENT ISOLATION TESTS PASSED")
        print("=" * 45)

    finally:
        cleanup()
        print("\nTest documents cleaned up.")


if __name__ == "__main__":
    run_test()
