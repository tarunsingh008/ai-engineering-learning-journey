"""STEP 3 - EMBED: text -> vector (a list of numbers that captures meaning).

The model runs on your own computer: no API key, and your PDFs stay local.
The first run downloads the model, so it needs internet once.

Try it:  python step3_embed.py
"""

import os
from functools import lru_cache
from pathlib import Path

# Hides a harmless Windows warning. Must be set before fastembed is imported.
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

import numpy as np
from fastembed import TextEmbedding

MODEL_NAME = "BAAI/bge-small-en-v1.5"  # 384 numbers per text
CACHE_DIR = Path.home() / ".cache" / "fastembed"


@lru_cache(maxsize=1)
def get_model():
    return TextEmbedding(MODEL_NAME, cache_dir=str(CACHE_DIR))


def embed(texts):
    """Return one row per text. Use this for BOTH chunks and questions."""
    return np.array(list(get_model().embed(texts)), dtype=np.float32)


def cosine_similarity(a, b):
    """Higher = closer in meaning, 1 = same direction.

    Compare scores with each other, not with 0: this model gives even
    unrelated texts a score of roughly 0.35 to 0.5.
    """
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


if __name__ == "__main__":
    question = "How many days off do I get?"
    sentences = [
        "Employees receive 24 days of paid leave.",
        "You get a day off on your birthday.",
        "The warehouse stores nylon fabric and string.",
    ]
    question_vector, *sentence_vectors = embed([question] + sentences)

    print(f"Vector length: {len(question_vector)}")
    print(f"First 5 numbers: {question_vector[:5].round(3)}")
    print(f"\nQuestion: {question}")
    for sentence, vector in zip(sentences, sentence_vectors):
        print(f"  {cosine_similarity(question_vector, vector):.3f}  {sentence}")
