from config import LIVE, MODEL, KEY, knowledge
from rules_view import rules_view, RULES
from tool_schemas import TOOLS, FUNCTIONS
from prompt_loader import load
from html import escape
import os


def info():
    parts = [
        '<div class="monitor"><h3>模型與工具</h3><p>'
        + (
            "已設定金鑰，連線狀態須另測試"
            if KEY
            else "離線模式 · 明確的庫存指令由文字規則直接處理"
        )
        + "</p>"
    ]
    for model, group in [(LIVE, FUNCTIONS), (MODEL, TOOLS)]:
        parts.append("<section><h4>" + escape(model) + "</h4>")
        for f in group:
            args = ", ".join(f.get("parameters", {}).get("required", []))
            parts.append(
                f"<p><b>{f['name']}({args})</b>　{escape(f['description'])}</p>"
            )
        parts.append("</section>")
    mode = (
        "選用語意向量，失敗時退回 TF-IDF"
        if KEY and os.getenv("USE_EMBEDDINGS") == "1"
        else "本機 TF-IDF"
    )
    parts.append(
        f"<h3>食譜檢索 · {len(knowledge('recipes.json'))} 道</h3><p>{mode}，搭配食材命中與庫存排序。用量為兩人份示例估算。</p>"
    )
    parts.append("<h3>庫存檢查規則</h3>" + rules_view(RULES) + "<h3>模型提示詞</h3>")
    for n in ("system", "live_voice", "vision", "recipe"):
        parts.append(
            f"<details><summary>{n}_prompt.md</summary><pre>{escape(load(n))}</pre></details>"
        )
    return "".join(parts) + "</div>"
