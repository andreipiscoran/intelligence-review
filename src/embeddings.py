"""
Embeddings module for generating embeddings using the all-MiniLM-L6-v2 model.
"""

import numpy as np
from sentence_transformers import SentenceTransformer

_model = SentenceTransformer("all-MiniLM-L6-v2")


def get_embeddings(texts: list[str]) -> np.ndarray:
    if not texts:
        return np.array([])
    return _model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
