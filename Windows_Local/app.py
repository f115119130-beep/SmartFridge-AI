import os

os.environ["GRADIO_ANALYTICS_ENABLED"] = "False"
import gradio as gr
from engine import *
import bridge
from tool_monitor import events
from system_info import info
from error_handler import explain
from ledger import history


def turn(msg, s, chip=None):
    msg = msg or {}
    t = tw((chip or msg.get("text") or "").strip())
    files = [] if chip else msg.get("files", [])
    path = files[0] if files else None
    if path and not t:
        t = "請辨認照片中的食材，給我料理建議。"
    if not t:
        return [gr.skip()] * 9
    log = s.setdefault("log", [])
    if path:
        log.append(dict(role="user", content={"path": path}))
    log.append(dict(role="user", content=t))
    old = list(s.get("trace", []))
    start = perf_counter()
    retry = False
    try:
        a, opts = respond(s, t, path, approve=chip == CONF[0])
    except Exception as e:
        retry = True
        a = explain(e)
        note(s, "操作失敗", a, status="失敗")
        opts = ["取消變更"] if s.get("pending") else HOME
    current = [r for r in s.get("trace", []) if not any(r is x for x in old)]
    note(
        s,
        "照片與文字" if path else "按鈕操作" if chip else "文字輸入",
        {"pending": bool(s.get("pending"))},
        ms=elapsed(start),
        source="本輪總時間",
        status="失敗" if retry else "處理結束",
    )
    s["latest"] = current + [s["trace"][-1]]
    a = tw(a)
    opts = fields(opts)
    log.append(dict(role="assistant", content=a))
    s.setdefault("history", []).extend([["使用者", t], ["助理", a]])
    s["opts"] = opts
    s["merge"] = False
    bridge.sync(s)
    return [s, log, gr.skip() if chip or retry else None, a, s.get("trace", [])] + [
        gr.update(value=x, visible=bool(x)) for x in (opts + [""] * 4)[:4]
    ]


def select(i):
    def callback(msg, s, label):
        opts = s.get("opts", HOME)
        return (
            turn(msg, s, opts[i])
            if i < len(opts) and label == opts[i]
            else [gr.skip()] * 9
        )

    return callback


import sound
from fastapi import FastAPI
import uvicorn, webbrowser, threading


def upload(file, msg):
    if not file:
        return gr.skip(), "請先選擇錄音。"
    try:
        text = sound.transcript(file)
        return {
            "text": ((msg or {}).get("text", "") + " " + text).strip(),
            "files": (msg or {}).get("files", []),
        }, "已轉文字，請核對後按送出。"
    except ValueError as err:
        return gr.skip(), str(err)
    except Exception:
        return gr.skip(), "轉錄失敗，請檢查網路及錄音後再試。"


js = (
    (ROOT / "voice.js")
    .read_text("utf8")
    .replace("TOKEN_HERE", sound.TOKEN)
    .replace("HAS_KEY", json.dumps(bool(KEY)))
)
with gr.Blocks(
    title="小冰 SmartFridge AI",
    css=(ROOT / "style.css").read_text("utf8"),
    theme=gr.themes.Soft(primary_hue="emerald"),
    js=js,
    analytics_enabled=False,
) as demo:
    s = gr.State({})
    with gr.Row():
        gr.HTML('<div id="brand">◒ 小冰 <span>SmartFridge AI</span></div>')
        clear = gr.Button("＋ 新對話", scale=0, elem_id="new")
    with gr.Tabs(elem_id="main-tabs"):
        with gr.Tab("和小冰聊天", id="talk"):
            gr.HTML("""<div id="hero"><strong>今天，想吃點什麼？</strong><p>拍張照、上傳錄音，或直接和小冰聊聊。</p>
            <svg viewBox="0 0 160 120"><circle cx="80" cy="67" r="56" fill="#286653"/><g transform="rotate(-9 80 60)" fill="#dff99a"><rect x="43" y="10" width="74" height="100" rx="14"/><path d="M43 50H117 M55 30V39 M55 63V81 M81 36Q85 42 90 36" fill="none" stroke="#114d3d" stroke-width="4" stroke-linecap="round"/><circle cx="75" cy="30" r="3" fill="#123a30"/><circle cx="96" cy="30" r="3" fill="#123a30"/></g><path d="M130 7l4 12 12 4-12 4-4 12-4-12-12-4 12-4Z" fill="#ffcf76"/></svg></div>""")
            with gr.Row():
                with gr.Column(scale=7, min_width=300):
                    chat = gr.Chatbot(
                        type="messages",
                        height="clamp(180px,calc(100vh - 580px),430px)",
                        elem_id="chat",
                        show_label=False,
                        placeholder="試著問我「雞蛋和豆腐可以做什麼？」",
                    )
                    with gr.Row(elem_id="chips"):
                        chips = [gr.Button(x, visible=bool(x)) for x in HOME]
                    msg = gr.MultimodalTextbox(
                        file_types=["image"],
                        file_count="single",
                        sources=["upload"],
                        placeholder="輸入訊息，或按左側附件加入照片…",
                        show_label=False,
                        elem_id="composer",
                        submit_btn="送出",
                    )
                    with gr.Row(elem_id="controls"):
                        rec = gr.UploadButton(
                            "上傳錄音",
                            file_types=list(sound.TYPES),
                            elem_id="upload",
                            scale=1,
                            min_width=130,
                        )
                        gr.HTML('<button type="button" id="call">開始即時語音</button>')
                        gr.HTML(
                            '<div id="status">'
                            + (
                                "待命中 • 建議使用耳機"
                                if KEY
                                else "離線模式 • 語音需設定 Gemini 金鑰"
                            )
                            + "</div>"
                        )
                    notice = gr.Markdown(
                        "MP3、M4A、WAV、FLAC、OGG · 最多 8 MB。上傳錄音即送 Google 轉文字，通話及送出的圖文也會傳至 Google。"
                    )
                    rec.upload(
                        upload,
                        [rec, msg],
                        [msg, notice],
                        concurrency_id="chat",
                        concurrency_limit=1,
                    )
                    reply = gr.Textbox(visible=False)
                with gr.Column(scale=3, min_width=295):
                    panel = gr.HTML(events([], True), elem_id="activity")
                    gr.Markdown(
                        "完整參數在「AI 執行紀錄」。耗時為實測，各步驟可能重疊。"
                    )
            trace = gr.JSON(value=[], visible=False)
            out = [s, chat, msg, reply, trace, *chips]
            opts = dict(concurrency_id="chat", concurrency_limit=1)
            msg.submit(turn, [msg, s], out, **opts)
            for i, b in enumerate(chips):
                b.click(select(i), [msg, s, b], out, **opts)

            def poll(state):
                prior = list(state.get("trace", []))
                if not bridge.collect(state):
                    return [gr.skip()] * 7
                state["latest"] = [
                    r for r in state.get("trace", []) if not any(x is r for x in prior)
                ] or state.get("latest", [])
                return [state, state["log"], state.get("trace", [])] + [
                    gr.update(value=x, visible=bool(x))
                    for x in (state["opts"] + [""] * 4)[:4]
                ]

            if KEY:
                gr.Timer(0.65).tick(
                    poll, [s], [s, chat, trace, *chips], show_progress="hidden", **opts
                )
            clear.click(
                lambda: (
                    [bridge.reset(), [], None, "", []]
                    + [gr.update(value=x, visible=bool(x)) for x in HOME]
                ),
                None,
                out,
                js="()=>{window.stopVoice?.();return []}",
                **opts,
            )
        with gr.Tab("入庫紀錄", id="history") as ledger:
            gr.HTML(
                '<div id="ledger-head"><strong>入庫紀錄</strong><p>只顯示已確認的變更。同一次確認的食材會放在一起。</p></div>'
            )
            with gr.Row(elem_id="filters"):
                query = gr.Textbox(
                    placeholder="搜尋食材，例如雞蛋",
                    show_label=False,
                    container=False,
                    scale=3,
                    min_width=180,
                    elem_id="ledger-search",
                )
                period = gr.Dropdown(
                    ["全部時間", "今天", "近 7 天", "近 30 天"],
                    value="全部時間",
                    show_label=False,
                    container=False,
                    scale=1,
                    min_width=128,
                    filterable=False,
                )
                refresh = gr.Button(
                    "重新整理", scale=0, min_width=105, elem_id="ledger-refresh"
                )
            mode = gr.Radio(
                ["入庫", "扣除", "調整", "全部異動"],
                value="入庫",
                show_label=False,
                container=False,
                elem_id="ledger-mode",
            )
            zone = gr.Number(value=480, visible=False)
            results = gr.HTML(elem_id="ledger-list")
            for event in [
                ledger.select,
                query.input,
                mode.change,
                period.change,
                refresh.click,
            ]:
                event(
                    history,
                    [query, mode, period, zone],
                    results,
                    js="(q,m,p,z)=>[q,m,p,-new Date().getTimezoneOffset()]",
                    show_progress="hidden",
                    trigger_mode="always_last",
                    **opts,
                )
        with gr.Tab("AI 執行紀錄", id="activity-tab"):
            gr.Markdown(
                "工具參數可能含個人資訊，分享截圖前請先檢查。按「新對話」清空。"
            )
            monitor = gr.HTML(events([]))
        with gr.Tab("系統與規則", id="rules-tab"):
            gr.HTML(info())

        def update_activity(state):
            return events(state.get("latest", []), True), events(state.get("trace", []))

        trace.change(
            update_activity, s, [panel, monitor], show_progress="hidden", **opts
        )
api = FastAPI(docs_url=None, redoc_url=None)
api.websocket("/live")(sound.live)
api = gr.mount_gradio_app(
    api,
    demo,
    path="/",
    show_api=False,
    max_file_size="8mb",
    blocked_paths=[str(ROOT / ".env"), str(DB), str(ROOT / "vectors.sqlite")],
)
if __name__ == "__main__":
    if os.getenv("HEADLESS") != "1":
        threading.Timer(2, webbrowser.open, args=["http://127.0.0.1:7870/"]).start()
    uvicorn.run(api, host="127.0.0.1", port=7870, log_level="warning", access_log=False)
