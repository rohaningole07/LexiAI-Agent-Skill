# LexiAI-Agent-Skill

AI-powered legal contract intelligence agent skill for Claude Code, Codex and Cursor, featuring contract analysis, risk detection, summarization and legal research.

## 🚀 Project Overview

LexiAI Agent Skill is a Python-based legal document analysis toolkit packaged with an agent skill instruction file (`SKILL.md`).

It provides utilities for extracting and analyzing contract information through automated document processing and rule-based techniques.

The project is designed as a foundation for integrating legal document intelligence into AI agent environments such as Claude Code, Codex, and Cursor.

## ✨ Features

- **Document Extraction:** Extract text from PDF, DOCX, and TXT files.
- **Risk Detection:** Identify potentially concerning contract clauses.
- **Contract Summarization:** Extract important sections and contractual information.
- **Contract Comparison:** Compare two contracts and identify modified, added, or missing sections.
- **Contract Q&A:** Retrieve relevant contract information using keyword matching.
- **JSON Output:** Generate structured JSON responses.
- **Automated Testing:** Validate project functionality using Python unit tests.

## 🛠️ Technology Stack

| Technology          | Purpose                              |
| ------------------- | ------------------------------------ |
| Python 3.13         | Core development                     |
| PyMuPDF             | PDF text extraction                  |
| python-docx         | DOCX processing                      |
| ReportLab           | PDF generation for sample documents  |
| Regular Expressions | Clause detection and text processing |
| JSON                | Structured output                    |
| unittest            | Automated testing                    |

## 📁 Project Structure

```text
LexiAI-Agent-Skill/
│
├── scripts/
│   ├── extract_document.py
│   ├── analyze_risks.py
│   ├── summarize_contract.py
│   ├── compare_contracts.py
│   ├── ask_contract.py
│   └── format_output.py
│
├── references/
│
├── examples/
│   ├── employment_agreement.txt
│   ├── employment_agreement_v2.txt
│   ├── employment_agreement.pdf
│   └── employment_agreement.docx
│
├── tests/
│   └── test_contract_tools.py
│
├── SKILL.md
├── README.md
├── requirements.txt
└── .gitignore
```

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate into the project

```bash
cd LexiAI-Agent-Skill
```

### 3. Create a virtual environment

```bash
py -3.13 -m venv .venv
```

### 4. Activate the environment

Windows:

```cmd
.venv\Scripts\activate
```

### 5. Install dependencies

```bash
python -m pip install -r requirements.txt
```

## 💻 Usage

### 1. Extract a Contract

```bash
python scripts/extract_document.py examples/employment_agreement.pdf
```

### 2. Analyze Contract Risks

```bash
python scripts/analyze_risks.py examples/employment_agreement.txt
```

### 3. Summarize a Contract

```bash
python scripts/summarize_contract.py examples/employment_agreement.txt
```

### 4. Compare Two Contracts

```bash
python scripts/compare_contracts.py examples/employment_agreement.txt examples/employment_agreement_v2.txt
```

### 5. Ask Questions About a Contract

```bash
python scripts/ask_contract.py examples/employment_agreement.txt "What is the employee monthly salary?"
```

### 6. Generate JSON Output

```bash
python scripts/format_output.py
```

This generates:

```text
contract_analysis_output.json
```

## 🧪 Automated Testing

Run the complete test suite:

```bash
python -m unittest discover -s tests -v
```

The tests cover:

1. Document extraction
2. Risk analysis
3. Contract summarization
4. Contract comparison
5. Contract question answering
6. JSON output formatting

## 🔍 Current Implementation

The current version uses:

- Rule-based pattern matching for risk detection.
- Section extraction for contract summarization.
- Text similarity for contract comparison.
- Keyword matching for contract question answering.
- Structured JSON formatting for outputs.

The current implementation does not yet include an LLM-powered analysis pipeline, vector database, or production RAG system.

## 🔮 Future Enhancements

- Gemini API integration.
- Retrieval-Augmented Generation (RAG).
- ChromaDB vector database integration.
- Semantic contract search.
- AI-powered legal question answering.
- Evidence-backed risk analysis.
- Advanced clause comparison.
- Integration with additional AI agent platforms.

## ⚠️ Disclaimer

LexiAI is an experimental legal document analysis project.

Its automated outputs are intended for informational and educational purposes only. Risk findings are heuristic indicators, not legal conclusions. They do not establish whether a clause is valid, enforceable, or unlawful.

Always review the original contract and consult a qualified legal professional before making legal decisions.

## 👨‍💻 Author

**Rohan Ingole**

Computer Science Engineering Student

GitHub: [rohaningole07](https://github.com/rohaningole07)
