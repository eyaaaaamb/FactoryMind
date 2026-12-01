import chromadb
import numpy as np
from embed import load_chunks

chunks = load_chunks("data/processed/chunks.jsonl")
vectors = np.load("data/processed/vectors.npy")

ids = []
documents = []
metadatas = []

for chunk in chunks:
    page = chunk["printed_page"]
    if page is None:                      # Chroma does not accept None
        page = -1
    ids.append(chunk["chunk_id"])
    documents.append(chunk["text"])
    metadatas.append({
        "printed_page": page,
        "section_path": chunk["section_path"],
    })

print(len(ids), len(documents), len(metadatas), len(vectors))   # must be 4 equal numbers

client = chromadb.PersistentClient(path="data/chroma")
collection = client.get_or_create_collection(
    name="dobot_manual",
    metadata={"hnsw:space": "cosine"},
)

collection.upsert(                        # upsert: running twice does not duplicate
    ids=ids,
    documents=documents,
    embeddings=vectors.tolist(),
    metadatas=metadatas,
)
print("stored:", collection.count())