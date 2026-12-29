import psycopg
import voyageai
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from hybrid import combine, keyword_search
from search import search

app = FastAPI()


class Match(BaseModel):
    content: str
    score: float
    similarity: float | None  # None: found only by keyword


@app.get("/search")
def search_policies(q: str = Query(min_length=1, max_length=200)) -> list[Match]:
    try:
        by_meaning = search(q, limit=10)
        by_keyword = keyword_search(q)
    except (psycopg.OperationalError, voyageai.error.VoyageError):
        raise HTTPException(status_code=503, detail="Search is unavailable right now")

    similarity = dict(by_meaning)
    ranked = combine([content for content, _ in by_meaning], by_keyword)
    return [
        Match(content=content, score=score, similarity=similarity.get(content))
        for content, score in ranked[:5]
    ]