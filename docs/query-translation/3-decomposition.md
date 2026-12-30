# 3. Decomposition

> **In one line:** break a big question into small ones, answer each, then combine the answers.

## The problem

Some questions are really several questions:

> "Do I get more paid leave or sick leave, and when do I need a doctor's note?"

This becomes **one** vector: a blend of paid leave, sick leave and doctor's notes. A blended vector can be fairly close to everything and very close to nothing. If the facts are on different pages, one of them may not make the top-K.

## The idea

```text
                        -> sub-question 1 -> retrieve -> answer 1 --+
big question -> LLM ----> sub-question 2 -> retrieve -> answer 2 --+-> LLM -> final answer
                        -> sub-question 3 -> retrieve -> answer 3 --+
```

## How it differs from multi-query

This is the most common mix-up:

| | Multi-query | Decomposition |
|---|---|---|
| What the LLM writes | The **same** question in other words | **Different, smaller** questions |
| Each search finds | The same information | A different piece of information |
| Fixes | Unusual wording | Too much in one question |

## Worked example

Scores from our PDF:

| Question | Best chunk | Score |
|---|---|---|
| *The whole question* | Paid leave | 0.764 |
| How many days of paid leave do employees get? | Paid leave | **0.876** |
| How many sick days do employees get? | Paid leave (it also has the sick leave rule) | **0.823** |
| When is a doctor's note needed? | Learning budget (it also has the doctor's note rule) | 0.682 |

The first two sub-questions match **more strongly** than the whole question, because each one is about a single thing. The third has a lower score, but it puts a *different* chunk first: the one with the complete doctor's note rule.

To be fair, our system already answers this question correctly without decomposition. The PDF is so small that the top 3 chunks cover everything. The benefit shows in longer documents, where the facts are far apart.

## Two ways to answer the sub-questions

**A. In parallel:** answer each one separately, then combine. Use it when the sub-questions don't depend on each other, as above.

**B. One after another:** give each answer to the next sub-question. Use it when they do depend on each other:

```text
Q1: Which team repairs broken kites?           -> the repair team
Q2: How long does [the repair team] fix them for free?  -> the first year
```

If each step decides what to look for next, you're close to **IR-CoT**, the next topic.

## The prompts

Splitting:

```text
Break this question into the smallest set of simple questions needed to answer it.
If it is already simple, return it unchanged.
Write one per line, with no numbering. Use at most 4.

Question: {question}
```

Combining:

```text
Use only these questions and answers to answer the main question.
If something is missing, say what is missing.

{sub_questions_and_answers}

Main question: {question}
```

"If it is already simple, return it unchanged" matters. Without it, the LLM may split questions that didn't need it.

## When to use it

| Good for | Not so good for |
|---|---|
| Comparisons: "Is A better than B?" | Simple, single-fact questions |
| Several questions in one | Vague wording (use Multi-query) |
| Facts spread over many pages | When speed matters most |

## Cost

This is more expensive: 1 call to split + 1 per sub-question + 1 to combine. Three sub-questions means **5 LLM calls**. At 5-10 seconds each on our local model, that's roughly 25-50 seconds.

A cheaper version: retrieve for each sub-question, put all the chunks in one prompt, and answer once. That's only 2 calls.

**Main risk:** mistakes add up. One wrong sub-answer makes the final answer wrong, and it will still sound confident.

## Check yourself

1. "What is the leave policy?" Would you decompose it?
2. When must sub-questions be answered one after another?
3. One sub-answer is "I don't know". What should the final answer do?

<details>
<summary>Answers</summary>

1. No. It's a single topic, so splitting adds cost without much benefit.
2. When one question needs the answer to an earlier one.
3. Answer the parts it can, and say clearly which part wasn't found. It shouldn't guess.

</details>

## Further reading

- [Least-to-Most Prompting](https://arxiv.org/abs/2205.10625) (Zhou et al., 2022): break a problem down, then solve the parts in order
- [Measuring and Narrowing the Compositionality Gap](https://arxiv.org/abs/2210.03350) (Press et al., 2022): why LLMs can know each fact but still fail to combine them
