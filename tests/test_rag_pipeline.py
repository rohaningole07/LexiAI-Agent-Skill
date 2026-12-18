import json

from app.rag.answering.rag_answer_service import rag_answer_service
from app.rag.extractors.document_extractor import document_extractor
from app.rag.chunking.text_chunker import text_chunker
from app.rag.embeddings.gemini_embeddings import gemini_embeddings
from app.rag.vectorstore.chroma_store import chroma_store


SAMPLE_FILE = "examples/employment_agreement.pdf"
DOCUMENT_ID = "employment_agreement_pipeline_test"


def run_pipeline_test():

    print("\n========== LEXIAI END-TO-END RAG TEST ==========\n")

    # Step 1: Extract document
    print("STEP 1: Document Extraction")

    document = document_extractor.extract(SAMPLE_FILE)

    assert document["text"].strip(), "Document extraction failed."

    print("PASSED")
    print("File:", document["file_name"])
    print("Characters:", document["character_count"])

    # Step 2: Chunk document
    print("\nSTEP 2: Text Chunking")

    chunks = text_chunker.chunk_text(document["text"])

    assert chunks, "Chunking failed."

    print("PASSED")
    print("Total chunks:", len(chunks))

    # Step 3: Generate embeddings
    print("\nSTEP 3: Gemini Embeddings")

    chunk_texts = [chunk["text"] for chunk in chunks]

    embeddings = gemini_embeddings.embed_documents(
        chunk_texts,
        title=document["file_name"]
    )

    assert len(embeddings) == len(chunks)

    print("PASSED")
    print("Embeddings generated:", len(embeddings))

    # Step 4: Store in ChromaDB
    print("\nSTEP 4: ChromaDB Storage")

    chroma_store.delete_document(DOCUMENT_ID)

    chroma_store.add_chunks(
        document_id=DOCUMENT_ID,
        chunks=chunks,
        embeddings=embeddings
    )

    stored_count = len(
        chroma_store.search(
            query_embedding=gemini_embeddings.embed_query(
                "What is the employee salary?"
            ),
            n_results=len(chunks),
            document_id=DOCUMENT_ID
        )
    )

    assert stored_count == len(chunks)

    print("PASSED")
    print("Stored chunks:", stored_count)

    # Step 5: RAG retrieval and answer generation
    print("\nSTEP 5: RAG Answer Generation")

    result = rag_answer_service.answer_question(
        question="What is the employee monthly salary?",
        document_id=DOCUMENT_ID,
        top_k=3
    )

    print(json.dumps(result, indent=2, ensure_ascii=False))

    assert result["status"] == "answered"
    assert "45,000" in result["answer"]
    assert result["cited_sources"]

    print("\nPASSED")

    # Step 6: Insufficient evidence test
    print("\nSTEP 6: Insufficient Evidence Handling")

    result = rag_answer_service.answer_question(
        question="What is the employee passport number?",
        document_id=DOCUMENT_ID,
        top_k=3
    )

    assert result["status"] == "insufficient_evidence"
    assert result["cited_sources"] == []

    print("PASSED")
    print("Answer:", result["answer"])

    print("\n========== PIPELINE TEST SUMMARY ==========")
    print("All six pipeline steps passed successfully.")
    print("END-TO-END RAG TEST: PASSED")


if __name__ == "__main__":
    run_pipeline_test()