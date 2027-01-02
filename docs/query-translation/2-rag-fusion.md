# 2. RAG-Fusion

> **In one line:** multi-query, plus a fair way to merge the results so the best chunks rise to the top.

**Code:** [step8_rag_fusion.py](../../talk-to-pdf/step8_rag_fusion.py) | **Results:** [all approaches compared](../../talk-to-pdf/results/README.md)

Read **Multi-Query** first. This builds directly on it.

## The problem

Multi-query gives you several result lists. If you just put them all together, you get a pile of chunks with no order. In our example, 4 searches gave **6 different chunks out of the 8** in the whole PDF. Which 3 should the LLM see?

## The idea

A chunk that appears **near the top of several lists** is probably important. So give every chunk points for each list it appears in, and more points for a higher position.

This is called **Reciprocal Rank Fusion (RRF)**:

```text
score of a chunk = sum of  1 / (60 + rank)   over every list it appears in
```

```text
question -> LLM -> several versions -> search each -> several ranked lists
                                                            |
                                    answer <- LLM <- top-K <- RRF merges them
```

## Worked example

**Question:** "Is there money for upskilling?" These are the real top-3 lists from our PDF:

| Rank | Original | Version 1 | Version 2 | Version 3 |
|---|---|---|---|---|
| 1 | Safety | **Learning budget** | **Learning budget** | Working from home |
| 2 | Laptops | Working from home | Error code | Safety |
| 3 | **Learning budget** | Paid leave | Working from home | Paid leave |

Points for **Learning budget**: it is 3rd, 1st and 1st, and missing from the last list.

```text
1/(60+3) + 1/(60+1) + 1/(60+1) = 0.0159 + 0.0164 + 0.0164 = 0.0487
```

Do that for every chunk:

| New rank | Chunk | RRF score |
|---|---|---|
| **1** | **Learning budget (the right one)** | **0.0487** |
| 2 | Working from home | 0.0484 |
| 3 | Safety | 0.0325 |
| 4 | Paid leave | 0.0317 |
| 5 | Laptops, Error code (tied) | 0.0161 |

The right chunk moved from **3rd to 1st**, and we can send only 3 chunks to the LLM instead of 6.

Look at 2nd place, though. "Working from home" is nearly tied with the right answer, and it has nothing to do with the question. It appeared in three lists, probably because the versions used words like "employee" and "programs". Fusion rewards **agreement**, and lists can agree on something wrong.

## Why 60?

60 is the value used in the original RRF paper, and most people keep it. It stops one single 1st place from deciding everything:

- With 60: 1st place gets 0.0164 and 2nd gets 0.0161. Almost equal, so appearing in **many lists** matters most.
- With 0: 1st place gets 1.0 and 2nd gets 0.5. One lucky 1st place could win.

## Why not just add the similarity scores?

You could here, because every list comes from the same embedding model. RRF uses only the **position**, so it also works when scores can't be compared, such as keyword search + vector search. We'll use the same formula again for **hybrid search**.

## The logic

```python
scores = {}
for ranked_list in lists:
    for rank, chunk_id in enumerate(ranked_list, start=1):
        scores[chunk_id] = scores.get(chunk_id, 0) + 1 / (60 + rank)
best = sorted(scores, key=scores.get, reverse=True)[:k]
```

That is the whole algorithm.

Our code takes the **top 10** from each search and keeps the **best 3** after fusion. Looking deeper matters: a chunk that is 5th in every list can only win if we look at least 5 deep.

## When to use it

| Good for | Not so good for |
|---|---|
| Vague questions in larger document collections | Tiny documents, where top-K already covers most of the text |
| Keeping the prompt short while still searching widely | Exact lookups |

**Cost:** the same as multi-query (one extra LLM call). The fusion itself is just a little maths and takes almost no time.

**Main risk:** the RAG-Fusion paper found that some answers strayed off topic when the generated questions weren't relevant enough to the original one. We saw the same thing, as the next section shows.

## Does it work? A test on a bigger PDF

The same 22 questions about an 80-page PDF, 3 runs each:

| | Normal search | Multi-query | RAG-Fusion |
|---|---|---|---|
| Right text found (of 20) | 7 | 8 | 6 |
| Right answers (of 22) | 7 | 9-10 | 8 |
| Chunks sent to the LLM | 3 | 7-8 | 3 |
| Time per question | 7 s | 17 s | 17 s |

**Fusion didn't help here.** Take "Can we ask for a pet's name as a security question?":

- Normal search puts the right chunk **1st**.
- Our small LLM wrote versions such as "Is it permissible to utilize a pet's name as a biometric identifier...?". They find chunks about biometrics.
- Those chunks appear in more lists, so they collect more points. The right chunk drops to **4th**, and we keep only 3.

In the handbook example above, the versions were good, so agreement pointed to the right chunk. Here they were weak, so agreement pointed to the wrong ones. **Fusion is only as good as the questions you give it.**

See the [full results](../../talk-to-pdf/results/README.md) for every question.
## Check yourself

1. A chunk is 1st in one list and missing from three. Another is 3rd in all four. Which wins?
2. Does an RRF score of 0.0487 mean the match is weak?
3. What is the only difference between multi-query and RAG-Fusion?

<details>
<summary>Answers</summary>

1. The second: 4 x 1/63 = 0.0635, against 1/61 = 0.0164.
2. No. RRF scores are always small. Only the order matters. They are not similarity scores.
3. How the lists are combined. Multi-query removes duplicates; RAG-Fusion also ranks what's left.

</details>

## Further reading

- [RAG-Fusion on GitHub](https://github.com/Raudaschl/rag-fusion) (Adrian Raudaschl)
- [RAG-Fusion: a New Take on Retrieval-Augmented Generation](https://arxiv.org/abs/2402.03367) (Rackauckas, 2024)
- [Reciprocal Rank Fusion](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf) (Cormack et al., 2009): only 2 pages
