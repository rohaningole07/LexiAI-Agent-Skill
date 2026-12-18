import json

from app.rag.answering.rag_answer_service import rag_answer_service
from app.rag.extractors.document_extractor import document_extractor
from app.rag.chunking.text_chunker import text_chunker
from app.rag.embeddings.gemini_embeddings import gemini_embeddings
from app.rag.vectorstore.chroma_store import chroma_store


TEST_DOCUMENTS = [
    {
        "file": "examples/employment_agreement.docx",
        "document_id": "docx_pipeline_test"
    },
    {
        "file": "examples/employment_agreement.txt",
        "document_id": "txt_pipeline_test"
    }
]


def test_document_pipeline(file_path, document_id):

    print("\n" + "=" * 50)
    print("TESTING:", file_path)
    print("=" * 50)

    try:
        # STEP 1: Document Extraction
        print("\nSTEP 1: Document Extraction")

        document = document_extractor.extract(file_path)

        assert document["text"].strip()
        assert document["character_count"] > 0

        print("PASSED")
        print("File:", document["file_name"])
        print("Format:", document["file_type"])
        print("Characters:", document["character_count"])

        # STEP 2: Text Chunking
        print("\nSTEP 2: Text Chunking")

        chunks = text_chunker.chunk_text(document["text"])

        assert chunks

        print("PASSED")
        print("Total chunks:", len(chunks))

        # STEP 3: Gemini Embeddings
        print("\nSTEP 3: Gemini Embeddings")

        chunk_texts = [
            chunk["text"] for chunk in chunks
        ]

        embeddings = gemini_embeddings.embed_documents(
            chunk_texts,
            title=document["file_name"]
        )

        assert len(embeddings) == len(chunks)

        print("PASSED")
        print("Embeddings generated:", len(embeddings))

        # STEP 4: ChromaDB Storage
        print("\nSTEP 4: ChromaDB Storage")

        chroma_store.add_chunks(
            document_id=document_id,
            chunks=chunks,
            embeddings=embeddings
        )

        query_embedding = gemini_embeddings.embed_query(
            "What is the employee monthly salary?"
        )

        stored_chunks = chroma_store.search(
            query_embedding=query_embedding,
            n_results=len(chunks),
            document_id=document_id
        )

        assert len(stored_chunks) == len(chunks)

        print("PASSED")
        print("Stored chunks:", len(stored_chunks))

        # STEP 5: RAG Answer Generation
        print("\nSTEP 5: RAG Answer Generation")

        result = rag_answer_service.answer_question(
            question="What is the employee monthly salary?",
            document_id=document_id,
            top_k=3
        )

        print(json.dumps(
            result,
            indent=2,
            ensure_ascii=False
        ))

        assert result["status"] == "answered"
        assert "45,000" in result["answer"]
        assert result["cited_sources"]

        print("PASSED")

        # STEP 6: Insufficient Evidence
        print("\nSTEP 6: Insufficient Evidence Handling")

        result = rag_answer_service.answer_question(
            question="What is the employee passport number?",
            document_id=document_id,
            top_k=3
        )

        assert result["status"] == "insufficient_evidence"
        assert result["cited_sources"] == []

        print("PASSED")
        print("Answer:", result["answer"])

        print("\nPIPELINE RESULT: PASSED")

    finally:
        chroma_store.delete_document(document_id)
        print("Test document cleaned up.")


def run_tests():

    print("\n========== DOCX AND TXT RAG PIPELINE TEST ==========")

    for test_document in TEST_DOCUMENTS:

        test_document_pipeline(
            test_document["file"],
            test_document["document_id"]
        )

    print("\n" + "=" * 50)
    print("ALL DOCX AND TXT PIPELINE TESTS PASSED")
    print("=" * 50)


if __name__ == "__main__":
    run_tests()