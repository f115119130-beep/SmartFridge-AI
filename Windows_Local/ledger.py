"""Read confirmed stock changes without sending inventory to an AI service."""

from contextlib import closing
from datetime import datetime, timedelta, timezone
from html import escape
import sqlite3
import engine as e


def history(query="", mode="入庫", period="全部時間", offset=480):
    try:
        offset = int(offset)
        if not -720 <= offset <= 840:
            offset = 480
    except (ValueError, TypeError):
        offset = 480
    zone = timezone(timedelta(minutes=offset))
    today = datetime.now(zone).date()
    days = {"今天": 1, "近 7 天": 7, "近 30 天": 30}.get(period)
    query = e.tw((query or "").strip())[:80]
    where = ["instr(name,?)>0"]
    args = [query]
    if mode in ("入庫", "扣除", "調整"):
        where.append("kind=?")
        args.append(mode)
    if days:
        midnight = datetime.combine(today, datetime.min.time(), zone)
        where.append("at>=? AND at<?")
        args.extend(
            [
                (midnight - timedelta(days=days - 1)).timestamp(),
                (midnight + timedelta(days=1)).timestamp(),
            ]
        )
    try:
        with closing(sqlite3.connect(e.DB)) as c, c:
            e.schema(c)
            rows = c.execute(
                "SELECT batch,at,name,unit,delta,balance,kind FROM movements WHERE "
                + " AND ".join(where)
                + " ORDER BY batch DESC,id ASC",
                args,
            ).fetchall()
            any_rows = c.execute("SELECT 1 FROM movements LIMIT 1").fetchone()
    except sqlite3.Error:
        return '<div class="empty-ledger">目前讀不到紀錄，請確認資料庫權限後再按「重新整理」。</div>'
    if not rows:
        if any_rows:
            return '<div class="empty-ledger"><b>找不到符合條件的紀錄</b>試著清除食材名稱，或改選「全部異動」和「全部時間」。</div>'
        return '<div class="empty-ledger"><b>還沒有已確認的紀錄</b>回到「和小冰聊天」，輸入「新增三顆雞蛋」，再按「確認變更」。<br>舊版庫存會保留，從升級後的第一筆變更開始記錄。</div>'
    batches = len({r[0] for r in rows})
    foods = len({r[2] for r in rows})
    tz = f"UTC{'+' if offset >= 0 else '−'}{abs(offset) // 60:02}:{abs(offset) % 60:02}"
    html = [
        f'<div class="ledger-top"><strong>{batches} 批 · {foods} 種食材</strong><span>{len(rows)} 筆明細　{tz}</span></div>'
    ]
    previous = None
    for batch, at, name, unit, delta, balance, kind in rows:
        if batch != previous:
            if previous is not None:
                html.append("</section>")
            previous = batch
            dt = datetime.fromtimestamp(at, zone)
            day = (
                "今天"
                if dt.date() == today
                else ("昨天" if dt.date() == today - timedelta(days=1) else "")
            )
            html.append(
                f'<section class="lb"><header>{day} {dt:%Y/%m/%d　%H:%M:%S}<span>第 {batch} 批</span></header>'
            )
        color = "more" if delta > 0 else "less"
        u = escape(unit)
        before = round(balance - delta, 3)
        html.append(
            f'<div class="lr"><strong>{escape(name)}</strong><b class="{color}">{escape(kind)}　{delta:+g} {u}</b><span>庫存 {before:g} → {balance:g} {u}</span></div>'
        )
    return "".join(html) + "</section>"
