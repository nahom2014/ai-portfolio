import sys

import psycopg
import voyageai
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = "postgresql://hotel:localdev@localhost:5432/hotel"

client = voyageai.Client()


def search(question: str, limit: int = 3) -> list[tuple[str, float]]:
    result = client.embed([question], model="voyage-4", input_type="query")
    embedding = str(result.embeddings[0])
    with psycopg.connect(DATABASE_URL) as conn:
        return conn.execute(
            """
            SELECT content, 1 - (embedding <=> %s::vector) AS similarity
            FROM documents
            ORDER BY embedding <=> %s::vector
            LIMIT %s
            """,
            (embedding, embedding, limit),
        ).fetchall()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit('Usage: uv run search.py "your question"')
    question = sys.argv[1]
    print("Question:", question)
    for content, similarity in search(question):
        print(f"{similarity:.3f}  {content}")