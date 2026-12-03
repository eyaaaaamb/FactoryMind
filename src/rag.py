"""The RAG pipeline: search the manual, build a prompt, ask the model.

app.py only needs answer(). Everything else here is a step inside it.
"""
from dataclasses import dataclass, field
from functools import lru_cache

import chromadb

import config
from embed import embed_texts
from language import greet, is_smalltalk, to_english
from llm import ask_llm

# If the answer starts like this, the model refused: we show no sources.
REFUSAL_STARTS = ("i don't know", "i do not know", "我不知道", "不知道")


@dataclass
class Answer:
    """What the interface needs: the text, and the chunks used as evidence."""
    text: str
    sources: list[dict] = field(default_factory=list)  # empty for greetings/refusals


@lru_cache(maxsize=1)
def get_collection():
    """Open the Chroma database once, on first use.

    Opening it at import time made Streamlit open it twice when reloading,
    which crashed Chroma. lru_cache makes this run only the first time.
    """
    client = chromadb.PersistentClient(path=config.CHROMA_PATH)
    return client.get_collection(config.COLLECTION)


def retrieve(question: str) -> list[dict]:
    """Find the TOP_K chunks closest in meaning to the question."""
    q = embed_texts([question])[0]  # question -> 384 numbers
    result = get_collection().query(
        query_embeddings=[q.tolist()],
        n_results=config.TOP_K,
        where={"printed_page": {"$gt": 0}},  # skip front-matter chunks (page -1)
    )
    # Chroma returns lists inside lists (one inner list per question asked).
    # We asked one question, so [0] takes its results.
    found = []
    for text, meta in zip(result["documents"][0], result["metadatas"][0]):
        found.append({
            "text": text,
            "printed_page": meta["printed_page"],
            "section_path": meta["section_path"],
            "file": meta.get("file", config.PDF_FILE),
        })
    return found


def build_prompt(question: str, found: list[dict]) -> str:
    """Put the retrieved chunks and the question into one instruction."""
    context = "\n\n".join(c["text"] for c in found)
    return f"""Answer the question using ONLY the context below.
Write the answer in the same language as the question.
If the context only partly answers the question, give what it says. Mention what is missing only if the context clearly lacks it.
If the context has nothing relevant, answer only: "I don't know. This is not covered in the manual." (in the language of the question)
Do not give examples that are not in the context.
When the context contains a table, keep every row with its interval exactly as written.

Context:
{context}

Question: {question}

Answer:"""


def is_refusal(text: str) -> bool:
    """True if the model answered 'I don't know' (English or Chinese)."""
    start = text.strip().lower().replace("’", "'")  # accept a curly apostrophe
    return start.startswith(REFUSAL_STARTS)


def answer(question: str) -> Answer:
    """The whole pipeline.

    greeting -> short reply, no search
    otherwise -> translate (Chinese only) -> search -> prompt -> model.
    The ORIGINAL question goes to the prompt, so the answer follows its language.
    """
    if is_smalltalk(question):
        return Answer(greet(question))
    found = retrieve(to_english(question))
    text = ask_llm(build_prompt(question, found))
    return Answer(text, [] if is_refusal(text) else found)


if __name__ == "__main__":
    # Quick terminal test, without the web page.
    result = answer(input("Your question: "))
    print(result.text)
    for c in result.sources:
        print("Source:", c["file"], "| page", c["printed_page"], "|", c["section_path"])