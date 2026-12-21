from pathlib import Path
from uuid import uuid4

from app.rag.extractors.document_extractor import document_extractor
from app.rag.chunking.text_chunker import text_chunker
from app.rag.embeddings.gemini_embeddings import gemini_embeddings
from app.rag.vectorstore.chroma_store import chroma_store


def ingest_document(file_path: str) -> dict:
    """
    Extract, chunk, embed and store a contract document.
    """

    path = Path(file_path)

    # Step 1: Extract document text.
    extracted = document_extractor.extract(str(path))

    contract_text = extracted["text"]

    # Step 2: Split text into manageable chunks.
    chunks = text_chunker.chunk_text(
        text=contract_text,
        metadata={
            "file_name": extracted["file_name"],
            "file_type": extracted["file_type"]
        }
    )

    if not chunks:
        raise ValueError("No chunks were generated.")

    # Step 3: Generate a unique document ID.
    document_id = str(uuid4())

    # Step 4: Generate embeddings.
    chunk_texts = [
        chunk["text"] for chunk in chunks
    ]

    embeddings = gemini_embeddings.embed_documents(
        texts=chunk_texts,
        title=extracted["file_name"]
    )

    # Step 5: Store chunks and embeddings in ChromaDB.
    stored_count = chroma_store.add_chunks(
        document_id=document_id,
        chunks=chunks,
        embeddings=embeddings
    )

    return {
        "document_id": document_id,
        "file_name": extracted["file_name"],
        "file_type": extracted["file_type"],
        "page_count": extracted["page_count"],
        "character_count": extracted["character_count"],
        "chunk_count": stored_count,
        "status": "success"
    }