from pathlib import Path
from tempfile import TemporaryDirectory

from app.rag.extractors.document_extractor import document_extractor


def expect_error(test_name, file_path, expected_error):

    try:
        document_extractor.extract(str(file_path))

    except expected_error as error:
        print(f"PASS: {test_name}")
        print("      Error:", str(error))
        return

    except Exception as error:
        raise AssertionError(
            f"{test_name}: Unexpected error type: "
            f"{type(error).__name__}: {error}"
        )

    raise AssertionError(
        f"{test_name}: Expected an error, but extraction succeeded."
    )


def run_tests():

    print("\nDOCUMENT EXTRACTION ERROR HANDLING TEST")
    print("=" * 50)

    with TemporaryDirectory() as temp_dir:

        temp = Path(temp_dir)

        # TEST 1: Missing document
        missing_file = temp / "missing.pdf"

        expect_error(
            "Missing document detection",
            missing_file,
            FileNotFoundError
        )

        # TEST 2: Unsupported file format
        unsupported_file = temp / "sample.csv"
        unsupported_file.write_text(
            "name,salary\nRahul,45000",
            encoding="utf-8"
        )

        expect_error(
            "Unsupported file format detection",
            unsupported_file,
            ValueError
        )

        # TEST 3: Empty TXT document
        empty_file = temp / "empty.txt"
        empty_file.write_text("", encoding="utf-8")

        expect_error(
            "Empty TXT document detection",
            empty_file,
            ValueError
        )

        # TEST 4: Corrupted PDF
        corrupted_pdf = temp / "corrupted.pdf"
        corrupted_pdf.write_bytes(
            b"This is not a valid PDF document."
        )

        expect_error(
            "Corrupted PDF detection",
            corrupted_pdf,
            Exception
        )

        # TEST 5: Corrupted DOCX
        corrupted_docx = temp / "corrupted.docx"
        corrupted_docx.write_bytes(
            b"This is not a valid DOCX document."
        )

        expect_error(
            "Corrupted DOCX detection",
            corrupted_docx,
            Exception
        )

    print("\n" + "=" * 50)
    print("ALL ERROR HANDLING TESTS PASSED")
    print("=" * 50)


if __name__ == "__main__":
    run_tests()