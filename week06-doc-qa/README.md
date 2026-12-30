# 設計書 Q&A Bot

Answers questions about design documents (Word and PDF) and shows which section each answer came
from. If the documents don't have the answer, it says so.

Built with Python, the Claude API, Voyage AI embeddings, PostgreSQL + pgvector, and Streamlit.

![Chat page with answers and sources](screenshot.png)

## How it works (RAG)

```
PREPARE (when a document is added)
Word / PDF ──► text ──► one chunk per section ──► Voyage AI ──► PostgreSQL + pgvector

ANSWER (every question)
question ──► find the 5 closest sections ──► Claude reads them ──► answer + source
```

| File | Job |
|---|---|
| `read_docs.py` | Gets the text, headings, and tables from Word and PDF files |
| `chunks.py` | Splits documents by section. Long sections are cut at 。 with one sentence of overlap |
| `load.py` | Saves the chunks and their embeddings |
| `search.py` | Finds the closest sections |
| `ask.py` | Claude answers from those sections |
| `app.py` | Web page: upload documents and ask questions |
| `check.py` | Tests the bot with 20 questions, and measures cost and time |
| `judge.py` | A stronger Claude model grades the meaning of each answer |

## How it avoids wrong answers

- Claude is told to use only the sections it receives, and to say when the answer is not there.
- Claude returns section **numbers**, and the code looks up the file names, so it cannot invent a source.
- The page shows the original text, so people can check the answer.

## Results

The first 10 questions were used to improve the bot:

| Version | Fact and source | Language of the answer |
|---|---|---|
| Before the language fix | 10/10 | 8/10 |
| Claude names the question's language first | 10/10 | 10/10 |

Then I added 10 harder questions that were never used to improve it. In two runs, the bot scored
9/10 and 10/10 (**19/20**). Nothing changed between the runs: the model's answers vary, so one run is not enough.

The model costs about $0.01 for 100 questions, and one answer takes about 1 second.

`check.py` looks for the right words, source, and language. `judge.py` checks the meaning.


## Run it

You need Docker, [uv](https://docs.astral.sh/uv/), and API keys for
[Claude](https://platform.claude.com/) and [Voyage AI](https://www.voyageai.com/).

```bash
echo "VOYAGE_API_KEY=your-key-here" > .env
echo "ANTHROPIC_API_KEY=your-key-here" >> .env
docker compose up -d --wait
uv run load.py
uv run streamlit run app.py
```

Open http://localhost:8501. To run the test: `uv run check.py`.

The documents in `docs` are made up. Use only made-up or public documents, because the text is sent
to Voyage AI and Claude.

## Known limitations

- **Each question is answered on its own.** The bot does not remember earlier questions.
- **Scanned PDFs do not work**, because they contain pictures and not text.
- **PDF headings are guessed** from numbers such as "2. バックアップ".
- **Adding a document reloads all of them**, which would be slow with many files.
- **The test is small:** 20 questions about 4 short documents.

## What I learned

- **RAG means Retrieval, Augmented, Generation.** The program finds the closest chunks in the
  database with vector search, adds them to the question, and Claude writes the answer from them.
- **A test only finds what it checks.** My test showed 10/10, but two answers were in the wrong
  language. I added a language check, then made Claude name the question's language before
  answering. That fixed both.
- **A bot should show its source.** The user can see what the answer is based on, and open the
  file to check the details.