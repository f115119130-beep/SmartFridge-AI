import stock
import time
from zh_tw import tw, fields
import os, re, json, sqlite3, base64, io
from pathlib import Path
from contextlib import closing
import httpx
from assistant_core import agent, search, note
from PIL import Image, ImageOps
from dotenv import load_dotenv

from config import ROOT, MODEL, KEY
from unit_converter import measure, name_of
from validation import validate, Rejected
from prompt_loader import load
from latency import perf_counter, elapsed
from recipe_matcher import summary

DB = ROOT / "pantry.sqlite"
BOOK = json.loads((ROOT / "knowledge/recipes.json").read_text(encoding="utf8"))
HOME = ["查看冰箱", "新增食材", "扣除食材", "推薦晚餐"]
CONF = ["確認變更", "修改數量", "取消變更"]


def schema(c):
    c.execute("""CREATE TABLE IF NOT EXISTS movements(
        id INTEGER PRIMARY KEY, batch INTEGER, at INTEGER, name TEXT,
        unit TEXT, delta REAL, balance REAL, kind TEXT)""")


def canonical(items):
    # Older databases can contain the same food in two different scripts.
    merged = {}
    for row in items:
        u, q = measure(tw(row["unit"]), row["qty"])
        row = dict(row, qty=q)
        key = name_of(tw(row["name"])), u
        if key in merged:
            merged[key]["qty"] = round(merged[key]["qty"] + row["qty"], 3)
        else:
            merged[key] = dict(row, name=key[0], unit=key[1])
    return list(merged.values())


def store(delta=None, version=None, adjust=False):
    with closing(sqlite3.connect(DB)) as c, c:
        c.execute("begin immediate")
        c.execute("create table if not exists pantry(v integer, body text)")
        v, items = c.execute("select * from pantry").fetchone() or (0, [])
        if isinstance(items, str):
            items = json.loads(items)
        items = canonical(items)
        if delta:
            schema(c)
            at = int(time.time())
            if version != v:
                raise ValueError("庫存已更新，請重新核對後再提出變更。")
            for x in validate(delta, items):
                n, u, q = tw(x["name"]), tw(x["unit"]), x["delta"]
                if (
                    not all(
                        isinstance(t, str)
                        and re.fullmatch(r"[A-Za-z0-9一-鿿 ]{1,25}", t)
                        and t.strip()
                        for t in [n, u]
                    )
                    or type(q) not in (int, float)
                    or not 0 < abs(q) <= 100000
                    or q != round(q, 3)
                ):
                    raise ValueError("請核對食材、數量和單位。")
                r = next((i for i in items if (i["name"], i["unit"]) == (n, u)), None)
                if not r:
                    r = dict(name=n, unit=u, qty=0)
                    items.append(r)
                r["qty"] = round(r["qty"] + q, 3)
                if r["qty"] < 0:
                    raise ValueError(n + " 庫存不足或單位不同，請核對。")
                kind = "調整" if adjust else ("入庫" if q > 0 else "扣除")
                c.execute(
                    "INSERT INTO movements(batch,at,name,unit,delta,balance,kind) VALUES (?,?,?,?,?,?,?)",
                    (v + 1, at, n, u, q, r["qty"], kind),
                )
                if not r["qty"]:
                    items.remove(r)
            c.execute("delete from pantry")
            v += 1
            c.execute("insert into pantry values(?,?)", (v, json.dumps(items)))
        return v, items


def show(items):
    return (
        "、".join(f"{i['name']} {i['qty']:g} {i['unit']}" for i in items)
        or "冰箱目前是空的。"
    )


def photo(path):
    with Image.open(path) as im:
        if im.format not in ("JPEG", "PNG", "WEBP") or im.width * im.height > 30000000:
            raise ValueError("請選擇較小的 JPG、PNG 或 WebP。")
        im.thumbnail((1440, 1440))
        buf = io.BytesIO()
        ImageOps.exif_transpose(im).convert("RGB").save(buf, "JPEG", quality=87)
        return base64.b64encode(buf.getvalue()).decode()


PROMPT = load("system") + "\n" + load("recipe")


def ask(ctx, pic):
    parts = [dict(text=json.dumps(ctx, ensure_ascii=False))]
    if pic:
        parts.append({"inline_data": {"mime_type": "image/jpeg", "data": pic}})
    r = httpx.post(
        "https://generativelanguage.googleapis.com/v1beta/models/"
        + MODEL
        + ":generateContent",
        headers={"x-goog-api-key": KEY},
        timeout=45,
        json={
            "system_instruction": {
                "parts": [{"text": PROMPT + ("\n" + load("vision") if pic else "")}]
            },
            "contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseMimeType": "application/json"},
        },
    )
    if r.status_code != 200:
        raise ValueError(f"Gemini 回應 {r.status_code}，請檢查金鑰、模型和配額後重試。")
    return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])


def details(changes):
    return "".join(f"\n\n{x['name']} {x['delta']:+g} {x['unit']}" for x in changes)


def respond(s, t, path=None, approve=False):
    t = tw(t)
    v, items = store()
    p = s.get("pending")
    if path:
        s["pic"] = photo(path)
    if approve and p:
        note(
            s,
            "版本核對",
            dict(current=v, expected=p["version"]),
            rules=["R06"],
            status="通過" if v == p["version"] else "阻止",
        )
        if p["version"] != v:
            s.pop("pending")
            return "庫存已更新，原提案已失效，請重新提出。", HOME
        _, items = store(p["changes"], p["version"], p.get("adjust", False))
        note(
            s,
            "確認寫入",
            p["changes"],
            written=True,
            rules=["R05", "R06", "R07"],
            status="已寫入",
        )
        s.pop("pending")
        if p.get("follow"):
            r = search(BOOK, p["follow"], items, limit=2)["recipes"]
            note(s, "扣除後推薦", r)
            return "已更新。" + show(items) + "\n\n料理建議（請另核對份量）" + "".join(
                "\n\n" + x["title"] + " · 缺料：" + ("、".join(x["missing"]) or "無")
                for x in r
            ), [x["title"] for x in r] + ["查看冰箱"]
        return "已更新。" + show(items) + "\n\n到上方「入庫紀錄」可查看這次變更。", HOME
    if p and t.strip("。！ ") in ("取消變更", "取消", "取消操作", "不要了"):
        note(s, "取消提案", {}, written=False, status="已取消")
    if t == "取消變更":
        s.pop("pending", None)
        return "已取消，庫存未變更。", HOME
    if not path and t.strip("。！ ") in ("取消", "取消操作", "不要了") and p:
        s.pop("pending", None)
        return "沒有寫入，已取消。", HOME
    if p and t.strip("。！ ") in ("確認", "確認新增", "確認扣除", "確定", "確認變更"):
        return "請核對後按「確認變更」才會寫入。" + details(p["changes"]), CONF
    if t == "怎麼拍照辨識？":
        return (
            "按輸入框的附件按鈕選一張食材照片，再送出問題。後續可直接問「這些能煮什麼？」",
            HOME,
        )
    if t == "修改數量" and p:
        return "請告訴我要修改哪一項，例如「雞蛋改成五顆」。", ["取消變更"]
    if t == "確認變更":
        return (
            "請點下方確認按鈕完成寫入。" if p else "目前沒有待確認項目。",
            CONF if p else HOME,
        )
    hist = s.get("history", [])[-16:]

    if (
        not path
        and re.search("昨天|前天|上週", t)
        and re.search("吃完|喝完|用完|扣掉|移除", t)
    ):
        return (
            "庫存按名稱和單位合計，無法指定購買日。請分開說明新增項目及要扣除的數量。",
            CONF if p else HOME,
        )
    follow = (
        None
        if path
        else re.fullmatch(
            r"(.+?)[，,]再(.+(?:煮什麼|吃什麼|推薦料理|推薦晚餐))[。？?]?", t
        )
    )
    local = None if path else stock.parse(follow[1] if follow else t, items, p)
    if follow and (not local or local[0] != "提案"):
        local = None
    if local:
        action, data = local
        if action == "查詢":
            data = name_of(data)
        if action == "查詢":
            hits = [x for x in items if data in x["name"]]
            note(
                s,
                "inventory",
                dict(query=data, items=hits),
                source="文字規則",
                args=dict(query=data),
            )
            text = show(hits) if hits or not data else "沒有找到「" + data + "」。"
            if p:
                text += "\n\n尚未確認的變更" + details(p["changes"])
            return text, CONF if p else ["新增食材", "扣除食材", "修改庫存", "推薦晚餐"]
        if action == "提示":
            note(s, "核對輸入", data, status="待釐清")
            return data, ["取消變更"] if p else HOME
        if p and p["version"] != v:
            s.pop("pending", None)
            return "庫存已更新，請重新提出變更。", HOME
        result = dict(changes=data)
    elif KEY:
        started = perf_counter()
        result = agent(
            s,
            dict(history=hist, inventory=items, pending=p, message=t),
            s.get("pic"),
            KEY,
            MODEL,
            BOOK,
            ask,
        )
        note(
            s,
            "模型回答",
            dict(image=bool(s.get("pic"))),
            model=MODEL,
            ms=elapsed(started),
            source="圖文流程",
        )
    elif path:
        return "照片已載入。請設定 Gemini 金鑰並重啟，才能分析照片。", HOME
    elif (
        re.search("缺|能煮|怎麼煮|可以煮|食譜", t)
        or "推薦" in t
        or "料理" in t
        or "晚餐" in t
        or any(r["title"] == t for r in BOOK)
    ):
        started = perf_counter()
        data = search(BOOK, t, items)
        recipes = data["recipes"]
        note(
            s,
            "離線食譜",
            data,
            ms=elapsed(started),
            args=dict(query=t),
            source="本機檢索",
        )
        return "\n\n".join(
            f"**{r['title']}** · {r['minutes']} 分鐘　{'、'.join(r['needs'])}\n\n{r['steps']}\n\n兩人份估算 · {summary(r['portions'])}"
            for r in recipes[:2]
        ), [r["title"] for r in recipes[2:]]
    else:
        return "請說明食材、數量及單位，例如「新增三顆雞蛋」或「用掉兩顆雞蛋」。", (
            ["取消變更"] if p else HOME
        )
    result = fields(result)
    changes = result.get("changes")
    if changes:
        try:
            changes = validate(changes, items)
        except Rejected as err:
            note(
                s, "驗證失敗", str(err), rules=[err.rule], status="阻止", written=False
            )
            return str(err), (["取消變更"] if p else HOME)
        lines = [f"{x['name']} {x['delta']:+g} {x['unit']}" for x in changes]
        note(
            s,
            "提案未寫入",
            changes,
            rules=["R01", "R02", "R03", "R04", "R05"],
            status="待確認",
            written=False,
        )
        s["pending"] = dict(version=v, changes=changes)
        if (
            p
            and p.get("adjust")
            or not p
            and re.search("改成|改為|改到|調成|修正為|調整為", t)
        ):
            s["pending"]["adjust"] = True
        if follow and local:
            s["pending"]["follow"] = follow[2]
        return "請確認以下變更，尚未寫入。\n\n" + "\n\n".join(lines), CONF
    chips = [
        x
        for x in result.get("chips", [])
        if isinstance(x, str) and x not in CONF and 0 < len(x) <= 28
    ]
    return str(result["answer"]), (chips[:2] + ["取消變更"] if p else chips[:4] or HOME)
