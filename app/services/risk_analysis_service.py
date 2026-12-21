from app.risk_analysis.risk_analyzer import analyze_contract_risks
from app.risk_analysis.risk_classifier import validate_risk_severities
from app.risk_analysis.evidence_validator import validate_risk_evidence
from app.schemas.risk_analysis import RiskAnalysis
from app.rag.extractors.document_extractor import document_extractor
from app.rag.chunking.text_chunker import text_chunker


def analyze_contract(
    contract_text: str,
    contract_name: str = "Unknown Contract"
) -> RiskAnalysis:
    """Analyze a complete contract using Gemini."""

    if not contract_text or not contract_text.strip():
        raise ValueError("Contract text cannot be empty.")

    analysis = analyze_contract_risks(
        contract_text=contract_text,
        contract_name=contract_name
    )

    analysis.findings = validate_risk_severities(
        analysis.findings
    )

    analysis = validate_risk_evidence(
        analysis=analysis,
        contract_text=contract_text
    )

    for finding in analysis.findings:
        finding.legal_conclusion = False

    return analysis


def analyze_document_risks(file_path: str) -> RiskAnalysis:
    """
    Extract and analyze a contract in manageable chunks.
    Supports PDF, DOCX and TXT files.
    """

    # Step 1: Extract the complete document.
    extracted = document_extractor.extract(file_path)

    contract_text = extracted["text"]
    contract_name = extracted["file_name"]

    # Step 2: Divide the contract into chunks.
    chunks = text_chunker.chunk_text(contract_text)

    all_findings = []
    all_missing_information = []
    assessments = []

    # Step 3: Analyze each chunk using Gemini.
    for index, chunk in enumerate(chunks):

        print(
            f"Analyzing chunk {index + 1}/{len(chunks)}..."
        )

        analysis = analyze_contract_risks(
            contract_text=chunk["text"],
            contract_name=contract_name
        )

        all_findings.extend(analysis.findings)

        all_missing_information.extend(
            analysis.missing_information
        )

        assessments.append(
            analysis.overall_assessment
        )

    # Step 4: Remove duplicate findings.
    unique_findings = []
    seen_findings = set()

    for finding in all_findings:

        key = (
            finding.category.lower().strip(),
            " ".join(finding.evidence_quote.lower().split())
        )

        if key not in seen_findings:
            seen_findings.add(key)
            unique_findings.append(finding)

    # Step 5: Remove duplicate missing information.
    unique_missing_information = list(
        dict.fromkeys(all_missing_information)
    )

    # Step 6: Build the combined report.
    result = RiskAnalysis(
        contract_name=contract_name,
        overall_assessment=" ".join(
            dict.fromkeys(assessments)
        ),
        findings=unique_findings,
        missing_information=unique_missing_information
    )

    # Step 7: Validate severity and evidence.
    result.findings = validate_risk_severities(
        result.findings
    )

    result = validate_risk_evidence(
        analysis=result,
        contract_text=contract_text
    )

    # Step 8: Prevent legal conclusions.
    for finding in result.findings:
        finding.legal_conclusion = False

    return result