import numpy as np
from embed import embed_texts, load_chunks

chunks = load_chunks("data/processed/chunks.jsonl")
vectors = np.load("data/processed/vectors.npy")

# TEST 1: does the word exist in any chunk?
print("TEST 1: chunks containing 'reset'")
for i, chunk in enumerate(chunks):
    if "reset" in chunk["text"].lower():
        print("  chunk", i, "| page", chunk["printed_page"])

# TEST 2: what are the top 5, and how close are the scores?
question = "How do I reset the robot?"
q = embed_texts([question])[0]
scores = vectors @ q
top = np.argsort(scores)[::-1][:5]

print("TEST 2: top 5")
for i in top:
    print("  chunk", i, "| score", round(float(scores[i]), 2),
          "| page", chunks[i]["printed_page"], "|", chunks[i]["section_path"])

# TEST 3: are some chunks too long for the model?
print("TEST 3: chunks longer than 1000 characters")
long_ones = [i for i, c in enumerate(chunks) if len(c["text"]) > 1000]
print("  ", len(long_ones), "of", len(chunks))
for i in [82, 85, 86]:
    print("chunk", i, "| page", chunks[i]["printed_page"], "| score", round(float(scores[i]), 2))
    print(chunks[i]["text"][:400])
    print("---")