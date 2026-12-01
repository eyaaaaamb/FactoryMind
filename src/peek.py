import numpy as np
from embed import embed_texts, load_chunks

chunks = load_chunks("data/processed/chunks.jsonl")
vectors = np.load("data/processed/vectors.npy")

question = "How do I limit the robot's speed?"
q = embed_texts([question])[0]
scores = vectors @ q
top = np.argsort(scores)[::-1][:10]     # was [:3]

for i in top:
    print("page", chunks[i]["printed_page"], "|", chunks[i]["section_path"])
   
    # TODO: print the first 150 characters of this chunk's text
    print(chunks[i]["text"][:150])
    print("---")
print("chunks mentioning 'reduction mode':")
for i, chunk in enumerate(chunks):
    if "reduction mode" in chunk["text"].lower():
        print("  chunk", i, "| page", chunk["printed_page"], "| score", round(float(scores[i]), 2))