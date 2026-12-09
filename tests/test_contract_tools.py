import subprocess
import sys
import unittest
from pathlib import Path


# Get the main project directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

PYTHON = sys.executable


def run_script(script, *args):
    """Run a project script and capture its output."""

    result = subprocess.run(
        [PYTHON, str(PROJECT_ROOT / "scripts" / script), *args],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True
    )

    return result


class TestContractTools(unittest.TestCase):

    def test_document_extraction(self):
        result = run_script(
            "extract_document.py",
            "examples/employment_agreement.txt"
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("EMPLOYMENT AGREEMENT", result.stdout)

    def test_risk_analysis(self):
        result = run_script(
            "analyze_risks.py",
            "examples/employment_agreement.txt"
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("Salary Withholding", result.stdout)
        self.assertIn("Non-Compete Restriction", result.stdout)
        self.assertIn("Unlimited Liability", result.stdout)

    def test_contract_summary(self):
        result = run_script(
            "summarize_contract.py",
            "examples/employment_agreement.txt"
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("INR 45,000", result.stdout)
        self.assertIn("Software Developer", result.stdout)

    def test_contract_comparison(self):
        result = run_script(
            "compare_contracts.py",
            "examples/employment_agreement.txt",
            "examples/employment_agreement_v2.txt"
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("COMPARISON SUMMARY", result.stdout)
        self.assertIn("Modified sections: 6", result.stdout)

    def test_question_answering(self):
        result = run_script(
            "ask_contract.py",
            "examples/employment_agreement.txt",
            "What is the employee monthly salary?"
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("INR 45,000", result.stdout)

    def test_json_output_formatter(self):
        result = run_script("format_output.py")

        self.assertEqual(result.returncode, 0)
        self.assertIn("JSON output saved successfully", result.stdout)
        self.assertTrue(
            (PROJECT_ROOT / "contract_analysis_output.json").exists()
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)