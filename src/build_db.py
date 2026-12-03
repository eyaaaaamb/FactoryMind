"""Builds the Chroma database from chunks.jsonl and vectors.npy.

Run once, and again every time the chunks or the embedding model change.
"""
import chromadb
import numpy as np

import config
from embed import load_chunks

chunks = load_chunks(config.CHUNKS_PATH)
vectors = np.load(config.VECTORS_PATH)

# Row i of vectors must match chunk i. If not, run embed.py again.
assert len(chunks) == len(vectors), "chunks and vectors differ: run embed.py first"

ids, documents, metadatas = [], [], []
for chunk in chunks:
    page = chunk["printed_page"]
    if page is None:  # Chroma metadata does not accept None
        page = -1     # -1 marks front-matter pages (cover, roman numerals)
    ids.append(chunk["chunk_id"])
    documents.append(chunk["text"])
    metadatas.append({
        "printed_page": page,
        "section_path": chunk["section_path"],
        "file": config.PDF_FILE,  # shown in the sources
    })

client = chromadb.PersistentClient(path=config.CHROMA_PATH)
collection = client.get_or_create_collection(
    name=config.COLLECTION,
    metadata={"hnsw:space": "cosine"},  # similarity = cosine, like the vectors
)

# upsert = insert or update, so running this twice does not create duplicates.
# We pass our own vectors (embeddings=) so Chroma does not embed with another model.
collection.upsert(
    ids=ids,
    documents=documents,
    embeddings=vectors.tolist(),
    metadatas=metadatas,
)
print("stored:", collection.count())