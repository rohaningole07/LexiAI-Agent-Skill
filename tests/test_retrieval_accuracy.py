from app.rag.retrieval.retrieval_service import retrieval_service


DOCUMENT_ID = "employment_agreement_test_001"

TEST_CASES = [
    {
        "question": "What is the employee monthly salary?",
        "expected": "INR 45,000",
        "section": "Compensation"
    },
    {
        "question": "What is the employee's job designation?",
        "expected": "Software Developer",
        "section": "Employment Position"
    },
    {
        "question": "What are the employee's working hours?",
        "expected": "9 hours per day",
        "section": "Working Hours"
    },
    {
        "question": "How many days of notice must the employee provide before resigning?",
        "expected": "180 days",
        "section": "Termination"
    },
    {
        "question": "What does the employee liability clause say?",
        "expected": "financial losses",
        "section": "Liability"
    },
    {
        "question": "Who is the employer?",
        "expected": "ABC Technologies Private Limited",
        "section": "Parties"
    }
]


def run_retrieval_tests():

    passed = 0
    failed = 0

    print("\n========== LEXIAI RAG RETRIEVAL TESTS ==========\n")

    for index, test in enumerate(TEST_CASES, start=1):

        print(f"Test {index}: {test['question']}")

        try:
            results = retrieval_service.retrieve(
                question=test["question"],
                document_id=DOCUMENT_ID,
                top_k=1
            )

            retrieved_text = " ".join(
                result["text"] for result in results
            )

            if test["expected"].lower() in retrieved_text.lower():

                print("Result: PASSED")
                print(f"Expected information: {test['expected']}")

                passed += 1

            else:

                print("Result: FAILED")
                print(f"Expected information: {test['expected']}")
                print("Retrieved text did not contain expected information.")

                failed += 1

            if results:
                print(f"Retrieved chunk: {results[0]['chunk_id']}")
                print(f"Distance: {results[0]['distance']:.4f}")

        except Exception as error:

            print(f"Result: ERROR - {error}")
            failed += 1

        print("-" * 55)

    total = passed + failed

    print("\n========== TEST SUMMARY ==========")
    print(f"Total tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")

    accuracy = (passed / total) * 100 if total else 0

    print(f"Retrieval accuracy: {accuracy:.2f}%")

    if failed == 0:
        print("\nALL RETRIEVAL TESTS PASSED!")
    else:
        print("\nSOME RETRIEVAL TESTS FAILED.")

    return failed == 0


if __name__ == "__main__":
    success = run_retrieval_tests()

    if not success:
        raise SystemExit(1)