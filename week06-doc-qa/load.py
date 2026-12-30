import psycopg
import voyageai
from dotenv import load_dotenv

from chunks import make_chunks
from read_docs import list_documents

load_dotenv()

DATABASE_URL = "postgresql://docqa:localdev@localhost:5433/docqa"

chunks = [chunk for path in list_documents() for chunk in make_chunks(path)]

# Include the file name and heading, because they help the search too
texts = [f"{chunk.source} {chunk.section}\n{chunk.text}" for chunk in chunks]
result = voyageai.Client().embed(texts, model="voyage-4", input_type="document")

with psycopg.connect(DATABASE_URL) as conn:
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    # Start fresh each time, so old versions of the documents don't stay
    conn.execute("DROP TABLE IF EXISTS chunks")
    conn.execute("""
        CREATE TABLE chunks (
            id        serial PRIMARY KEY,
            source    text NOT NULL,
            section   text NOT NULL,
            content   text NOT NULL,
            embedding vector(1024) NOT NULL
        )
    """)
    for chunk, embedding in zip(chunks, result.embeddings):
        conn.execute(
            "INSERT INTO chunks (source, section, content, embedding) VALUES (%s, %s, %s, %s::vector)",
            (chunk.source, chunk.section, chunk.text, str(embedding)),
        )
    conn.execute("CREATE INDEX ON chunks USING hnsw (embedding vector_cosine_ops)")

print(f"Saved {len(chunks)} chunks. Tokens used: {result.total_tokens}")