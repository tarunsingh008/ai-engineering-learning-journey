"""EVALUATE: ask every approach the same questions, and save what happened.

"Found" means a chunk containing the answer reached the LLM. It is checked automatically.
Whether the ANSWER is right still needs a human: compare it with the expected answer.

Try it:  python evaluate.py normal
    or:  python evaluate.py multi-query
    or:  python evaluate.py rag-fusion
"""

import json
import sys
import time
from pathlib import Path

import step6_generate
import step7_multi_query
import step8_rag_fusion
from step1_load import DATA_DIR, load_pdf
from step2_chunk import chunk_pages
from step3_embed import embed
from step4_store import VectorStore

HERE = Path(__file__).parent
PDF = DATA_DIR / "NIST.SP.800-63b.pdf"
QUESTIONS = HERE / "eval_questions.json"
RESULTS_DIR = HERE / "results"

# Each approach takes (question, store) and returns (answer, chunks sent to the LLM).
APPROACHES = {
    "normal": step6_generate.answer,
    "multi-query": lambda question, store: step7_multi_query.answer(question, store)[:2],
    "rag-fusion": lambda question, store: step8_rag_fusion.answer(question, store)[:2],
}


def has_evidence(chunks, evidence):
    texts = [chunk["text"].lower() for chunk in chunks]
    return any(phrase.lower() in text for phrase in evidence for text in texts)


def load_questions(all_chunks):
    questions = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    for item in questions:
        for phrase in item["evidence"]:
            if not has_evidence(all_chunks, [phrase]):
                raise SystemExit(f"Evidence is not in any chunk: {phrase!r}")
    return questions


def run(name, questions, store):
    rows = []
    for item in questions:
        start = time.time()
        text, chunks = APPROACHES[name](item["question"], store)
        rows.append(
            {
                **item,
                "answer": " ".join(text.split()),
                "found": has_evidence(chunks, item["evidence"]),
                "chunks": len(chunks),
                "seconds": time.time() - start,
            }
        )
        print(f"{len(rows)}/{len(questions)}  {item['question']}", flush=True)
    return rows


def score(rows):
    """Questions without evidence are not in the PDF, so they can't be 'found'."""
    return f"{sum(row['found'] for row in rows)} of {sum(bool(row['evidence']) for row in rows)}"


def report(name, rows):
    def average(key):
        return sum(row[key] for row in rows) / len(rows)

    lines = [
        f"# Results: {name}",
        "",
        f"PDF: {PDF.name} | LLM: {step6_generate.LLM_NAME} | Written by `python evaluate.py {name}`",
        "",
        f"- **Right text found:** {score(rows)}",
        f"- First 10 questions (used while writing the multi-query prompt): "
        f"{score([row for row in rows if not row.get('new')])}",
        f"- New questions: {score([row for row in rows if row.get('new')])}",
        f"- Average chunks sent to the LLM: {average('chunks'):.1f}",
        f"- Average time per question: {average('seconds'):.0f} seconds",
        "",
        "| # | Question | Found | Answer | Expected |",
        "|---|---|---|---|---|",
    ]
    for number, row in enumerate(rows, start=1):
        found = ("yes" if row["found"] else "**no**") if row["evidence"] else "-"
        text = row["answer"].replace("|", "\\|")
        lines.append(f"| {number} | {row['question']} | {found} | {text} | {row['expected']} |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in APPROACHES:
        raise SystemExit(f"Usage: python evaluate.py [{' | '.join(APPROACHES)}]")
    name = sys.argv[1]

    print(f"Indexing {PDF.name}...", flush=True)
    chunks = chunk_pages(load_pdf(PDF))
    questions = load_questions(chunks)
    store = VectorStore(embed([chunk["text"] for chunk in chunks]), chunks)

    rows = run(name, questions, store)
    RESULTS_DIR.mkdir(exist_ok=True)
    path = RESULTS_DIR / f"{name}.md"
    path.write_text(report(name, rows), encoding="utf-8")
    print(f"\nRight text found: {score(rows)}. Saved to {path}")
