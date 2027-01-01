# Results: every approach, same questions

Each approach answers the same 22 questions about the same PDF, so they can be compared fairly. This page is updated each time a new approach is added.

## Comparison

| Approach | Right text found (of 20) | Answers: right / partly / wrong (of 22) | Chunks sent to the LLM | Time per question |
|---|---|---|---|---|
| [Normal search](./normal.md) (steps 1-6, before query translation) | 7 | 7 / 7 / 8 | 3.0 | 7 s |
| [Multi-query](./multi-query.md) (step 7) | 8 | 9-10 / 3 / 9-10 | 7.6 | 17 s |
| RAG-Fusion | | | | |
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
```

**Repeat runs:** the LLM can word an answer differently each time, so each approach was run 3 times. The right text found was identical in every run. Right answers were 7, 7, 7 for normal search and 10, 9, 10 for multi-query. The linked pages show the first run.

**Limits:** 22 questions is a small test, so a difference of one or two could be luck. The first 10 questions were also used while writing the multi-query prompt; the other 12 were new. The answer marks are a judgement, and were made by an AI assistant: read the answers and check them yourself.

## Normal search vs multi-query

| # | Question | Normal | Multi-query |
|---|---|---|---|
| 1 | How short can a password be? | wrong | **right in 2 of 3 runs** |
| 2 | Do people have to change their password every few months? | right | right |
| 3 | Can I force people to use symbols and capital letters? | wrong | wrong |
| 4 | What if someone keeps guessing the password? | partly | partly |
| 5 | Is getting a code by text message okay? | wrong | wrong |
| 6 | What happens when somebody loses their phone? | **partly** | wrong |
| 7 | Can I use my fingerprint to sign in? | wrong | wrong |
| 8 | How long before I have to log in again? | partly | partly |
| 9 | Can I copy and paste my password? | right | right |
| 10 | How should a website keep passwords safe in its database? | wrong | wrong |
| 11 | Can we ask for a pet's name as a security question? | right | right |
| 12 | Can we show people a reminder if they forget their password? | wrong | wrong |
| 13 | Can I put emojis or spaces in my password? | partly | partly |
| 14 | Should we block really common passwords? | right | right |
| 15 | Can we email people their login code? | **partly** | wrong |
| 16 | What is the longest password we should allow? | wrong | wrong |
| 17 | How long does a code sent by post stay valid? | right | right |
| 18 | How many times can a fingerprint fail before it gets blocked? | partly | **right** |
| 19 | How long do I have to approve a login on my phone? | wrong | wrong |
| 20 | Can people see what they are typing in the password box? | partly | **right** |
| 21 | How much does a security key cost? | right | right |
| 22 | Who won the 2022 World Cup? | right | right |

### What we learned

- **Multi-query helped a little:** 2 answers were better in every run, 1 was better in most runs, 2 were worse and 17 stayed the same. It took more than twice as long.
- **It didn't fix the main problem.** The PDF says "memorized secret", not "password". The word "password" is used mostly in an appendix (pages 78-79), so searches land there instead of on the rules. Our small LLM rarely suggests the official term, so the new versions land in the same place.
- **The right text isn't enough.** For question 19, both approaches found the rule (10 minutes). Normal search still answered "2 minutes", and multi-query said "I don't know". More chunks give a small model more to get lost in.
- **A right answer doesn't always come from the right text.** For question 1, multi-query never found the main rule. It answered from nearby sentences: "8 characters" (right) in two runs and "6 digits" (wrong) in the other.

### Ideas to test next

- **RAG-Fusion:** send only the best few chunks instead of 7 or 8.
- **HyDE:** a made-up answer may sound more like the PDF than a question does.
- **Hybrid search and re-ranking:** later, for chunks that rank 16th to 96th today.
