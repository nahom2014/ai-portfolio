from pathlib import Path
import psycopg
import voyageai
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = "postgresql://hotel:localdev@localhost:5432/hotel"

POLICIES = Path("policies.txt").read_text(encoding="utf-8").splitlines()

client = voyageai.Client()
result = client.embed(POLICIES, model="voyage-4", input_type="document")

with psycopg.connect(DATABASE_URL) as conn:
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    # Start fresh each time, so running this twice doesn't save everything twice
    conn.execute("DROP TABLE IF EXISTS documents")
    conn.execute("""
        CREATE TABLE documents (
            id        serial PRIMARY KEY,
            content   text NOT NULL,
            embedding vector(1024) NOT NULL
        )
    """)
    for content, embedding in zip(POLICIES, result.embeddings):
        conn.execute(
            "INSERT INTO documents (content, embedding) VALUES (%s, %s::vector)",
            (content, str(embedding)),
        )
    conn.execute(
        "CREATE INDEX ON documents USING hnsw (embedding vector_cosine_ops)"
    )

print(f"Saved {len(POLICIES)} policies. Tokens used: {result.total_tokens}")