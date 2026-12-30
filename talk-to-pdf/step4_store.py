"""STEP 4 - STORE: keep vectors + chunks on disk. This is a tiny vector database.

Run this again whenever you add or change a PDF, or change the chunk settings.

Try it:  python step4_store.py
"""

import json
from pathlib import Path

import numpy as np

from step1_load import DATA_DIR, load_folder
from step2_chunk import chunk_pages
from step3_embed import MODEL_NAME, embed

INDEX_DIR = Path(__file__).parent / "index"


class VectorStore:
    """Row i of `vectors` is the embedding of `chunks[i]`."""

    def __init__(self, vectors, chunks, model=MODEL_NAME):
        if len(vectors) != len(chunks):
            raise ValueError("need exactly one vector per chunk")
        self.vectors = vectors
        self.chunks = chunks
        self.model = model

    def search(self, query_vector, k=3):
        """Cosine similarity against every chunk at once, then keep the best k."""
        lengths = np.linalg.norm(self.vectors, axis=1) * np.linalg.norm(query_vector)
        scores = self.vectors @ query_vector / lengths
        best = np.argsort(-scores)[:k]
        return [{**self.chunks[i], "score": float(scores[i])} for i in best]

    def save(self, folder=INDEX_DIR):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        np.save(folder / "vectors.npy", self.vectors)
        data = {"model": self.model, "chunks": self.chunks}
        (folder / "chunks.json").write_text(
            json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    @classmethod
    def load(cls, folder=INDEX_DIR):
        folder = Path(folder)
        if not (folder / "chunks.json").exists():
            raise SystemExit("No index yet. Run this first:  python step4_store.py")
        data = json.loads((folder / "chunks.json").read_text(encoding="utf-8"))
        if data["model"] != MODEL_NAME:
            raise SystemExit("The embedding model changed. Run again:  python step4_store.py")
        return cls(np.load(folder / "vectors.npy"), data["chunks"], data["model"])


def build_index():
    pages = load_folder()
    if not pages:
        raise SystemExit(f"No readable PDFs found in {DATA_DIR}")
    chunks = chunk_pages(pages)
    print(f"Loaded {len(pages)} pages -> {len(chunks)} chunks. Embedding...")
    store = VectorStore(embed([chunk["text"] for chunk in chunks]), chunks)
    store.save()
    print(f"Saved {store.vectors.shape[0]} vectors of length {store.vectors.shape[1]}")
    return store


if __name__ == "__main__":
    build_index()
