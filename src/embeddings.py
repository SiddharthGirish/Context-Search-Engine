from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

def embed_texts(texts):
    """Generate semantic embeddings locally using SentenceTransformer."""
    return model.encode(texts, show_progress_bar=False).tolist()