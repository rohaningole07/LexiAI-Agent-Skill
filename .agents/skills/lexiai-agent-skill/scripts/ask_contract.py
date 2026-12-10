import argparse
import re

from extract_document import extract_document


STOP_WORDS = {
    "what", "when", "where", "which", "who", "whom",
    "does", "did", "will", "would", "could", "should",
    "how", "many", "much", "the", "and", "for", "are",
    "was", "were", "has", "have", "had", "can", "this",
    "that", "with", "from", "about", "tell", "employee",
    "contract", "agreement"
}

SYNONYMS = {
    "salary": ["salary", "compensation", "wages", "pay"],
    "hours": ["hours", "working", "work"],
    "termination": ["termination", "terminate", "resign"],
    "notice": ["notice", "days"],
    "position": ["position", "role", "designation", "developer"],
    "confidentiality": ["confidentiality", "confidential", "secrets"],
}


def clean_text(text):
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"(?m)^#{1,6}\s*", "", text)
    return re.sub(r"\s+", " ", text).strip()


def get_question_keywords(question):
    words = set(re.findall(r"\b[a-zA-Z]{3,}\b", question.lower()))
    words -= STOP_WORDS

    expanded_words = set(words)

    for key, synonyms in SYNONYMS.items():
        if key in words:
            expanded_words.update(synonyms)

    return expanded_words


def answer_question(contract_text, question):
    sentences = re.split(r"(?<=[.!?])\s+", contract_text)

    keywords = get_question_keywords(question)

    results = []

    for sentence in sentences:
        sentence = sentence.strip()

        if not sentence:
            continue

        sentence_words = set(
            re.findall(r"\b[a-zA-Z]{3,}\b", sentence.lower())
        )

        matched_words = keywords.intersection(sentence_words)

        if len(matched_words) >= 2:
            score = len(matched_words)
            results.append((score, sentence))

    results.sort(key=lambda item: item[0], reverse=True)

    if not results:
        return "No sufficiently relevant information found in the contract."

    return "\n".join(sentence for _, sentence in results[:3])


def main():
    parser = argparse.ArgumentParser(
        description="LexiAI Contract Question Answering Engine"
    )

    parser.add_argument("file", help="Path to the contract file")
    parser.add_argument("question", help="Question about the contract")

    args = parser.parse_args()

    try:
        contract_text = extract_document(args.file)
        contract_text = clean_text(contract_text)

        answer = answer_question(contract_text, args.question)

        print("\n========== LEXIAI CONTRACT Q&A ==========")
        print(f"\nQuestion: {args.question}")
        print("\nAnswer:")
        print(answer)

        print("\n=========================================")
        print("Disclaimer: Answers use rule-based keyword matching.")
        print("Verify all information against the original contract.")

    except Exception as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()