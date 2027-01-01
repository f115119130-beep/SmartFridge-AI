from html import escape
from recipe_matcher import summary


def rag_view(data):
    if not isinstance(data, dict) or not data.get("recipes"):
        return ""
    lines = [
        "<h3>食譜來源 · knowledge/recipes.json</h3>",
        escape(data["method"]) + " · 分數只供排序",
    ]
    for i, r in enumerate(data["recipes"], 1):
        lines.append(f"""<details><summary>{i}　{escape(r["title"])}　·　{r["rank_score"]:.3f}</summary>
        <p>{escape(r["steps"])}</p><p>兩人份估算　{escape(summary(r["portions"]))}</p>""")
        for x in r["portions"]:
            lines.append(
                f"<p>{escape(x['name'])}　需要 {x['need']:g} {escape(x['unit'])}　庫存 {x['available']:g} {escape(x['unit'])}</p>"
            )
        lines.append("</details>")
    return "".join(lines)
