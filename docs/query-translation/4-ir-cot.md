# 4. IR-CoT

> **In one line:** think one step, search using that thought, think the next step, search again, until you reach the answer.

**IR-CoT** = **I**nterleaving **R**etrieval with **C**hain-**o**f-**T**hought. "Interleaving" means taking turns.

## First: what is Chain-of-Thought?

Asking an LLM to reason step by step instead of jumping to the answer:

```text
Without: 17 kites at 250 rupees with 10% off?  -> 3825
With:    17 x 250 = 4250. 10% of 4250 = 425. 4250 - 425 = 3825. The answer is 3825.
```

The steps help on hard questions. But if the LLM doesn't know a fact, it may **invent** one in the middle of its reasoning.

## The problem

Some questions can't be searched for in one go, because you don't yet know **what to search for**.

> "Who is the safety officer at the workshop where the Falcon-7 is made?"

Imagine these facts are in three different documents (invented for this example):

```text
Doc A: The Falcon-7 is made in the Pune workshop.
Doc B: The Pune workshop is managed by Leena Rao.
Doc C: Arun Das is the safety officer for Pune.
```

Searching with the original question easily finds Doc A, because both mention the Falcon-7. But Doc C doesn't mention the Falcon-7 at all. You only know to look for "Pune" **after** reading Doc A.

This is called a **multi-hop question**: you hop from one fact to the next.

## The idea

```text
question -> search -> THINK one sentence -> search with that sentence -> THINK the next one -> ...
                                                                              |
                                                        stop when it says "The answer is"
```

- **Reason:** the LLM writes only the *next sentence* of its reasoning, using everything found so far.
- **Retrieve:** that sentence becomes the next search query. New chunks are **added** to the ones already found.

Each helps the other: better facts give better reasoning, and better reasoning gives better searches.

## Worked example

| Step | What happens |
|---|---|
| Search 1 | Query: the original question. Finds **Doc A** |
| Think 1 | "The Falcon-7 is made in the Pune workshop." |
| Search 2 | Query: that sentence. Now "Pune" is in the query, so it can find **Docs B and C** |
| Think 2 | "The safety officer for Pune is Arun Das. The answer is: Arun Das." |
| Stop | It said "The answer is" |

## How it differs from decomposition

| | Decomposition | IR-CoT |
|---|---|---|
| The plan | Made **at the start** | Made **as you go** |
| Next search depends on | The list of sub-questions | What was just found |
| Like | Writing a shopping list before you leave | Following clues in a treasure hunt |

Use decomposition when you can see all the parts up front. Use IR-CoT when each clue leads to the next.

## The prompt

```text
Answer the question by reasoning step by step, using only the context.
Write ONLY the next sentence of reasoning.
If you now know the answer, write: The answer is: ...

Context: {all_chunks_so_far}
Question: {question}
Reasoning so far: {sentences_so_far}
Next sentence:
```

## The logic

```python
chunks = retrieve(question, store)
thoughts = []
for step in range(MAX_STEPS):              # never loop forever
    thought = next_sentence(question, chunks, thoughts)
    thoughts.append(thought)
    if "the answer is" in thought.lower():
        break
    chunks = add_new(chunks, retrieve(thought, store))
```

`MAX_STEPS` is essential. Without it, a confused model could keep going forever.

## When to use it

| Good for | Not so good for |
|---|---|
| Multi-hop questions across documents | Simple questions: most of the cost, none of the benefit |
| When you can't plan the searches in advance | Small models, which may not follow the format |

## Cost

This is usually the slowest of the six: **one LLM call per step**, and they can't run at the same time because each needs the one before. The prompt also grows with every step, so watch the context window (ours is 4096 tokens).

**Main risk:** one wrong thought sends the next search in the wrong direction, and everything after it is wrong too.

The original paper reports up to 21 points better retrieval and up to 15 points better question answering with GPT-3 on four datasets. It also saw gains with much smaller models. Our 3B model may still find the format difficult, so we'll test it before trusting it.

**For our project:** the sample PDF is too small to need this, because its facts are all close together. When we implement it, we'll add a few small PDFs with linked facts like the ones above.

## A bridge to agents

Think -> search -> look at the result -> think again. That is also the basic loop of an **AI agent**. IR-CoT has one tool (search) and a fixed loop; an agent can choose between many tools. If you understand this, agentic RAG will feel familiar.

## Check yourself

1. Why can't one search answer the Falcon-7 question?
2. Why do we use the *latest thought* as the search query, not the original question again?
3. Why keep the earlier chunks instead of replacing them?

<details>
<summary>Answers</summary>

1. The document with the answer never mentions the Falcon-7. You must learn "Pune" first.
2. The thought contains the new clue ("Pune"). Repeating the original question would find the same chunks again.
3. Later steps may need earlier facts, and the final answer depends on all of them together.

</details>

## Further reading

- [Interleaving Retrieval with Chain-of-Thought Reasoning](https://arxiv.org/abs/2212.10509) (Trivedi et al., 2022)
- [The authors' code](https://github.com/stonybrooknlp/ircot)
