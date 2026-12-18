from app.rag.embeddings.gemini_embeddings import gemini_embeddings
from app.rag.vectorstore.chroma_store import chroma_store


DOCUMENT_ID = "stale_chunk_test"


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

    print("\nSTALE CHUNK DETECTION TEST")
    print("=" * 45)

    cleanup()

    try:
        # Original document contains 3 chunks
        original_texts = [
            "Employee name: Rahul Sharma.",
            "Monthly salary: INR 45,000.",
            "Termination notice period: 180 days."
        ]

        original_chunks = [
            create_chunk(f"chunk_{i}", text)
            for i, text in enumerate(original_texts)
        ]

        original_embeddings = gemini_embeddings.embed_documents(
            original_texts
        )

        chroma_store.add_chunks(
            DOCUMENT_ID,
            original_chunks,
            original_embeddings
        )

        original_count = chroma_store.collection.count()

        original_records = chroma_store.collection.get(
            where={"document_id": DOCUMENT_ID}
        )

        original_document_count = len(original_records["ids"])

        assert original_document_count == 3

        print("PASS: Original document contains 3 chunks.")

        # Updated document contains only 2 chunks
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

        updated_records = chroma_store.collection.get(
            where={"document_id": DOCUMENT_ID}
        )

        remaining_ids = updated_records["ids"]
        remaining_count = len(remaining_ids)

        print("\nOriginal chunks:", original_document_count)
        print("Expected updated chunks:", 2)
        print("Actual stored chunks:", remaining_count)

        stale_ids = [
            chunk_id
            for chunk_id in remaining_ids
            if chunk_id.endswith("chunk_2")
        ]

        if stale_ids:
            print("\nISSUE DETECTED: Old chunks still exist.")
            print("Stale chunk IDs:", stale_ids)
            print(
                "The current add_chunks() method does not "
                "remove chunks missing from the updated document."
            )
        else:
            assert remaining_count == 2
            print("\nPASS: No stale chunks found.")

        print("\n" + "=" * 45)
        print("STALE CHUNK DETECTION COMPLETED")
        print("=" * 45)

    finally:
        cleanup()
        print("\nTest document cleaned up.")


if __name__ == "__main__":
    run_test()
