"""STEP 7 - MULTI-QUERY: ask the same question in several ways, then combine the results.

Theory: docs/query-translation/1-multi-query.md

Try it:  python step7_multi_query.py "How short can a password be?"
    or:  python step7_multi_query.py          (keep asking questions)
    or:  add --compare to also see the normal answer from step 6
"""

import re
import sys

import step6_generate
from step3_embed import embed
from step4_store import VectorStore
from step5_retrieve import TOP_K

VERSIONS = 3

VERSIONS_PROMPT = """Write {count} search questions that mean the same as the question below.
Use different words each time, including formal words an official document might use.
Every line must be a question ending with "?". Do not answer. No numbering, no introduction.

Question: {question}"""


def clean_versions(reply, question):
    """LLM reply -> list of questions. Small models add numbering, blank lines and chatter."""
    versions = []
    seen = {question.strip().lower()}
    for line in reply.splitlines():
        line = re.sub(r"^\s*(\d+[.)]|[-*•])\s*", "", line).strip(' "')
        if line.endswith("?") and line.lower() not in seen:
            seen.add(line.lower())
            versions.append(line)
    return versions[:VERSIONS]


def make_versions(question):
    prompt = VERSIONS_PROMPT.format(count=VERSIONS, question=question)
    reply = step6_generate.call_llm([{"role": "user", "content": prompt}])
    return clean_versions(reply["content"], question)


def merge(result_lists):
    """Join the lists and drop repeated chunks, keeping the order they were found in."""
    unique = {}
    for chunks in result_lists:
        for chunk in chunks:
            # The score is left out on purpose: the same chunk scores differently in each search.
            key = (chunk["source"], chunk["page"], chunk["text"])
            unique.setdefault(key, chunk)
    return list(unique.values())


def multi_query_retrieve(question, store, k=TOP_K):
    """Return the combined chunks, and what each question found on its own."""
    # The original question goes first: it is the safety net if the versions are bad.
    questions = [question] + make_versions(question)
    result_lists = [store.search(vector, k) for vector in embed(questions)]
    return merge(result_lists), list(zip(questions, result_lists))


def answer(question, store):
    """Search with every version, but answer the ORIGINAL question."""
    chunks, searches = multi_query_retrieve(question, store)
    message = step6_generate.call_llm(step6_generate.build_messages(question, chunks))
    return step6_generate.parse_answer(message), chunks, searches


def show(question, store, compare=False):
    if compare:
        print("\n=== Normal search (step 6) ===")
        step6_generate.show(question, store)
        print("\n=== Multi-query (step 7) ===")

    text, chunks, searches = answer(question, store)
    print("\nSearched with:")
    for version, found in searches:
        pages = ", ".join(f"{chunk['source']} p{chunk['page']}" for chunk in found)
        print(f"  - {version}\n      found: {pages}")
    total = sum(len(found) for _, found in searches)
    print(f"{total} results -> {len(chunks)} different chunks sent to the LLM")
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
