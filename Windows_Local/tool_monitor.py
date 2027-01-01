from html import escape
from rules_view import rules_view
from rag_view import rag_view
import json


def events(rows, compact=False):
    parts = [
        '<div class="monitor"><h3>'
        + ("本輪執行" if compact else "最近 10 筆 · 最新在上")
        + "</h3>"
    ]
    if not rows:
        parts.append("<p>送出訊息後，這裡會顯示實際執行的工具與檢查結果。</p>")
    for r in reversed(rows):
        source = escape(r.get("source") or "系統")
        title = escape(str(r["tool"]))
        status = r.get("status") or (
            "失敗"
            if isinstance(r["result"], dict) and "error" in r["result"]
            else "完成"
        )
        if (
            isinstance(r["result"], dict)
            and r["result"].get("status") == "pending_confirmation"
        ):
            status = "待確認"
        timing = "" if r.get("ms") is None else f" · {r['ms']:g} ms"
        model = " · " + escape(r["model"]) if r.get("model") else ""
        parts.append(
            f"<section><small>{source}{timing}{model}</small><h4>{title}　<span>{status}</span></h4>"
        )
        if r.get("args"):
            parts.append("<p>" + escape(str(r["args"])) + "</p>")
        if r.get("rules"):
            parts.append(rules_view(r["rules"]))
        if "written" in r:
            parts.append(
                "<b>"
                + ("已儲存庫存與紀錄" if r["written"] else "本次未寫入庫存")
                + "</b>"
            )
        parts.append(rag_view(r["result"]))
        if not compact:
            parts.append(
                "<details><summary>查看參數與結果</summary><pre>"
                + escape(json.dumps(r, ensure_ascii=False, indent=2))
                + "</pre></details>"
            )
        parts.append("</section>")
    return "".join(parts) + "</div>"
