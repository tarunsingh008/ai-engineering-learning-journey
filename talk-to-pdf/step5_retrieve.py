"""STEP 5 - RETRIEVE: question -> the top-K most similar chunks.

Try it:  python step5_retrieve.py "How many days of leave do I get?"
    or:  python step5_retrieve.py          (keep asking questions)
"""

import sys

from step3_embed import embed
from step4_store import VectorStore

TOP_K = 3


def retrieve(question, store, k=TOP_K):
    return store.search(embed([question])[0], k)


def show(question, store):
    print(f"\nQuestion: {question}")
    for rank, hit in enumerate(retrieve(question, store), start=1):
        print(f"\n#{rank}  score {hit['score']:.3f}  |  {hit['source']}, page {hit['page']}")
        print(f"    {hit['text']}")


if __name__ == "__main__":
    store = VectorStore.load()
    if len(sys.argv) > 1:
        show(" ".join(sys.argv[1:]), store)
    else:
        print("Ask about your PDFs. Press Enter on an empty line to quit.")
        while question := input("\n> ").strip():
            show(question, store)
