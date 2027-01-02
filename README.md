# Talk to PDF: RAG from scratch

Ask questions about PDF documents. There is no LangChain and no vector database: chunking, storage and search are written by hand to show how RAG works.

```text
INDEXING (once)     PDF -> pages -> chunks -> vectors -> saved index
RETRIEVAL (always)  question -> vector -> cosine similarity -> top-K chunks
GENERATION (always) top-K chunks + question -> LLM -> answer
```

## Setup (Windows)

Needs Python 3.12. Run this in PowerShell, from the folder where you cloned this repo:

```powershell
cd talk-to-pdf
py -3.12 -m venv $HOME\.venvs\talk-to-pdf
$env:Path = "$HOME\.venvs\talk-to-pdf\Scripts;$env:Path"
python -m pip install -r requirements.txt
```

In each new terminal, run the `cd` and `$env:Path` lines again. The `$env:Path` line does the same job as `Activate.ps1`, but also works where PowerShell scripts are disabled.

In Command Prompt (the prompt doesn't start with `PS`), run this instead of the `$env:Path` line:

```bat
%USERPROFILE%\.venvs\talk-to-pdf\Scripts\activate.bat
```

If you see `No module named 'numpy'`, this step was skipped.

The virtual environment lives outside the project so that OneDrive doesn't sync it.

## Set up Ollama (needed for step 6)

[Ollama](https://ollama.com) runs the LLM on your computer, so there is no API key and your PDFs stay private. Steps 1-5 work without it.

**You need:** about 6 GB of free disk space (4 GB for Ollama, 2 GB for the model) and about 3 GB of free memory.

**1. Install Ollama.** Download it from [ollama.com/download](https://ollama.com/download), or run:

```powershell
winget install --id Ollama.Ollama -e
```

Ollama then runs in the background. If its window asks how to get started, choose to run locally. You can close the window.

**2. Download the model.** Open a **new** terminal, so that the `ollama` command is found:

```powershell
ollama pull llama3.2:3b
```

You can run this from any folder: Ollama chooses where to save the model. This is needed only once.

**3. Check that it works:**

```powershell
ollama list                      # should show llama3.2:3b
ollama run llama3.2:3b "Say hi"  # should reply
```

### Where the model is kept

| What | Where |
|---|---|
| LLM (2 GB) | `C:\Users\<you>\.ollama\models` |
| Embedding model from step 3 (64 MB) | `C:\Users\<you>\.cache\fastembed` |

Don't move or rename these files, and don't copy them into the project: they are far too big for Git.

To keep LLMs somewhere else, such as another drive, do this **before** downloading:

1. In Windows, search for *Edit environment variables for your account*.
2. Add a variable named `OLLAMA_MODELS` with a folder such as `D:\ollama-models`.
3. Quit Ollama from the system tray, then open it again from the Start menu.

### How the code uses it

```text
step6_generate.py  ->  http://localhost:11434/api/chat  ->  Ollama  ->  llama3.2:3b
```

`localhost` means this computer, and `11434` is Ollama's port. The code sends the model name and the prompt, and Ollama loads the model and sends back the answer.

To try another model, run `ollama pull <name>` and change `LLM_NAME` in `step6_generate.py`.

### If something goes wrong

| Problem | Fix |
|---|---|
| `ollama` is not recognized | Open a new terminal |
| `Can't reach Ollama` | Open the Ollama app from the Start menu |
| `model ... not found` | Run `ollama pull llama3.2:3b` |
| Answers are slow | Close other apps to free memory. The first answer is always the slowest |
| Need the disk space back | Run `ollama rm llama3.2:3b` |

## Run it one step at a time

Run these from the `talk-to-pdf` folder:

| Step | Command | What to look for |
|---|---|---|
| 1. Load | `python step1_load.py` | Is the text from the PDF readable? |
| 2. Chunk | `python step2_chunk.py` | Where are the cuts? What repeats between chunks? |
| 3. Embed | `python step3_embed.py` | Which sentences score close to the question? |
| 4. Store | `python step4_store.py` | How many vectors were saved? |
| 5. Retrieve | `python step5_retrieve.py` | Is the right chunk at #1? |
| 6. Generate | `python step6_generate.py` | Is the answer supported by the chunks? |
| 7. Multi-query | `python step7_multi_query.py` | Do the new versions find different pages? |
| 8. RAG-Fusion | `python step8_rag_fusion.py` | Which searches agree on the best chunks? |

Add `--debug` to step 6 to see the exact prompt the LLM receives. Add `--compare` to step 7 or 8 to see its answer next to the earlier approaches.

Embedding and generation both run on your computer. Each model is downloaded once.

## Results

Every approach answers the same 22 questions: see the [comparison](./talk-to-pdf/results/README.md).

| Approach | Right text found | Right answers |
|---|---|---|
| Normal search (steps 1-6) | 7 of 20 | 7 of 22 |
| [Multi-query](./docs/query-translation/1-multi-query.md) (step 7) | 8 of 20 | 9-10 of 22 |
| [RAG-Fusion](./docs/query-translation/2-rag-fusion.md) (step 8) | 6 of 20 | 8 of 22 |

To run the test yourself: `python evaluate.py normal`, and the same with `multi-query` or `rag-fusion`.

## The PDFs

- `NIST.SP.800-63b.pdf`: the main PDF, used for all results. [NIST SP 800-63B, Digital Identity Guidelines](https://doi.org/10.6028/NIST.SP.800-63b) by the US National Institute of Standards and Technology, not subject to copyright in the United States. NIST replaced it with a newer version in August 2025, so use it here for learning, not as security advice.
- `sample_handbook.pdf`: a 3-page made-up handbook, used in the first examples.

## Use your own PDF

Put it in `talk-to-pdf/data/` and run `python step4_store.py` again. Git ignores every PDF except the two above, so your documents are not published. Scanned PDFs contain images instead of text and need OCR first.

## Experiments

1. Ask `What is the capital of France?`. The answer isn't in the PDF, so why do you still get 3 chunks?
2. In `step2_chunk.py`, set `CHUNK_SIZE` to 150 and then 1000. Rebuild the index each time and ask the same questions.
3. Set `OVERLAP` to 0 and rebuild. Which sentences get cut in half?
4. In `step5_retrieve.py`, set `TOP_K` to 1 and then 5. When does extra context help, and when is it noise?

## Roadmap

- [x] Indexing: load, chunk, embed, store
- [x] Retrieval: cosine similarity, top-K
- [x] Generation: prompt + local LLM, "I don't know" when the answer isn't there
- [x] Evaluation: the same questions for every approach
- [x] Query translation: multi-query, RAG-Fusion
- [ ] Query translation: decomposition, IR-CoT, step-back, HyDE

## Tests

```powershell
python -m pytest -q
```
