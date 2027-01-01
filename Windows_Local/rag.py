import os, httpx, sqlite3
from recipe_matcher import compare
from recipe_ranker import sparse


def search(book, q, items, key="", limit=3, *, dense):
    docs = [" ".join([r["title"], *r["needs"], r["tag"], r["steps"]]) for r in book]
    method = "本機 TF-IDF"
    scores = sparse(docs, q)
    if key and os.getenv("USE_EMBEDDINGS", "0") == "1":
        try:
            sem = dense(docs, q, key)
            scores = [0.7 * a + 0.3 * b for a, b in zip(sem, scores)]
            method = "Gemini Embedding + TF-IDF"
        except (httpx.HTTPError, ValueError, TypeError, KeyError, sqlite3.Error):
            method += "（向量服務未成功）"
    have = {i["name"] for i in items}
    rows = []
    for r, score in zip(book, scores):
        needs = r["needs"]
        missing = [n for n in needs if n not in have]
        score += (
            0.25 * (1 - len(missing) / len(needs))
            + 0.25 * sum(n in q for n in needs) / len(needs)
            + int(r["title"] in q)
        )
        rows.append(
            dict(
                r,
                missing=missing,
                rank_score=round(score, 4),
                portions=compare(r, items),
            )
        )
    rows.sort(key=lambda x: -x["rank_score"])
    return dict(method=method, recipes=rows[:limit])
