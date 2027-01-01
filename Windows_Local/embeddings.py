import math, httpx, os, hashlib, json, sqlite3
from contextlib import closing

BASE = "https://generativelanguage.googleapis.com/v1beta/models/"


def cosine(a, b):
    if len(a) != len(b):
        raise ValueError("vector length")
    norm = math.sqrt(sum(x * x for x in a) * sum(x * x for x in b))
    if not norm:
        raise ValueError("empty vector")
    return sum(x * y for x, y in zip(a, b)) / norm


def embed(texts, key, model):
    payload = [
        dict(model="models/" + model, content={"parts": [{"text": t}]}) for t in texts
    ]
    r = httpx.post(
        BASE + model + ":batchEmbedContents",
        json={"requests": payload},
        headers={"x-goog-api-key": key},
        timeout=12,
    )
    r.raise_for_status()
    vectors = [v["values"] for v in r.json()["embeddings"]]
    if len(vectors) != len(texts):
        raise ValueError("missing vector")
    return vectors


def dense(docs, q, key, CACHE, embed):
    model = os.getenv("GEMINI_EMBED_MODEL", "gemini-embedding-001").removeprefix(
        "models/"
    )
    token = hashlib.sha256(json.dumps([model, docs]).encode()).hexdigest()
    with closing(sqlite3.connect(CACHE)) as c, c:
        c.execute("create table if not exists embeddings(k text primary key,v text)")
        row = c.execute("select v from embeddings where k=?", (token,)).fetchone()
        if row:
            vs = json.loads(row[0])
        else:
            vs = embed(docs, key, model)
            c.execute(
                "insert or replace into embeddings values(?,?)", (token, json.dumps(vs))
            )
    query = embed([q], key, model)[0]
    return [cosine(v, query) for v in vs]
