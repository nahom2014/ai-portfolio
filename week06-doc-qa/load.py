import tempfile
import unicodedata
from pathlib import Path

import psycopg
import voyageai
from dotenv import load_dotenv

from chunks import make_chunks
from read_docs import list_documents

load_dotenv()

DATABASE_URL = "postgresql://docqa:localdev@localhost:5433/docqa"


def load_documents() -> int:
    """Read every file in docs and save its chunks. Returns the number of chunks."""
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
    return len(chunks)


def loaded_documents() -> list[tuple[str, int]]:
    """The files in the database, with the number of chunks in each."""
    with psycopg.connect(DATABASE_URL) as conn:
        return conn.execute(
            "SELECT source, count(*) FROM chunks GROUP BY source ORDER BY source"
        ).fetchall()


def add_document(name: str, data: bytes) -> str | None:
    """Save the file in docs and reload everything. Returns an error message, or None."""
    name = unicodedata.normalize("NFC", Path(name).name)
    # Check the file in a temporary folder first, so a bad file never reaches docs
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / name
        path.write_bytes(data)
        try:
            chunks = make_chunks(path)
        except Exception:
            return "This file could not be read. Is it a real Word or PDF file?"
    if not chunks:
        return "No text was found. A scanned PDF has only pictures, so it cannot be read."

    (Path("docs") / name).write_bytes(data)
    try:
        load_documents()
    except voyageai.error.RateLimitError:
        return "Voyage's limit was reached. Wait a minute, then add the file again."
    return None


if __name__ == "__main__":
    print(f"Saved {load_documents()} chunks.")