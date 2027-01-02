# Results: every approach, same questions

Each approach answers the same 22 questions about the same PDF, so they can be compared fairly. This page is updated each time a new approach is added.

## Comparison

| Approach | Right text found (of 20) | Answers: right / partly / wrong (of 22) | Chunks sent to the LLM | Time per question |
|---|---|---|---|---|
| [Normal search](./normal.md) (steps 1-6, before query translation) | 7 | 7 / 7 / 8 | 3.0 | 7 s |
| [Multi-query](./multi-query.md) (step 7) | 8 | 9-10 / 3 / 9-10 | 7.6 | 17 s |
| [RAG-Fusion](./rag-fusion.md) (step 8) | 6 | 8 / 3 / 11 | 3.0 | 17 s |
| Decomposition | | | | |
| IR-CoT | | | | |
| Step-back | | | | |
| HyDE | | | | |

## How it is tested

- **PDF:** [NIST SP 800-63B, Digital Identity Guidelines](https://doi.org/10.6028/NIST.SP.800-63b), 80 pages, 641 chunks.
- **Questions:** [eval_questions.json](../eval_questions.json). 20 have an answer in the PDF. 2 don't, and the right answer to those is "I don't know".
- **Right text found:** checked automatically. Did a chunk with the key sentence reach the LLM?
- **Answers:** marked by reading each one and comparing it with the expected answer. "I don't know" counts as wrong when the PDF has the answer.
- **LLM:** `llama3.2:3b` on a laptop, without a GPU.

To run it again, from the `talk-to-pdf` folder:

```powershell
python evaluate.py normal
python evaluate.py multi-query
python evaluate.py rag-fusion
```

**Repeat runs:** the LLM can word an answer differently each time, so each approach was run 3 times. The right text found was identical in every run. Right answers were 7, 7, 7 for normal search, 10, 9, 10 for multi-query and 8, 8, 8 for RAG-Fusion. The linked pages show the first run.

**Limits:** 22 questions is a small test, so a difference of one or two could be luck. The first 10 questions were also used while writing the multi-query prompt; the other 12 were new. The answer marks are a judgement, and were made by an AI assistant: read the answers and check them yourself.

## Every question

| # | Question | Normal | Multi-query | RAG-Fusion |
|---|---|---|---|---|
| 1 | How short can a password be? | wrong | **right in 2 of 3 runs** | wrong |
| 2 | Do people have to change their password every few months? | right | right | right |
| 3 | Can I force people to use symbols and capital letters? | wrong | wrong | wrong |
| 4 | What if someone keeps guessing the password? | partly | partly | wrong |
| 5 | Is getting a code by text message okay? | wrong | wrong | wrong |
| 6 | What happens when somebody loses their phone? | partly | wrong | partly |
| 7 | Can I use my fingerprint to sign in? | wrong | wrong | wrong |
| 8 | How long before I have to log in again? | partly | partly | partly |
| 9 | Can I copy and paste my password? | right | right | right |
| 10 | How should a website keep passwords safe in its database? | wrong | wrong | wrong |
| 11 | Can we ask for a pet's name as a security question? | right | right | wrong |
| 12 | Can we show people a reminder if they forget their password? | wrong | wrong | wrong |
| 13 | Can I put emojis or spaces in my password? | partly | partly | partly |
| 14 | Should we block really common passwords? | right | right | right |
| 15 | Can we email people their login code? | partly | wrong | wrong |
| 16 | What is the longest password we should allow? | wrong | wrong | wrong |
| 17 | How long does a code sent by post stay valid? | right | right | right |
| 18 | How many times can a fingerprint fail before it gets blocked? | partly | **right** | **right** |
| 19 | How long do I have to approve a login on my phone? | wrong | wrong | wrong |
| 20 | Can people see what they are typing in the password box? | partly | **right** | **right** |
| 21 | How much does a security key cost? | right | right | right |
| 22 | Who won the 2022 World Cup? | right | right | right |

## What we learned

### Multi-query

- **It helped a little:** 2 answers were better than normal search in every run, 1 was better in most runs, 2 were worse and 17 stayed the same. It took more than twice as long.
- **It didn't fix the main problem.** The PDF says "memorized secret", not "password". The word "password" is used mostly in an appendix (pages 78-79), so searches land there instead of on the rules. Our small LLM rarely suggests the official term, so the new versions land in the same place.
- **The right text isn't enough.** For question 19, every approach found the rule (10 minutes), and none of them answered correctly. Normal search said "2 minutes"; the other two said "I don't know".
- **A right answer doesn't always come from the right text.** For question 1, multi-query never found the main rule. It answered from nearby sentences: "8 characters" (right) in two runs and "6 digits" (wrong) in the other.

### RAG-Fusion

- **It didn't beat multi-query here.** Compared with normal search, 2 answers were better, 3 were worse and 17 stayed the same.
- **It can push the right chunk down.** For question 11 (the pet's name), the right chunk was 1st in normal search. The new versions talked about "biometric identifiers" and "verification factors", so chunks on those topics appeared in more lists. The right chunk fell to 4th, just outside the 3 we keep.
- **Agreement only helps if the versions are good.** For question 3, "symbols and capital letters" became "standardized typography in official communication". The right chunk fell from 6th to 10th.
- **Keeping more chunks wouldn't beat normal search either.** With the best 5, both find 8 of 20. With the best 10, both find 9.
- **It did keep the prompt short:** 3 chunks instead of multi-query's 7 or 8. That didn't save time, because writing the versions takes longest.

The settings (top 10 from each search, keep 3) were chosen before seeing any scores, and were not changed afterwards.

## Ideas to test next

- **A better source of wording:** HyDE, because a made-up answer may sound more like the PDF than a question does. Also a larger LLM, or telling the LLM which terms the document uses.
- **More weight for the original question** in fusion, so weak versions can't outvote it. This needs new test questions, to be fair.
- **Hybrid search and re-ranking:** later, for chunks that rank 16th or lower today.
