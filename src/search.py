import os
os.environ["HF_HUB_OFFLINE"] = "1"

import chromadb
import ollama
from embed import embed_texts

TOP_K = 5
LLM_NAME = "qwen3.5:4b"

client = chromadb.PersistentClient(path="data/chroma")
collection = client.get_collection("dobot_manual")
GREETINGS = {
    "hi", "hello", "hey", "good morning", "good afternoon", "good evening",
    "thanks", "thank you", "bye", "goodbye",
    "你好", "您好", "嗨", "哈喽", "早上好", "下午好", "晚上好", "谢谢", "再见",
}
GREETING_WORDS = {"hi", "hello", "hey", "thanks", "bye", "good"}


def is_smalltalk(question: str) -> bool:
    text = question.strip().lower().strip("!?.,，。！？ ")
    if text in GREETINGS:
        return True
    words = text.split()
    if words and len(words) <= 4 and words[0] in GREETING_WORDS:
        return True
    return len(text) <= 6 and text.startswith(("你好", "您好", "谢谢", "再见", "嗨"))


def greet(question: str) -> str:
    prompt = (
        "You are FactoryMind, an assistant that answers questions about the "
        "Dobot CR Series robot manual.\n"
        f"The user said: {question}\n"
        "Reply in one or two short sentences, in the same language as the user. "
        "Greet them back and ask how you can help, for example with maintenance, "
        "safety or wiring questions. Do not mention documents, pages or sources."
    )
    return ask_llm(prompt).strip()

def ask_llm(prompt):
    client_llm = ollama.Client(host="http://127.0.0.1:11434")
    response = client_llm.chat(
        model=LLM_NAME,
        messages=[{"role": "user", "content": prompt}],
        think=False,
    )
    return response["message"]["content"]


def to_english(question):
    # plain English questions skip the extra model call
    if question.isascii():
        return question
    prompt = ("Translate this question into English. "
              "Reply with the translation only.\n\n" + question)
    return ask_llm(prompt).strip()


def retrieve(question):
    q = embed_texts([question])[0]
    result = collection.query(
        query_embeddings=[q.tolist()],
        n_results=TOP_K,
        where={"printed_page": {"$gt": 0}},     # skip front-matter chunks (page -1)
    )
    found = []
    for i in range(len(result["documents"][0])):
        found.append({
            "text": result["documents"][0][i],
            "printed_page": result["metadatas"][0][i]["printed_page"],
            "section_path": result["metadatas"][0][i]["section_path"],
        })
    return found


def build_prompt(question, found):
    parts = []
    for c in found:
        parts.append(c["text"])
    context = "\n\n".join(parts)
    return f"""Answer the question using ONLY the context below.
Write the answer in the same language as the question.
If the context only partly answers the question, give what it says and state clearly what is missing.
If the context has nothing relevant, answer only: "I don't know. This is not covered in the manual." (in the language of the question)
Do not give examples that are not in the context.

Context:
{context}

Question: {question}

Answer:"""


if __name__ == "__main__":
    question = input("Your question: ")
    found = retrieve(to_english(question))
    print(ask_llm(build_prompt(question, found)))
    for c in found:
        print("Source: page", c["printed_page"], "|", c["section_path"])