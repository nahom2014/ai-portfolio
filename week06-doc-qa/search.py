import sys
from dataclasses import dataclass

import psycopg
import voyageai
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = "postgresql://docqa:localdev@localhost:5433/docqa"

client = voyageai.Client()


@dataclass
class Found:
    source: str
    section: str
    content: str
    similarity: float


def embed_questions(questions: list[str]) -> list[str]:
    """One Voyage request for all the questions."""
    result = client.embed(questions, model="voyage-4", input_type="query")
    return [str(embedding) for embedding in result.embeddings]


def search_by_embedding(embedding: str, limit: int = 5) -> list[Found]:
    with psycopg.connect(DATABASE_URL) as conn:
        rows = conn.execute(
            """
            SELECT source, section, content, 1 - (embedding <=> %s::vector) AS similarity
            FROM chunks
            ORDER BY embedding <=> %s::vector
            LIMIT %s
            """,
            (embedding, embedding, limit),
        ).fetchall()
    return [Found(*row) for row in rows]


def search(question: str, limit: int = 5) -> list[Found]:
    return search_by_embedding(embed_questions([question])[0], limit)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit('Usage: uv run search.py "your question"')
    print("Question:", sys.argv[1])
    for found in search(sys.argv[1]):
        print(f"{found.similarity:.3f}  [{found.source} / {found.section}]")