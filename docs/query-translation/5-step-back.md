# 5. Step-Back Prompting

> **In one line:** first ask a broader question to find the general rule, then use that rule to answer the specific question.

## The problem

Users ask about **their situation**. Documents describe **general rules**.

> "Can I take 8 days off starting next Monday?"

The handbook never mentions "8 days" or "next Monday". It says:

> "Leave longer than five days in a row must be requested at least three weeks in advance."

Details like "8 days" and "Monday" pull the search towards the wrong chunks.

## The idea

Take a step back and ask: *what general topic is this about?*

```text
specific question ----------------------> search --+
        |                                          +-> LLM -> answer to the SPECIFIC question
        +-> LLM -> broader question ----> search --+
```

You usually search with **both** questions. The broad one finds the rule; the specific one keeps the details.

| Specific question | Step-back question |
|---|---|
| Can I take 8 days off starting next Monday? | What are the rules for requesting leave? |
| I joined 2 months ago. Can I work from home? | What is the work from home policy? |
| My kite broke in month 5. Is it covered? | What does the repair and refund policy cover? |

## Worked example

Real results from our PDF. The right chunk is **Paid leave**, which has the three-week rule:

| Search | Rank of the right chunk | Score |
|---|---|---|
| Can I take 8 days off starting next Monday? | 2 (Working from home came first) | 0.650 |
| What are the rules for requesting leave? *(written by hand)* | **1** | **0.710** |

Now the warning. When we asked **our own small LLM** to write the step-back question, it wrote:

> "Can I take a week-long vacation starting next Monday?"

That isn't a step back. It's the same question reworded, and it pushed the right chunk down to **4th**, outside the top 3. The technique is only as good as the question the LLM writes.

## Finding the rule isn't enough

There's a second lesson here. With the original question, the right chunk **was** in the top 3, but our LLM still answered *"I don't know based on the PDF."* It had the rule and didn't connect it to the situation: 8 days is longer than five, and next Monday is less than three weeks away, so the answer should be no.

So step-back has two jobs:

1. **Retrieval:** find the general rule.
2. **Reasoning:** apply the rule to this specific case.

## The prompts

Showing examples (called **few-shot prompting**) helps a lot, especially with small models:

```text
Rewrite the question as a broader question about the general rule or topic.
Remove personal details, numbers and dates.

Question: I joined 2 months ago. Can I work from home?
Broader: What is the work from home policy?

Question: My kite broke in month 5. Is it covered?
Broader: What does the repair and refund policy cover?

Question: {question}
Broader:
```

Answering:

```text
General rules: {chunks_from_broader_question}
Other context: {chunks_from_original_question}

First find the rule that applies. Then apply it to this question: {question}
```

## How it differs from the others

| Technique | Direction |
|---|---|
| Multi-query | Sideways: the same question, other words |
| Decomposition | **Down:** smaller, more specific questions |
| Step-back | **Up:** one broader question |

## When to use it

| Good for | Not so good for |
|---|---|
| "Can I...?" questions about policies, laws or manuals | Simple facts: "Who founded the company?" |
| Science and maths, where a principle applies | Questions that are already general |

**Cost:** one extra LLM call and one extra search.

**Main risk:** going too far back. "What are the company's policies?" is so broad that it matches everything and helps with nothing.

## Check yourself

1. Write a step-back question for: "I lost my laptop on Sunday night. Can I report it on Monday morning?"
2. Why keep the original question as well?
3. Why did our small LLM's version make the search worse?

<details>
<summary>Answers</summary>

1. For example: "What are the rules for reporting a lost laptop?" (The rule says within two hours, so Monday morning is too late.)
2. The broad question loses the details you need for the final answer, such as "8 days" and "next Monday".
3. It kept the details ("week-long", "next Monday") instead of moving up to the general rule.

</details>

## Further reading

- [Take a Step Back: Evoking Reasoning via Abstraction in Large Language Models](https://arxiv.org/abs/2310.06117) (Zheng et al., 2023)
