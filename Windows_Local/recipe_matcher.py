from unit_converter import measure, name_of


def compare(recipe, items, servings=2):
    result = []
    for a in recipe.get("ingredients", []):
        n = a["name"]
        u, need = measure(a["unit"], a["qty"] * servings / recipe["servings"])
        stock = [
            measure(i.get("unit", ""), i.get("qty", 0))
            for i in items
            if name_of(i["name"]) == n
        ]
        have = sum(q for unit, q in stock if unit == u)
        gap = round(max(0, need - have), 3)
        result.append(
            dict(
                name=n,
                unit=u,
                need=round(need, 3),
                available=round(have, 3),
                shortage=None if gap and any(unit != u for unit, q in stock) else gap,
            )
        )
    return result


def summary(rows):
    return (
        "、".join(
            x["name"]
            + (
                "（單位待核對）"
                if x["shortage"] is None
                else f" {x['shortage']:g} {x['unit']}"
            )
            for x in rows
            if x["shortage"] != 0
        )
        or "主要食材足夠"
    )
