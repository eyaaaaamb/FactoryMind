import json
from sentence_transformers import SentenceTransformer
import numpy as np
MODEL_NAME = "BAAI/bge-small-en-v1.5"


def load_chunks(path):
    chunks = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            chunks.append(json.loads(line))
    return chunks

model = SentenceTransformer(MODEL_NAME)
def embed_texts(texts):
    
    vectors = model.encode(texts)
    return vectors


if __name__ == "__main__":
    chunks = load_chunks("data/processed/chunks.jsonl")
    texts = []
    for chunk in chunks:
        texts.append(chunk["text"])
    vectors = embed_texts(texts)
    np.save("data/processed/vectors.npy", vectors)