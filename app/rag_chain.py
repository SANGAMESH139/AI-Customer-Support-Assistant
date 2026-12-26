

import os
from functools import lru_cache
from pathlib import Path
import re
from difflib import SequenceMatcher

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from app.retriever import get_retriever

load_dotenv()

FALLBACK = (
    "I'm sorry, I couldn't find this information in our FAQ. "
    "Please contact customer support."
)


@lru_cache(maxsize=4)
def get_llm():
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")

    if not api_key or api_key.lower().startswith("replace_with_"):
        raise ValueError("Gemini API key not found.")

    return ChatGoogleGenerativeAI(
        model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
        google_api_key=api_key
    )


def response_to_text(response):
    content = response.content

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        return "\n".join(
            block["text"]
            for block in content
            if isinstance(block, dict) and block.get("type") == "text"
        )

    return str(content)


def format_history(chat_history):
    lines = []

    for message in chat_history[-8:]:
        role = message.get("role", "user")
        content = message.get("content", "")

        if role in ("user", "assistant") and content:
            lines.append(f"{role.upper()}: {content}")

    return "\n".join(lines)


def normalize_text(text):
    return re.sub(r"[^a-z0-9\s]", " ", text.lower())


@lru_cache(maxsize=256)
def load_faq_pairs():
    faq_path = Path(__file__).resolve().parent.parent / "data" / "company_faq.txt"
    text = faq_path.read_text(encoding="utf-8")
    pairs = []

    question = None
    answer_lines = []

    for line in text.splitlines():
        line = line.strip()
        if line.startswith("Q:"):
            if question and answer_lines:
                pairs.append((question, " ".join(answer_lines).strip()))
            question = line[2:].strip()
            answer_lines = []
        elif line.startswith("A:"):
            answer_lines.append(line[2:].strip())

    if question and answer_lines:
        pairs.append((question, " ".join(answer_lines).strip()))

    return tuple(pairs)


def find_direct_faq_answer(question):
    normalized_question = normalize_text(question)
    question_words = set(normalized_question.split())
    best_answer = None
    best_score = 0.0

    for faq_question, answer in load_faq_pairs():
        normalized_faq = normalize_text(faq_question)
        faq_words = set(normalized_faq.split())
        overlap = len(question_words & faq_words) / max(len(faq_words), 1)
        similarity = SequenceMatcher(
            None,
            normalized_question,
            normalized_faq,
        ).ratio()
        score = max(overlap, similarity)

        if score > best_score:
            best_score = score
            best_answer = answer

    if best_score >= 0.72:
        return best_answer

    return None


def get_rag_response(question, chat_history=None):
    chat_history = chat_history or []
    history_key = tuple(
        (message.get("role", ""), message.get("content", ""))
        for message in chat_history[-8:]
    )
    return _get_cached_rag_response(question.strip(), history_key)


@lru_cache(maxsize=128)
def _get_cached_rag_response(question, history_key):
    chat_history = [
        {"role": role, "content": content}
        for role, content in history_key
    ]

    direct_answer = find_direct_faq_answer(question)
    if direct_answer:
        return direct_answer
    llm = get_llm()

    # STEP 1: Understand follow-up questions
    standalone_question = question

    history_text = format_history(chat_history)

    if history_text:
        rewrite_prompt = f"""
You are a question contextualization assistant.

Read the conversation history and the latest question.

Rewrite the latest question as a standalone question
that can be understood without previous messages.

Rules:
1. Resolve references such as it, they, this and that.
2. Preserve the user's original meaning.
3. Do not answer the question.
4. Do not add information.
5. If it is already a standalone question, return it unchanged.
6. Return only the rewritten question.

Conversation:
{history_text}

Latest question:
{question}

Standalone question:
"""

        rewrite_response = llm.invoke(rewrite_prompt)
        standalone_question = response_to_text(
            rewrite_response
        ).strip()

        print("\nCONTEXTUALIZED QUESTION:")
        print(standalone_question)

    # STEP 2: Retrieve relevant FAQ documents
    retriever = get_retriever()

    retrieved_docs = retriever.invoke(standalone_question)

    print("\n--- RETRIEVED DOCUMENTS ---")

    for i, doc in enumerate(retrieved_docs):
        print(f"\nDocument {i + 1}:")
        print(doc.page_content)
        print("Metadata:", doc.metadata)

    print("\n--- END OF RETRIEVED DOCUMENTS ---")

    if not retrieved_docs:
        return FALLBACK

    # STEP 3: Prepare retrieved context
    context = "\n\n".join(
        f"[Source {i + 1}]\n{doc.page_content}"
        for i, doc in enumerate(retrieved_docs)
    )

    # STEP 4: Generate context-aware answer
    prompt = f"""
You are a helpful company customer support assistant.

Answer the latest customer question using ONLY the
company FAQ information in the context.

Rules:
1. Never invent company policies or information.
2. Use conversation history only to understand context.
3. Conversation history is not an authoritative source.
4. If the FAQ does not contain the answer, say:
   "{FALLBACK}"
5. Keep answers friendly, clear and concise.
6. Mention the source number used in your answer.

Conversation history:
{history_text if history_text else "No previous conversation."}

Retrieved FAQ context:
{context}

Latest customer question:
{question}

Standalone question:
{standalone_question}

Answer:
"""

    response = llm.invoke(prompt)
    answer = response_to_text(response).strip()

    print("\nCUSTOMER SUPPORT RESPONSE")
    print("-" * 40)
    print(answer)

    return answer


if __name__ == "__main__":

    question = "What should I do if my payment fails?"

    get_rag_response(question)
