from recipe_matcher import compare
from unit_converter import name_of


def lookup(name, text, items, book, key, search):
    if name == "inventory":
        return {"items": [i for i in items if name_of(text) in i["name"]]}
    if name == "recipes":
        return search(book, text, items, key, 3)
    if name == "missing":
        match = next((r for r in book if r["title"] == text), None)
        if not match:
            return {"error": "請先查食譜名稱"}
        return dict(
            missing=[
                n
                for n in match["needs"]
                if n not in {name_of(i["name"]) for i in items}
            ],
            portions=compare(match, items),
        )
    return {"error": "不支援此工具"}
