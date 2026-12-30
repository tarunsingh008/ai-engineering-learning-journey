"""Run with:  python -m pytest -q"""

import numpy as np
import pytest

from step2_chunk import split_text
from step4_store import VectorStore
from step6_generate import build_messages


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
