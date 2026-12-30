from datetime import date
from unittest.mock import Mock

from app.legal_research import legal_retrieval_service as retrieval_module


def test_temporal_filtering_and_ranking(monkeypatch):
    service = retrieval_module.LegalRetrievalService()

    # Mock Gemini embeddings.
    mock_embeddings = Mock()
    mock_embeddings.embed_query.return_value = [0.1, 0.2, 0.3]

    # Mock legal vectorstore results.
    mock_vectorstore = Mock()
    mock_vectorstore.count.return_value = 7

    mock_vectorstore.search.return_value = [
        {
            "chunk_id": "valid_inclusive",
            "distance": 0.30,
            "metadata": {
                "temporal_verified": True,
                "valid_from": "2020-01-01",
                "valid_until": "2024-01-01",
                "repeal_date": ""
            }
        },
        {
            "chunk_id": "valid_ongoing",
            "distance": 0.10,
            "metadata": {
                "temporal_verified": True,
                "valid_from": "2023-01-01",
                "valid_until": "",
                "repeal_date": ""
            }
        },
        {
            "chunk_id": "future",
            "distance": 0.05,
            "metadata": {
                "temporal_verified": True,
                "valid_from": "2025-01-01",
                "valid_until": "",
                "repeal_date": ""
            }
        },
        {
            "chunk_id": "expired",
            "distance": 0.15,
            "metadata": {
                "temporal_verified": True,
                "valid_from": "2020-01-01",
                "valid_until": "2023-12-31",
                "repeal_date": ""
            }
        },
        {
            "chunk_id": "repealed",
            "distance": 0.20,
            "metadata": {
                "temporal_verified": True,
                "valid_from": "2020-01-01",
                "valid_until": "",
                "repeal_date": "2024-01-01"
            }
        },
        {
            "chunk_id": "unverified",
            "distance": 0.08,
            "metadata": {
                "temporal_verified": False,
                "valid_from": "2020-01-01",
                "valid_until": "",
                "repeal_date": ""
            }
        },
        {
            "chunk_id": "malformed",
            "distance": 0.25,
            "metadata": {
                "temporal_verified": True,
                "valid_from": "invalid-date",
                "valid_until": "",
                "repeal_date": ""
            }
        }
    ]

    monkeypatch.setattr(
        retrieval_module,
        "gemini_embeddings",
        mock_embeddings
    )

    monkeypatch.setattr(
        retrieval_module,
        "legal_vector_store",
        mock_vectorstore
    )

    results = service.retrieve(
        question="What are the legal obligations?",
        country="USA",
        applicable_date=date(2024, 1, 1),
        top_k=5
    )

    result_ids = [
        result["chunk_id"]
        for result in results
    ]

    # Only valid versions should remain.
    assert set(result_ids) == {
        "valid_inclusive",
        "valid_ongoing"
    }

    # Results must be sorted by ascending distance.
    assert result_ids == [
        "valid_ongoing",
        "valid_inclusive"
    ]

    # Verify embedding generation.
    mock_embeddings.embed_query.assert_called_once_with(
        "What are the legal obligations?"
    )

    # Verify candidate retrieval.
    mock_vectorstore.search.assert_called_once()

    search_args = mock_vectorstore.search.call_args.kwargs

    assert search_args["n_results"] == 7
    assert search_args["filters"] == {"country": "USA"}

    print("PASS: Historical version filtering")
    print("PASS: Inclusive valid_until boundary")
    print("PASS: Future versions excluded")
    print("PASS: Expired versions excluded")
    print("PASS: Repealed provisions excluded")
    print("PASS: Unverified versions excluded")
    print("PASS: Malformed dates excluded")
    print("PASS: Relevance ranking preserved")


def test_top_k_limit(monkeypatch):
    service = retrieval_module.LegalRetrievalService()

    mock_embeddings = Mock()
    mock_embeddings.embed_query.return_value = [0.1]

    results = [
        {
            "chunk_id": f"chunk_{i}",
            "distance": float(i),
            "metadata": {
                "temporal_verified": True,
                "valid_from": "2020-01-01",
                "valid_until": "",
                "repeal_date": ""
            }
        }
        for i in range(5)
    ]

    mock_vectorstore = Mock()
    mock_vectorstore.count.return_value = 5
    mock_vectorstore.search.return_value = results

    monkeypatch.setattr(
        retrieval_module,
        "gemini_embeddings",
        mock_embeddings
    )

    monkeypatch.setattr(
        retrieval_module,
        "legal_vector_store",
        mock_vectorstore
    )

    output = service.retrieve(
        question="Test question",
        country="USA",
        applicable_date=date(2024, 1, 1),
        top_k=2
    )

    assert len(output) == 2
    assert output[0]["chunk_id"] == "chunk_0"
    assert output[1]["chunk_id"] == "chunk_1"

    print("PASS: top_k result limit")