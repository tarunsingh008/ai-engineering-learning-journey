"""Run with:  python -m pytest -q"""

import numpy as np
import pytest

from step2_chunk import split_text
from step4_store import VectorStore
from step6_generate import build_messages
from step7_multi_query import clean_versions, merge, multi_query_retrieve
from step8_rag_fusion import fusion_retrieve, reciprocal_rank_fusion


def test_chunks_respect_size_keep_whole_words_and_lose_nothing():
    words = [f"word{i}" for i in range(200)]
    chunks = split_text(" ".join(words), size=100, overlap=30)

    assert all(len(chunk) <= 100 for chunk in chunks)
    assert {word for chunk in chunks for word in chunk.split()} == set(words)
    for previous, current in zip(chunks, chunks[1:]):
        assert current.split()[0] in previous.split()


def test_text_without_spaces_still_finishes():
    chunks = split_text("x" * 250, size=100, overlap=20)
    assert [len(chunk) for chunk in chunks] == [100, 100, 90]


def test_overlap_must_be_smaller_than_size():
    with pytest.raises(ValueError):
        split_text("hello", size=10, overlap=10)


def test_search_ranks_by_direction_not_length(tmp_path):
    vectors = np.array([[0, 50], [1, 0.1], [1, 1]], dtype=np.float32)
    chunks = [{"text": t, "source": "a.pdf", "page": 1} for t in ("far", "near", "middle")]
    VectorStore(vectors, chunks).save(tmp_path)

    hits = VectorStore.load(tmp_path).search(np.array([1, 0], dtype=np.float32), k=2)

    assert [hit["text"] for hit in hits] == ["near", "middle"]
    assert hits[1]["score"] == pytest.approx(0.7071, abs=1e-3)


def test_prompt_contains_every_chunk_its_page_and_the_question():
    chunks = [
        {"text": "Leave is 24 days.", "source": "a.pdf", "page": 2},
        {"text": "Use {curly} braces.", "source": "b.pdf", "page": 7},
    ]
    prompt = build_messages("How much leave?", chunks)[-1]["content"]

    assert "[a.pdf, page 2]\nLeave is 24 days." in prompt
    assert "[b.pdf, page 7]\nUse {curly} braces." in prompt
    assert prompt.endswith("Question: How much leave?")


def test_messy_llm_reply_becomes_clean_questions():
    reply = """Here are three versions:

1. What is the minimum length?
- "How many characters are needed?"
HOW SHORT CAN IT BE?
What is the minimum length?
A password should be long.
2) Is there a length rule?
Is this a fourth version?"""

    assert clean_versions(reply, "How short can it be?") == [
        "What is the minimum length?",
        "How many characters are needed?",
        "Is there a length rule?",
    ]


def test_merge_drops_repeats_even_when_scores_differ():
    def hit(text, score):
        return {"text": text, "source": "a.pdf", "page": 1, "score": score}

    merged = merge([[hit("one", 0.9), hit("two", 0.8)], [hit("two", 0.95), hit("three", 0.7)]])

    assert [chunk["text"] for chunk in merged] == ["one", "two", "three"]


def test_unusable_llm_reply_falls_back_to_the_original_question(monkeypatch):
    monkeypatch.setattr("step6_generate.call_llm", lambda messages: {"content": "Sorry, I can't."})
    monkeypatch.setattr(
        "step7_multi_query.embed", lambda texts: np.ones((len(texts), 2), dtype=np.float32)
    )
    chunk = {"text": "Leave is 24 days.", "source": "a.pdf", "page": 1}
    store = VectorStore(np.ones((1, 2), dtype=np.float32), [chunk])

    chunks, searches = multi_query_retrieve("How much leave?", store)

    assert [question for question, _ in searches] == ["How much leave?"]
    assert chunks[0]["text"] == "Leave is 24 days."


def ranked(*texts):
    return [{"text": text, "source": "a.pdf", "page": 1, "score": 0.5} for text in texts]


def test_fusion_adds_points_from_every_list():
    fused = reciprocal_rank_fusion([ranked("a"), ranked("b", "c", "a"), ranked("b", "a")])

    best = fused[0]
    assert best["text"] == "a"
    assert best["rrf"] == pytest.approx(1 / 61 + 1 / 63 + 1 / 62)
    assert best["ranks"] == [1, 3, 2]


def test_fusion_prefers_agreement_over_one_first_place():
    fused = reciprocal_rank_fusion(
        [ranked("star", "x", "steady"), ranked("p", "q", "steady"), ranked("r", "s", "steady")]
    )

    assert fused[0]["text"] == "steady"


def test_fusion_looks_deeper_than_the_chunks_it_returns(monkeypatch):
    monkeypatch.setattr("step7_multi_query.make_versions", lambda question: ["version"])
    vectors = {"question": [1, 0], "version": [0, 1]}
    monkeypatch.setattr(
        "step8_rag_fusion.embed", lambda texts: np.array([vectors[t] for t in texts], np.float32)
    )
    # "both" is 2nd in each search, so a top-1 search would never see it.
    store = VectorStore(np.array([[1, 0], [0, 1], [1, 1]], np.float32), ranked("x", "y", "both"))

    chunks, questions = fusion_retrieve("question", store, k=1, depth=2)

    assert questions == ["question", "version"]
    assert [chunk["text"] for chunk in chunks] == ["both"]
