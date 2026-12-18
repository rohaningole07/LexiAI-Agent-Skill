from unittest.mock import patch

from app.rag.answering.rag_answer_service import (
    rag_answer_service
)


def test_empty_question():
    try:
        rag_answer_service.answer_question("")
        raise AssertionError("Empty question was accepted.")
    except ValueError:
        print("PASS: Empty question rejected.")


def test_invalid_top_k():
    for value in [0, -1, -5]:
        try:
            rag_answer_service.answer_question(
                question="What is the salary?",
                top_k=value
            )
            raise AssertionError(
                f"Invalid top_k accepted: {value}"
            )
        except ValueError:
            pass

    print("PASS: Invalid top_k values rejected.")


def test_missing_document_evidence():

    with patch(
        "app.rag.answering.rag_answer_service."
        "retrieval_service.retrieve",
        return_value=[]
    ):

        result = rag_answer_service.answer_question(
            question="What is the employee passport number?",
            document_id="missing_document"
        )

    assert result["status"] == "insufficient_evidence"
    assert result["sources"] == []
    assert result["cited_sources"] == []

    print("PASS: Missing evidence handled correctly.")


def test_invalid_json():

    with patch(
        "app.rag.answering.rag_answer_service."
        "retrieval_service.retrieve",
        return_value=[
            {
                "chunk_id": 1,
                "text": "Monthly salary is INR 45,000.",
                "metadata": {},
                "distance": 0.2
            }
        ]
    ), patch(
        "app.rag.answering.rag_answer_service."
        "gemini_service.generate_text",
        return_value="This is not valid JSON."
    ):

        try:
            rag_answer_service.answer_question(
                question="What is the monthly salary?"
            )
            raise AssertionError(
                "Invalid JSON was accepted."
            )
        except ValueError:
            pass

    print("PASS: Invalid Gemini JSON rejected.")


def test_invalid_citation():

    with patch(
        "app.rag.answering.rag_answer_service."
        "retrieval_service.retrieve",
        return_value=[
            {
                "chunk_id": 1,
                "text": "Monthly salary is INR 45,000.",
                "metadata": {},
                "distance": 0.2
            }
        ]
    ), patch(
        "app.rag.answering.rag_answer_service."
        "gemini_service.generate_text",
        return_value=(
            '{"answerable": true, '
            '"answer": "The salary is INR 45,000.", '
            '"cited_sources": ["S99"]}'
        )
    ):

        try:
            rag_answer_service.answer_question(
                question="What is the monthly salary?"
            )
            raise AssertionError(
                "Invalid citation was accepted."
            )
        except ValueError:
            pass

    print("PASS: Invalid source citations rejected.")


def test_answer_without_citation():

    with patch(
        "app.rag.answering.rag_answer_service."
        "retrieval_service.retrieve",
        return_value=[
            {
                "chunk_id": 1,
                "text": "Monthly salary is INR 45,000.",
                "metadata": {},
                "distance": 0.2
            }
        ]
    ), patch(
        "app.rag.answering.rag_answer_service."
        "gemini_service.generate_text",
        return_value=(
            '{"answerable": true, '
            '"answer": "The salary is INR 45,000.", '
            '"cited_sources": []}'
        )
    ):

        try:
            rag_answer_service.answer_question(
                question="What is the monthly salary?"
            )
            raise AssertionError(
                "Answer without citation was accepted."
            )
        except ValueError:
            pass

    print("PASS: Answer without citation rejected.")


def test_insufficient_answer_with_citation():

    with patch(
        "app.rag.answering.rag_answer_service."
        "retrieval_service.retrieve",
        return_value=[
            {
                "chunk_id": 1,
                "text": "Monthly salary is INR 45,000.",
                "metadata": {},
                "distance": 0.2
            }
        ]
    ), patch(
        "app.rag.answering.rag_answer_service."
        "gemini_service.generate_text",
        return_value=(
            '{"answerable": false, '
            '"answer": "The available evidence is insufficient.", '
            '"cited_sources": ["S1"]}'
        )
    ):

        try:
            rag_answer_service.answer_question(
                question="What is the passport number?"
            )
            raise AssertionError(
                "Insufficient answer with citation was accepted."
            )
        except ValueError:
            pass

    print("PASS: Citations on insufficient answers rejected.")


def test_valid_answer():

    with patch(
        "app.rag.answering.rag_answer_service."
        "retrieval_service.retrieve",
        return_value=[
            {
                "chunk_id": 1,
                "text": "Monthly salary is INR 45,000.",
                "metadata": {},
                "distance": 0.2
            }
        ]
    ), patch(
        "app.rag.answering.rag_answer_service."
        "gemini_service.generate_text",
        return_value=(
            '{"answerable": true, '
            '"answer": "The monthly salary is INR 45,000.", '
            '"cited_sources": ["S1"]}'
        )
    ):

        result = rag_answer_service.answer_question(
            question="What is the monthly salary?"
        )

    assert result["status"] == "answered"
    assert result["cited_sources"] == ["S1"]
    assert len(result["sources"]) == 1

    print("PASS: Valid evidence-based answer accepted.")


def run_tests():

    print("\n========== RAG ANSWER RELIABILITY TESTS ==========\n")

    tests = [
        test_empty_question,
        test_invalid_top_k,
        test_missing_document_evidence,
        test_invalid_json,
        test_invalid_citation,
        test_answer_without_citation,
        test_insufficient_answer_with_citation,
        test_valid_answer
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except Exception as error:
            failed += 1
            print(f"FAIL: {test.__name__}: {error}")

    print("\n========== TEST SUMMARY ==========")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")

    if failed:
        raise AssertionError(
            "Some RAG answer reliability tests failed."
        )

    print("\nALL RAG ANSWER RELIABILITY TESTS PASSED.")


if __name__ == "__main__":
    run_tests()