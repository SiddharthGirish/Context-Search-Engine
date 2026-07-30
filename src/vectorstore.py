import faiss
import numpy as np
import json
import os

INDEX_PATH = "indexes/faiss.index"
META_PATH = "indexes/metadata.json"

def build_faiss(vectors, metadatas, dim):
    idx = faiss.IndexFlatL2(dim)
    idx.add(np.array(vectors).astype('float32'))
    os.makedirs("indexes", exist_ok=True)
    faiss.write_index(idx, INDEX_PATH)
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(metadatas, f, ensure_ascii=False, indent=2)
    return idx

def load_faiss():
    idx = faiss.read_index(INDEX_PATH)
    with open(META_PATH, "r", encoding="utf-8") as f:
        metas = json.load(f)
    return idx, metas

def search(query_vector, k=10):
    idx, metas = load_faiss()
    D, I = idx.search(np.array([query_vector]).astype('float32'), k)
    results = []
    for dist, i in zip(D[0], I[0]):
        m = metas[i]
        m['score'] = float(dist)
        results.append(m)
    return results