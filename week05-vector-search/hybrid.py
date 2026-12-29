import re
import sys

import psycopg

from search import DATABASE_URL, search


def keyword_search(question: str) -> list[str]:
    """Find texts with the exact codes in the question, such as HP-302."""
    codes = re.findall(r"[A-Za-z]+-[0-9]+", question)
    if not codes:
        return []
    # (?![0-9]) means "no digit after it", so HP-30 does not match HP-302
    patterns = [f"{code}(?![0-9])" for code in codes]
    with psycopg.connect(DATABASE_URL) as conn:
        rows = conn.execute(
            "SELECT content FROM documents WHERE content ~* ANY(%s) ORDER BY id",
            (patterns,),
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