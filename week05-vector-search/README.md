# Hotel Policy Search

Finds the right hotel policy by meaning, even when the question uses different words or another
language. For example, "Can I bring my dog?" finds "Pets are welcome in Family rooms".

Built with Python, PostgreSQL + pgvector, Voyage AI embeddings, and FastAPI.

## How it works

```
policies.txt ──► Voyage AI (text to 1,024 numbers) ──► PostgreSQL + pgvector

question ──┬──► meaning search (cosine distance, HNSW index) ──┐
           └──► exact code search (such as HP-302) ────────────┴──► combine (RRF) ──► top 5
```

## Results

`check.py` asks 10 questions in English, Japanese, and Hindi, and checks which policy comes first.

| Version | Right policy in 1st place |
|---|---|
| Meaning search only | 9/10 |
| Hybrid, matching any keyword | 8/10 |
| Hybrid, matching only codes | 9/10 (10/10 in the top 3) |

Matching any keyword made the search worse. "Where can I leave my bags?" found "The shuttle bus
leaves every 30 minutes", so keyword search is now used only for codes.

## Run it

You need Docker, [uv](https://docs.astral.sh/uv/), and a [Voyage AI](https://www.voyageai.com/) API key.

```bash
echo "VOYAGE_API_KEY=your-key-here" > .env
docker compose up -d --wait
uv run load.py
uv run uvicorn api:app
```

Open http://localhost:8000/docs and try `GET /search`. To run the test: `uv run check.py`.

## Known limitations

- The search always returns results, even when no policy answers the question.
- The test has only 10 questions, so the scores are a rough guide.