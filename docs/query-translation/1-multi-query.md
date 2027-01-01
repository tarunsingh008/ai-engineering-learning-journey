# 1. Multi-Query

> **In one line:** ask the same question in several different ways, search with each one, and combine what you find.

**Code:** [step7_multi_query.py](../../talk-to-pdf/step7_multi_query.py) | **Results:** [all approaches compared](../../talk-to-pdf/results/README.md)

## The problem

Vector search compares the *wording and meaning* of one question with your chunks. If the question uses unusual words, the right chunk can end up low in the list.

A real example from our sample PDF:

**Question:** "Is there money for upskilling?"

| Rank | Chunk | Score |
|---|---|---|
| 1 | Safety rules | 0.586 |
| 2 | Laptops and returns | 0.564 |
| **3** | **Learning budget (the right one)** | **0.550** |

The handbook says "learning budget", not "money for upskilling". The right chunk only just made the top 3. In a bigger document, it could easily have been missed.

## The idea

One question is one point in vector space. Several versions of it are several points, so you search a wider area.

```text
                    -> version 1 -> search -> top-K --+
question -> LLM ----> version 2 -> search -> top-K --+-> remove duplicates -> LLM -> answer
                    -> version 3 -> search -> top-K --+
```

## Worked example

Our local LLM wrote these versions of the question:

| Version | Rank of the right chunk |
|---|---|
| Is there a budget allocated for employee professional development or training programs? | **1** |
| Does the company offer financial assistance or reimbursement for courses or certifications...? | **1** |
| Are there any programs or initiatives in place to support employee upskilling...? | 5 |

Two things to notice:

- Two versions moved the right chunk from 3rd to 1st.
- One version made it **worse**. That's normal, and it's why we use several.

## The prompt

```text
Write 3 search questions that mean the same as the question below.
Use different words each time, including formal words an official document might use.
Every line must be a question ending with "?". Do not answer. No numbering, no introduction.

Question: {question}
```

Our first prompt only said "rewrite this question in 3 different ways". The small LLM sometimes wrote statements, or added "Here are three versions:". The stricter rules help, and the code also throws away any line that isn't a question.

## The logic

```python
versions = [question] + ask_llm_for_versions(question)
found = []
for version in versions:
    for chunk in retrieve(version, store):
        if chunk not in found:
            found.append(chunk)
# answer the ORIGINAL question using `found`
```

Always keep the original question in the list. If the LLM writes bad versions, you still have your normal search.

## When to use it

| Good for | Not so good for |
|---|---|
| Vague or informal questions | Exact lookups, such as an error code |
| Users who don't know the document's wording | Questions that contain several questions (use Decomposition) |

## Cost

- One extra LLM call, plus one search per version. The searches are fast; the LLM call is the slow part.
- **More chunks go to the LLM.** In our example, 4 searches x 3 chunks gave 6 different chunks. Our whole PDF has only 8! More chunks mean more noise and a longer prompt.

Multi-query has no good way to say which of those 6 chunks matter most. **RAG-Fusion**, the next topic, is designed for exactly that.

## Does it work? A test on a bigger PDF

We asked 22 questions about an 80-page PDF, with and without multi-query:

| | Normal search | Multi-query |
|---|---|---|
| Right text found (of 20) | 7 | 8 |
| Right answers (of 22), over 3 runs | 7 | 9-10 |
| Time per question | 7 s | 17 s |

It helped a little: 3 answers got better (one of them only in 2 of 3 runs), but 2 got worse.

The reason is a good lesson. People ask about a "password", but this PDF calls it a **"memorized secret"**. Multi-query can only fix that if the LLM thinks of the document's word, and our small LLM rarely did. Different wording isn't enough; it has to be the **right** wording.

See the [full results](../../talk-to-pdf/results/README.md) for every question.

## Check yourself

1. Why do we keep the original question?
2. Why not generate 20 versions?
3. The LLM gets 6 chunks instead of 3. Is that always better?

<details>
<summary>Answers</summary>

1. The versions might drift away from what the user meant. The original is a safety net.
2. Later versions repeat each other or drift off topic, and every search adds more noise.
3. No. The right chunk is more likely to be there, but there is also more irrelevant text to distract the LLM.

</details>

## Further reading

- [Query Rewriting for Retrieval-Augmented Large Language Models](https://arxiv.org/abs/2305.14283) (Ma et al., 2023): a closely related idea, rewriting the question before retrieval
