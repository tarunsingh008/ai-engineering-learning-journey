"""STEP 8 - RAG-FUSION: multi-query, plus a fair ranking of everything it found.

Theory: docs/query-translation/2-rag-fusion.md

Try it:  python step8_rag_fusion.py "How short can a password be?"
    or:  python step8_rag_fusion.py          (keep asking questions)
    or:  add --compare to also see the answers from steps 6 and 7
"""

import sys

import step6_generate
import step7_multi_query
from step3_embed import embed
from step4_store import VectorStore
from step5_retrieve import TOP_K

SEARCH_DEPTH = 10  # look deeper than top-K, so a chunk can win by appearing in many lists
RRF_CONSTANT = 60  # from the original RRF paper: stops one single 1st place from deciding


def reciprocal_rank_fusion(result_lists):
    """Give each chunk 1 / (60 + rank) points for every list it is in. Most points first."""
    fused = {}
    for search, chunks in enumerate(result_lists):
        for rank, chunk in enumerate(chunks, start=1):
            key = (chunk["source"], chunk["page"], chunk["text"])
            entry = fused.setdefault(key, {**chunk, "rrf": 0.0, "ranks": [None] * len(result_lists)})
            entry["rrf"] += 1 / (RRF_CONSTANT + rank)
            entry["ranks"][search] = rank
    return sorted(fused.values(), key=lambda chunk: chunk["rrf"], reverse=True)


def fusion_retrieve(question, store, k=TOP_K, depth=SEARCH_DEPTH):
    """Return the best k chunks, and the questions that were searched."""
    questions = [question] + step7_multi_query.make_versions(question)
    result_lists = [store.search(vector, depth) for vector in embed(questions)]
    return reciprocal_rank_fusion(result_lists)[:k], questions


def answer(question, store):
    """Search with every version, but answer the ORIGINAL question."""
    chunks, questions = fusion_retrieve(question, store)
    message = step6_generate.call_llm(step6_generate.build_messages(question, chunks))
    return step6_generate.parse_answer(message), chunks, questions


def show(question, store, compare=False):
    if compare:
        step7_multi_query.show(question, store, compare=True)
        print("\n=== RAG-Fusion (step 8) ===")

    text, chunks, questions = answer(question, store)
    print("\nSearched with:")
    for number, version in enumerate(questions, start=1):
        print(f"  Q{number}: {version}")
    print("\nBest chunks after fusion:")
    for place, chunk in enumerate(chunks, start=1):
        ranks = ", ".join(
            f"Q{number} #{rank}" for number, rank in enumerate(chunk["ranks"], start=1) if rank
        )
        print(f"  {place}. {chunk['source']} p{chunk['page']} | RRF {chunk['rrf']:.4f} | {ranks}")
    print(f"\n{text}")


if __name__ == "__main__":
    args = sys.argv[1:]
    compare = "--compare" in args
    question = " ".join(arg for arg in args if arg != "--compare")

    store = VectorStore.load()
    if question:
        show(question, store, compare)
    else:
        print("Ask about your PDFs. Press Enter on an empty line to quit.")
        while question := input("\n> ").strip():
            show(question, store, compare)
