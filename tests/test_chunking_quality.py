from app.rag.chunking.text_chunker import TextChunker


def test_chunk_size():
    """Check that chunks do not exceed the configured size."""

    chunker = TextChunker(chunk_size=300, chunk_overlap=50)

    text = (
        "1. EMPLOYMENT DETAILS\n"
        + ("The employee shall perform assigned duties. " * 40)
        + "\n\n2. COMPENSATION\n"
        + ("The employer shall pay the agreed salary. " * 20)
    )

    chunks = chunker.chunk_text(text)

    for chunk in chunks:
        assert len(chunk["text"]) <= 300, (
            f"Chunk {chunk['chunk_id']} exceeds the limit: "
            f"{len(chunk['text'])} characters"
        )

    print("PASS: All chunks respect the maximum size.")


def test_heading_preservation():
    """Check that contract headings remain in the chunks."""

    chunker = TextChunker(chunk_size=1000, chunk_overlap=100)

    text = (
        "1. EMPLOYMENT DETAILS\n"
        "Employee name: Rahul Sharma.\n\n"
        "2. COMPENSATION\n"
        "Monthly salary: INR 45,000.\n\n"
        "3. TERMINATION\n"
        "Notice period: 30 days."
    )

    chunks = chunker.chunk_text(text)

    combined_text = "\n".join(
        chunk["text"] for chunk in chunks
    )

    expected_headings = [
        "1. EMPLOYMENT DETAILS",
        "2. COMPENSATION",
        "3. TERMINATION"
    ]

    for heading in expected_headings:
        assert heading in combined_text, (
            f"Missing heading: {heading}"
        )

    print("PASS: All contract headings are preserved.")


def test_overlap():
    """Check that useful previous section context is reused."""

    chunker = TextChunker(chunk_size=180, chunk_overlap=100)

    text = (
        "1. EMPLOYMENT DETAILS\n"
        "Employee name Rahul Sharma and designation Software Developer.\n\n"
        "2. COMPENSATION\n"
        "Monthly salary is INR 45,000 and payment is made monthly.\n\n"
        "3. WORKING HOURS\n"
        "The employee works nine hours per day from Monday to Friday.\n\n"
        "4. TERMINATION\n"
        "The employee must provide thirty days notice before resignation."
    )

    chunks = chunker.chunk_text(text)

    assert len(chunks) > 1, "Expected multiple chunks."

    overlap_found = False

    for index in range(1, len(chunks)):
        previous_text = chunks[index - 1]["text"]
        current_text = chunks[index]["text"]

        if any(
            line.strip() in current_text
            for line in previous_text.splitlines()
            if line.strip().startswith(("1.", "2.", "3.", "4."))
        ):
            overlap_found = True
            break

    assert overlap_found, "Expected at least one reused heading."

    print("PASS: Previous section context is reused.")


def test_content_preservation():
    """Check that unique contract facts are not lost."""

    chunker = TextChunker(chunk_size=250, chunk_overlap=50)

    facts = [
        "Employee name is Rahul Sharma.",
        "Monthly salary is INR 45,000.",
        "Working hours are nine hours per day.",
        "Resignation notice period is 180 days.",
        "Employer name is ABC Technologies Private Limited."
    ]

    text = "\n\n".join(
        f"{index + 1}. {fact.upper()}\n{fact}"
        for index, fact in enumerate(facts)
    )

    chunks = chunker.chunk_text(text)

    combined_text = "\n".join(
        chunk["text"] for chunk in chunks
    )

    for fact in facts:
        assert fact in combined_text, (
            f"Content was lost: {fact}"
        )

    print("PASS: All unique contract facts are preserved.")


def test_long_section():
    """Check that long sections are split into smaller chunks."""

    chunker = TextChunker(chunk_size=300, chunk_overlap=50)

    text = (
        "5. CONFIDENTIALITY\n"
        + (
            "The employee must protect all confidential "
            "company information and business records. "
        ) * 40
    )

    chunks = chunker.chunk_text(text)

    assert len(chunks) > 1, (
        "Long section should produce multiple chunks."
    )

    for chunk in chunks:
        assert len(chunk["text"]) <= 300, (
            f"Long chunk exceeds limit: {len(chunk['text'])}"
        )

    print("PASS: Long sections are split within the size limit.")


def run_tests():

    print("\n========== CHUNKING QUALITY TESTS ==========\n")

    tests = [
        test_chunk_size,
        test_heading_preservation,
        test_overlap,
        test_content_preservation,
        test_long_section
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
        raise AssertionError("Some chunking quality tests failed.")

    print("\nALL CHUNKING QUALITY TESTS PASSED.")


if __name__ == "__main__":
    run_tests()