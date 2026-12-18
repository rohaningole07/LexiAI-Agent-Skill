import json
import re
from typing import Dict, Optional

from app.core.llm import gemini_service
from app.rag.retrieval.retrieval_service import retrieval_service


class RAGAnswerService:
    """
    Generate evidence-based answers using retrieved contract clauses.
    """

    def _parse_json_response(self, response: str) -> Dict:
        """
        Parse Gemini's structured JSON response.
        """

        if not response or not response.strip():
            raise ValueError("Gemini returned an empty response.")

        cleaned = response.strip()

        # Remove Markdown JSON code fences
        cleaned = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            cleaned,
            flags=re.IGNORECASE
        ).strip()

        try:
            result = json.loads(cleaned)

        except json.JSONDecodeError:

            # Try extracting JSON object
            match = re.search(
                r"\{.*\}",
                cleaned,
                re.DOTALL
            )

            if not match:
                raise ValueError(
                    "Gemini did not return valid JSON."
                )

            result = json.loads(match.group())

        if not isinstance(result, dict):
            raise ValueError(
                "Gemini response must be a JSON object."
            )

        return result

    def _extract_headings(self, text: str) -> list:
        """
        Detect Markdown and numbered contract section headings.
        Supports both PDF and DOCX extracted text.
        """

        headings = []

        for line in text.splitlines():

            line = line.strip()

            if not line:
                continue

            # Remove Markdown heading markers
            cleaned_line = re.sub(
                r"^#{1,6}\s*",
                "",
                line
            ).strip()

            # Match numbered contract headings:
            # 1. Parties
            # 3. Compensation
            # 10. Governing Law
            # 2.1 Payment Terms
            numbered_heading = re.match(
                r"^\d+(?:\.\d+)*[.)]?\s+[A-Z][^\n]{1,100}$",
                cleaned_line
            )

            # Match Markdown headings
            markdown_heading = re.match(
                r"^#{1,6}\s+\S.+$",
                line
            )

            if numbered_heading or markdown_heading:

                if cleaned_line not in headings:
                    headings.append(cleaned_line)

        return headings

    def answer_question(
        self,
        question: str,
        document_id: Optional[str] = None,
        top_k: int = 3
    ) -> Dict:

        if not question or not question.strip():
            raise ValueError(
                "Question cannot be empty."
            )

        if top_k <= 0:
            raise ValueError(
                "top_k must be positive."
            )

        # Step 1: Retrieve relevant contract clauses
        retrieved_chunks = retrieval_service.retrieve(
            question=question,
            document_id=document_id,
            top_k=top_k
        )

        if not retrieved_chunks:

            return {
                "question": question,
                "answer": (
                    "I could not find relevant information "
                    "in the available contract."
                ),
                "sources": [],
                "cited_sources": [],
                "status": "insufficient_evidence"
            }

        # Step 2: Prepare contract context and sources
        context_parts = []
        sources = []

        for index, chunk in enumerate(
            retrieved_chunks,
            start=1
        ):

            source_id = f"S{index}"

            text = chunk["text"]

            # Improved section heading detection
            headings = self._extract_headings(text)

            context_parts.append(
                f"[{source_id}]\n{text}"
            )

            sources.append({

                "source_id": source_id,

                "chunk_id": chunk["chunk_id"],

                "sections": headings,

                "evidence": text,

                "distance": chunk["distance"]

            })

        contract_context = "\n\n".join(
            context_parts
        )

        # Step 3: Build structured-answer prompt
        prompt = f"""
You are LexiAI, an evidence-grounded contract
question-answering assistant.

USER QUESTION:
{question}

RETRIEVED CONTRACT EVIDENCE:
{contract_context}

YOUR TASK:

Determine whether the retrieved evidence contains enough
information to answer the user's question.

STRICT RULES:

1. Use ONLY the retrieved contract evidence.
2. Never invent contract terms, amounts, dates, names,
   passport numbers, or obligations.
3. Do not use external legal knowledge.
4. Do not make legal conclusions.
5. If the evidence does not directly answer the question,
   set "answerable" to false.
6. If the evidence only discusses a related topic but does
   not provide the requested information, set "answerable"
   to false.
7. Missing information must not be treated as proof that
   the information does not exist elsewhere.
8. If answerable is true, explain the answer simply and
   cite supporting source labels.
9. Only include source labels that directly support the answer.
10. If answerable is false, explain that the available
    contract evidence is insufficient.
11. Do not make unsupported assumptions.

RETURN ONLY VALID JSON.

Use exactly this structure:

{{
    "answerable": true,
    "answer": "Your evidence-based answer here.",
    "cited_sources": ["S1"]
}}

If the evidence is insufficient, use:

{{
    "answerable": false,
    "answer": "The available contract evidence is insufficient to answer this question.",
    "cited_sources": []
}}
"""

        # Step 4: Generate structured answer using Gemini
        response = gemini_service.generate_text(
            prompt=prompt,
            system_instruction=(
                "You are a strict evidence-grounded contract "
                "question-answering assistant. "
                "Return valid JSON only. "
                "Never fabricate contract information."
            )
        )

        # Step 5: Parse Gemini response
        result = self._parse_json_response(response)

        answerable = result.get("answerable")

        answer = result.get("answer")

        cited_sources = result.get(
            "cited_sources",
            []
        )

        if not isinstance(answerable, bool):
            raise ValueError(
                "Gemini response must contain a boolean "
                "'answerable' field."
            )

        if not isinstance(answer, str) or not answer.strip():
            raise ValueError(
                "Gemini response must contain a valid answer."
            )

        if not isinstance(cited_sources, list):
            raise ValueError(
                "Gemini cited_sources must be a list."
            )

        # Step 6: Validate source citations
        available_source_ids = {
            source["source_id"]
            for source in sources
        }

        valid_citations = all(
            isinstance(source_id, str)
            and source_id in available_source_ids
            for source_id in cited_sources
        )

        if not valid_citations:
            raise ValueError(
                "Gemini returned an invalid source citation."
            )

        if answerable and not cited_sources:
            raise ValueError(
                "An answer marked as answerable must include "
                "at least one supporting source."
            )

        if not answerable and cited_sources:
            raise ValueError(
                "An insufficient-evidence answer must not "
                "contain supporting citations."
            )

        # Step 7: Determine answer status
        status = (
            "answered"
            if answerable
            else "insufficient_evidence"
        )

        # Step 8: Return final result
        return {

            "question": question,

            "answer": answer.strip(),

            "sources": sources,

            "cited_sources": cited_sources,

            "status": status

        }


# Reusable RAG answer service
rag_answer_service = RAGAnswerService()