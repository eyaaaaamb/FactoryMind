import os
os.environ["HF_HUB_OFFLINE"] = "1"

import chromadb
import ollama
from embed import embed_texts

TOP_K = 5
LLM_NAME = "qwen3.5:4b"

client = chromadb.PersistentClient(path="data/chroma")
collection = client.get_collection("dobot_manual")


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
If the context only partly answers the question, give what it says and state clearly what is missing. Only say "I don't know" if the context has nothing relevant.".

Context:
{context}

Question: {question}

Answer:"""


def ask_llm(prompt):
    client_llm = ollama.Client(host="http://127.0.0.1:11434")
    response = client_llm.chat(
        model=LLM_NAME,
        messages=[{"role": "user", "content": prompt}],
        think=False,
    )
    return response["message"]["content"]


if __name__ == "__main__":
    question = "How do I limit the robot's speed for safety?"
    found = retrieve(question)
    prompt = build_prompt(question, found)
    print(ask_llm(prompt))
    for c in found:
        print("Source: page", c["printed_page"], "|", c["section_path"])