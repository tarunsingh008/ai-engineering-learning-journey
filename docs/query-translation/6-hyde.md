# 6. HyDE

> **In one line:** let the LLM write a made-up answer first, then search for real text that looks like it.

**HyDE** = **Hy**pothetical **D**ocument **E**mbeddings.

## The problem

Questions and answers don't look alike:

```text
Question: "Is there money for upskilling?"                         short, informal
Document: "Every employee has a learning budget of 30,000 rupees   long, formal, full of facts
           per year for books, courses and conferences..."
```

Normal search compares a **question** with **answers**. What if we compared an **answer** with **answers**?

## The idea

```text
normal:  question ---------------------------------> embed -> search
HyDE:    question -> LLM writes a fake answer -----> embed -> search -> REAL chunks -> LLM -> answer
```

The fake answer is used **only for searching**. Then it's thrown away. The final answer comes from the real chunks.

## Isn't a made-up answer dangerous?

This is the clever part. The facts in it may be wrong, but it's still about the right **topic** and uses the right **kind of words**, and that's what the embedding captures.

A real example. We asked our local LLM about "Can I take 8 days off starting next Monday?" It wrote:

> "Requests for extended time off should be submitted at least **30 days** in advance whenever possible..."

That's wrong: our handbook says **three weeks**. But look at the search:

| Search with | Rank of the right chunk | Score |
|---|---|---|
| The question | 2 | 0.650 |
| The fake answer | **1** | **0.742** |

A wrong fact, but the right search. The LLM then reads the real chunk, with the real rule.

The upskilling question improved too:

| Search with | Rank of the right chunk | Score |
|---|---|---|
| The question | 3 | 0.550 |
| The fake answer | **1** | **0.645** |

## The prompt

```text
Write one short paragraph from an employee handbook that answers this question.
Do not add any introduction.

Question: {question}
```

Naming the **type of document** ("employee handbook") is important. The fake answer should *sound* like your documents. For other PDFs, use "a research paper", "a legal contract" and so on.

## The logic

```python
fake_answer = ask_llm_to_imagine(question)
chunks = store.search(embed([fake_answer])[0], k)
answer = generate(question, chunks)      # the fake answer is NOT included here
```

The original paper goes further: it can write several fake answers and **average** their vectors, so one strange answer has less effect. The question's own vector can be included in the average too.

## When to use it

| Good for | Not so good for |
|---|---|
| Short questions, long formal documents | Topics the LLM knows nothing about, such as internal code names |
| Users who don't use the document's words | Exact lookups: "What does NK-207 mean?" |
| Embedding models not trained to match questions with answers | Short facts that are easy to find anyway |

Think about "What does NK-207 mean?". The LLM has never seen this code, so it would invent a meaning, perhaps a kite model. You'd then search for kites instead of an error code. Normal search already puts the right chunk first for this one.

## Cost

One extra LLM call. It's slower than multi-query's, because writing a paragraph takes longer than writing a few short questions. There's only one search.

**Main risk:** if the LLM misunderstands the question, the whole search goes in the wrong direction. To be safer, search with both the question and the fake answer, then merge the lists with RRF from **RAG-Fusion**.

## Check yourself

1. The fake answer said "30 days", but the truth is three weeks. Why did it still help?
2. What goes wrong if you give the fake answer to the LLM in the final step?
3. Would HyDE help with "Who is Mira Solanki?"

<details>
<summary>Answers</summary>

1. The search matches topic and style, not exact facts. Both texts are about asking for time off in advance.
2. It could repeat the invented "30 days" as if it were from your PDF. That is exactly what RAG is meant to prevent.
3. Probably not. The LLM doesn't know her, so it would invent a person. The name itself is a better search query.

</details>

## Further reading

- [Precise Zero-Shot Dense Retrieval without Relevance Labels](https://arxiv.org/abs/2212.10496) (Gao et al., 2022)

---

## All six side by side

| Technique | What it does to the question | Best for | LLM calls before the answer |
|---|---|---|---|
| Multi-query | Rewords it several ways | Vague wording | 1 |
| RAG-Fusion | Rewords it, then ranks the merged results | Vague wording, larger collections | 1 |
| Decomposition | Splits it into parts | Several questions in one | 1 + one per part |
| IR-CoT | Searches again after each thought | Clues that lead to other clues | One per step |
| Step-back | Makes it broader | Applying a general rule | 1 |
| HyDE | Turns it into a fake answer | Short questions, formal documents | 1 |

None of them is always best, and each one can make a good search worse. That's why we'll need **evaluation**: to measure which one helps on *your* documents.
