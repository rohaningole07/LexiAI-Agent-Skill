from app.rag.retrieval.retrieval_service import retrieval_service


def test_empty_question():
    try:
        retrieval_service.retrieve("")
        raise AssertionError("Empty question was accepted.")
    except ValueError:
        print("PASS: Empty question rejected.")


def test_whitespace_question():
    try:
        retrieval_service.retrieve("    ")
        raise AssertionError("Whitespace question was accepted.")
    except ValueError:
        print("PASS: Whitespace-only question rejected.")


def test_invalid_top_k():
    invalid_values = [0, -1, -5]

    for value in invalid_values:
        try:
            retrieval_service.retrieve(
                question="What is the salary?",
                top_k=value
            )
            raise AssertionError(
                f"Invalid top_k accepted: {value}"
            )
        except ValueError:
            pass

    print("PASS: Invalid top_k values rejected.")


def test_nonexistent_document():
    results = retrieval_service.retrieve(
        question="What is the employee salary?",
        document_id="nonexistent_document_reliability_test",
        top_k=3
    )

    assert results == [], (
        "Expected no results for a nonexistent document."
    )

    print("PASS: Nonexistent document returns no results.")


def test_question_whitespace_normalization():
    results = retrieval_service.retrieve(
        question="   What is the employee monthly salary?   ",
        document_id="employment_agreement_pipeline_test",
        top_k=3
    )

    assert isinstance(results, list)

    if results:
        assert all(
            isinstance(item["text"], str)
            for item in results
        )

    print("PASS: Question whitespace is handled correctly.")


def run_tests():

    print("\n========== RETRIEVAL RELIABILITY TESTS ==========\n")

    tests = [
        test_empty_question,
        test_whitespace_question,
        test_invalid_top_k,
        test_nonexistent_document,
        test_question_whitespace_normalization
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
            "Some retrieval reliability tests failed."
        )

    print("\nALL RETRIEVAL RELIABILITY TESTS PASSED.")


if __name__ == "__main__":
    run_tests()