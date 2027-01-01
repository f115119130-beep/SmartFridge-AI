import queue
from engine import *
from assistant_core import clean

events = queue.Queue()
context = {}


def sync(s):
    global context
    context = dict(
        trace=s.get("trace", [])[-4:],
        history=s.get("history", [])[-12:],
        pending=s.get("pending"),
        pic=s.get("pic"),
    )


def reset():
    sync({})
    while not events.empty():
        events.get_nowait()
    return {}


def collect(s):
    if events.empty():
        return False
    log = s.setdefault("log", [])
    hist = s.setdefault("history", [])
    while not events.empty():
        d = events.get_nowait()
        if "event" in d:
            note(
                s, **{("name" if k == "tool" else k): v for k, v in d["event"].items()}
            )
            continue
        if "tool" in d:
            note(
                s,
                "Live · " + str(d["tool"]),
                d.get("result"),
                args=d.get("args", {}),
                ms=d.get("ms"),
                model=d.get("model"),
                source="Live",
            )
            continue
        role = "user" if d.get("role") == "user" else "assistant"
        if "proposal" in d:
            try:
                p = fields(d["proposal"])
                lines = [
                    f"{x['name']} {x['delta']:+g} {x['unit']}" for x in p["changes"]
                ]
                if not lines or p["version"] != store()[0]:
                    raise ValueError()
                s["pending"] = p
                text = "語音提案 · 尚未寫入\n\n" + "\n\n".join(lines)
            except Exception:
                text = "語音提案無效，請重新說明。"
        else:
            text = tw(str(d.get("text", "")).strip())
        if role == "user" and clean(text) != text:
            note(s, "語音修正", dict(raw=text, corrected=clean(text)))
            text = clean(text)
        if not text:
            continue
        label = "使用者" if role == "user" else "助理"
        if (
            role == "assistant"
            and "proposal" not in d
            and s.get("merge")
            and log
            and log[-1]["role"] == role
        ):
            log[-1]["content"] += text
            hist[-1][1] += text
        else:
            log.append(dict(role=role, content=text))
            hist.append([label, text])
        s["merge"] = role == "assistant" and "proposal" not in d
    s["opts"] = (
        CONF
        if s.get("pending")
        else (
            ["下一步", "換一道", "查看冰箱"]
            if any(w in str(hist[-3:]) for w in ["料理", "做法", "煮", "炒"])
            else HOME
        )
    )
    sync(s)
    return True
