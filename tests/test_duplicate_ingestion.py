from app.rag.embeddings.gemini_embeddings import gemini_embeddings
from app.rag.vectorstore.chroma_store import chroma_store


DOCUMENT_ID = "duplicate_ingestion_test"


def create_chunk(chunk_id, text):
    return {
        "chunk_id": chunk_id,
        "text": text,
        "metadata": {
            "section": "Employment Agreement"
        }
    }


def cleanup():
    chroma_store.delete_document(DOCUMENT_ID)


def run_test():

    print("\nDUPLICATE DOCUMENT INGESTION TEST")
    print("=" * 45)

    cleanup()

    try:
        # Initial document content
        original_texts = [
            "Employee name: Rahul Sharma.",
            "Monthly salary: INR 45,000."
        ]

        original_chunks = [
            create_chunk(f"chunk_{i}", text)
            for i, text in enumerate(original_texts)
        ]

        original_embeddings = gemini_embeddings.embed_documents(
            original_texts
        )

        # First ingestion
        chroma_store.add_chunks(
            DOCUMENT_ID,
            original_chunks,
            original_embeddings
        )

        results_first = chroma_store.search(
            query_embedding=original_embeddings[0],
            n_results=10,
            document_id=DOCUMENT_ID
        )

        first_count = len(results_first)

        assert first_count == 2, (
            f"Expected 2 chunks after first upload, got {first_count}."
        )

        print("PASS: First upload stored 2 chunks.")

        # Upload the exact same document again
        chroma_store.add_chunks(
            DOCUMENT_ID,
            original_chunks,
            original_embeddings
        )

        results_second = chroma_store.search(
            query_embedding=original_embeddings[0],
            n_results=10,
            document_id=DOCUMENT_ID
        )

        second_count = len(results_second)

        assert second_count == first_count, (
            "Duplicate upload created additional chunks."
        )

        print("PASS: Re-upload did not create duplicate chunks.")

        # Update the document content
        updated_texts = [
            "Employee name: Rahul Sharma.",
            "Monthly salary: INR 55,000."
        ]

        updated_chunks = [
            create_chunk(f"chunk_{i}", text)
            for i, text in enumerate(updated_texts)
        ]

        updated_embeddings = gemini_embeddings.embed_documents(
            updated_texts
        )

        chroma_store.add_chunks(
            DOCUMENT_ID,
            updated_chunks,
            updated_embeddings
        )

        updated_results = chroma_store.search(
            query_embedding=updated_embeddings[1],
            n_results=10,
            document_id=DOCUMENT_ID
        )

        updated_count = len(updated_results)

        assert updated_count == 2, (
            "Updating the document created duplicate chunks."
        )

        stored_texts = [
            result["text"] for result in updated_results
        ]

        assert "Monthly salary: INR 55,000." in stored_texts, (
            "Updated salary was not stored."
        )

        assert "Monthly salary: INR 45,000." not in stored_texts, (
            "Old salary content still exists."
        )

        print("PASS: Updated content replaced the old content.")
        print("PASS: Total chunks remained 2 after updating.")

        print("\n" + "=" * 45)
        print("ALL DUPLICATE INGESTION TESTS PASSED")
        print("=" * 45)

    finally:
        cleanup()
        print("\nTest document cleaned up.")


if __name__ == "__main__":
    run_test()
