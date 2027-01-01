import re
from unit_converter import name_of, measure


class Rejected(ValueError):
    def __init__(self, rule, message):
        super().__init__(message)
        self.rule = rule


def normalize(row):
    if not isinstance(row, dict) or any(
        not isinstance(row.get(k), str)
        or not re.fullmatch("[A-Za-z0-9一-鿿 ]{1,25}", row[k])
        or not row[k].strip()
        for k in ("name", "unit")
    ):
        raise Rejected("R01", "請核對食材名稱和單位。")
    q = row.get("delta")

    def check(x):
        if type(x) not in (int, float) or not 0 < abs(x) <= 100000 or x != round(x, 3):
            raise Rejected("R02", "請核對數量，最多三位小數，換算後不能超過十萬。")

    check(q)
    u, q = measure(row["unit"].strip(), q)
    check(q)
    return dict(name=name_of(row["name"].strip()), unit=u, delta=q)


def validate(rows, items):
    if not isinstance(rows, list) or not rows:
        raise Rejected("R01", "缺少有效食材。")
    balances = {(r["name"], r["unit"]): r["qty"] for r in items}
    changes = [normalize(x) for x in rows]
    for x in changes:
        n, u = x["name"], x["unit"]
        have = balances.get((n, u), 0)
        after = round(have + x["delta"], 3)
        if after < 0:
            if (n, u) not in balances and any(key[0] == n for key in balances):
                raise Rejected("R03", f"{n} 的單位不同，請先查看冰箱並核對包裝容量。")
            raise Rejected(
                "R04",
                f"{n} 庫存不足，目前有 {have:g} {u}，無法扣除 {-x['delta']:g} {u}。請修正數量。",
            )
        balances[n, u] = after
    return changes
