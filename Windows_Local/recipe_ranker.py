import re, math
from collections import Counter


def sparse(docs, q):
    def features(s):
        s = re.sub(r"\W", "", s)
        return Counter(list(s) + [s[i : i + 2] for i in range(len(s) - 1)])

    rows = [features(d) for d in docs]
    df = Counter(t for r in rows for t in r)

    def weight(r):
        return {k: v * math.log(1 + len(rows) / (1 + df[k])) for k, v in r.items()}

    query = weight(features(q))

    def score(d):
        v = weight(d)
        return sum(x * query.get(k, 0) for k, x in v.items()) / (
            math.sqrt(
                sum(x * x for x in v.values()) * sum(x * x for x in query.values())
            )
            or 1
        )

    return [score(r) for r in rows]
