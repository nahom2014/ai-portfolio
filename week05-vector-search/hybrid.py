import re
import sys

import psycopg

from search import DATABASE_URL, search


def keyword_search(question: str) -> list[str]:
    # Put spaces around codes, so "HP-203はいくら" becomes "HP-203 はいくら"
    text = re.sub(r"([A-Za-z0-9-]+)", r" \1 ", question)
    with psycopg.connect(DATABASE_URL) as conn:
        rows = conn.execute(
            """
            WITH q AS (
                SELECT replace(plainto_tsquery('english', %s)::text, '&', '|')::tsquery AS words
            )
            SELECT content
            FROM documents, q
            WHERE to_tsvector('english', content) @@ words
            ORDER BY ts_rank(to_tsvector('english', content), words) DESC
            FETCH FIRST 1 ROW WITH TIES
            """,
            (text,),
        ).fetchall()
    return [content for (content,) in rows]


def combine(*ranked_lists: list[str]) -> list[tuple[str, float]]:
    """RRF: each list gives a text 1 / (60 + its position). Add up the points."""
    points: dict[str, float] = {}
    for ranked in ranked_lists:
        for position, content in enumerate(ranked, start=1):
            points[content] = points.get(content, 0) + 1 / (60 + position)
    return sorted(points.items(), key=lambda item: item[1], reverse=True)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit('Usage: uv run hybrid.py "your question"')
    question = sys.argv[1]

    by_meaning = [content for content, _ in search(question, limit=10)]
    by_keyword = keyword_search(question)

    print("Question:", question)
    print("\nMeaning only:")
    for content in by_meaning[:3]:
        print("  ", content)
    print("\nKeyword only:")
    for content in by_keyword or ["(nothing found)"]:
        print("  ", content)
    print("\nHybrid:")
    for content, score in combine(by_meaning, by_keyword)[:3]:
        print(f"  {score:.4f}  {content}")