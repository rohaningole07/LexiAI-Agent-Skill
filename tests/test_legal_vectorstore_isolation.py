from unittest.mock import Mock

from app.legal_research.legal_vectorstore import LegalVectorStore


def test_jurisdiction_and_document_isolation():
    store = LegalVectorStore.__new__(LegalVectorStore)

    store.collection = Mock()

    store.collection.count.return_value = 10

    store.collection.query.return_value = {
        "ids": [["chunk_1"]],
        "documents": [["Legal provision text"]],
        "metadatas": [[{
            "country": "USA",
            "region": "California",
            "document_id": "doc_usa"
        }]],
        "distances": [[0.15]]
    }

    # Test USA + California + document isolation.
    results = store.search(
        query_embedding=[0.1, 0.2],
        n_results=5,
        document_id="doc_usa",
        filters={
            "country": "USA",
            "region": "California"
        }
    )

    assert len(results) == 1

    query_args = store.collection.query.call_args.kwargs

    expected_filter = {
        "$and": [
            {"document_id": "doc_usa"},
            {"country": "USA"},
            {"region": "California"}
        ]
    }

    assert query_args["where"] == expected_filter

    print("PASS: Country filter")
    print("PASS: Region filter")
    print("PASS: Document isolation")
    print("PASS: Combined AND filtering")


def test_country_only_filter():
    store = LegalVectorStore.__new__(LegalVectorStore)
    store.collection = Mock()

    store.collection.count.return_value = 5

    store.collection.query.return_value = {
        "ids": [["india_chunk"]],
        "documents": [["Indian legal provision"]],
        "metadatas": [[{"country": "India"}]],
        "distances": [[0.2]]
    }

    results = store.search(
        query_embedding=[0.1],
        filters={"country": "India"}
    )

    assert len(results) == 1

    query_args = store.collection.query.call_args.kwargs

    assert query_args["where"] == {
        "country": "India"
    }

    print("PASS: India country isolation")


def test_empty_collection():
    store = LegalVectorStore.__new__(LegalVectorStore)
    store.collection = Mock()

    store.collection.count.return_value = 0

    results = store.search(
        query_embedding=[0.1],
        filters={"country": "USA"}
    )

    assert results == []

    store.collection.query.assert_not_called()

    print("PASS: Empty collection handling")